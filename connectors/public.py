"""Fetch fixed public resources only. The network never receives a user prompt."""

from datetime import datetime, timedelta, timezone
from urllib.request import urlopen
import json
import threading
import ssl

try:
    import certifi
except ImportError:
    certifi = None
import concurrent.futures

import commons as c
from connectors.weekly import parse_week

LOCK = threading.Lock()
HK = "https://data.weather.gov.hk/weatherAPI/opendata/weather.php?dataType="


def fetch(url):
    context = ssl.create_default_context()
    if certifi:
        context.load_verify_locations(certifi.where())
    with urlopen(url, timeout=12, context=context) as response:
        data = response.read(1_000_001)
        if len(data) > 1_000_000:
            raise ValueError("oversized source")
        return data


def utc(ts, hours):
    return (
        datetime.fromisoformat(ts).astimezone(timezone.utc) + timedelta(hours=hours)
    ).isoformat(timespec="seconds")


def read_source(name):
    if name == "weekly":
        lines = fetch(c.SOURCES[name]["url"]).decode("ascii").strip().splitlines()
        if not lines:
            raise ValueError("empty weekly table")
        return [c.weekly_record(*parse_week(lines[-1]))]
    d = json.loads(fetch(c.SOURCES[name]["url"]))
    common = dict(region="hk", source=name, basis="HKO", unit="°C")
    if name == "live":
        temp = d["temperature"]
        num = next(
            x["value"] for x in temp["data"] if x["place"] == "Hong Kong Observatory"
        )
        rain = d["rainfall"]
        high = max(
            x["max"] for x in rain["data"] if isinstance(x.get("max"), (float, int))
        )
        return [
            dict(
                common,
                id="hk-now",
                layer="land",
                type="observed",
                published=d["updateTime"],
                coverage=temp["recordTime"],
                expires=utc(temp["recordTime"], 2),
                zh=f"天文台站气温 {num}°C。",
                en=f"Observatory station temperature {num}°C.",
            ),
            dict(
                common,
                id="hk-hour",
                layer="rain",
                type="observed",
                published=d["updateTime"],
                unit="mm",
                coverage=rain["startTime"] + "/" + rain["endTime"],
                expires=utc(rain["endTime"], 2),
                zh=f"各区录得的最高雨量为 {high} 毫米。",
                en=f"Highest district rainfall was {high} mm.",
            ),
        ]
    if name == "outlook":
        hk = timezone(timedelta(hours=8))
        tomorrow = datetime.fromisoformat(c.now().replace("Z", "+00:00")).astimezone(
            hk
        ).date() + timedelta(days=1)
        matches = [
            f
            for f in d["weatherForecast"]
            if f["forecastDate"] == tomorrow.strftime("%Y%m%d")
        ]
        if len(matches) != 1:
            raise ValueError("missing or ambiguous Hong Kong next-day forecast")
        f = matches[0]
        day = tomorrow.isoformat()
        lo, hi = f["forecastMintemp"]["value"], f["forecastMaxtemp"]["value"]
        return [
            dict(
                common,
                id="hk-next",
                type="forecast",
                layer="land",
                coverage=day,
                published=d["updateTime"],
                expires=utc(day + "T00:00:00+08:00", 0),
                zh=f"天文台预计 {day} 气温 {lo} 至 {hi}°C。",
                en=f"HKO expects {lo}–{hi}°C on {day}.",
            )
        ]
    summary = json.loads(fetch(HK + "warnsum&lang=en"))
    active_codes = {
        code for code, info in summary.items() if info.get("actionCode") != "CANCEL"
    }
    result = []
    seen = set()
    for alert in d.get("details", []):
        code = alert["warningStatementCode"]
        info = summary.get(code)
        if not info or info.get("actionCode") == "CANCEL":
            continue
        if not alert.get("contents") or code in seen:
            raise ValueError("missing or ambiguous warning text")
        seen.add(code)
        # A check timestamp is never an official expiry. Re-check after 15 minutes.
        until = info.get("expireTime")
        at = c.now()
        expiry = min(utc(at, 0.25), utc(until, 0)) if until else utc(at, 0.25)
        title = info["name"]
        result.append(
            dict(
                common,
                id="hko-" + code.lower(),
                type="official_alert",
                unit="—",
                layer=(
                    "rain"
                    if code.startswith(("WRAIN", "WTS", "WF"))
                    else "land" if code in ("WCOLD", "WHOT") else "impact"
                ),
                zh="香港天文台 · " + title + "（英文原文）",
                en=title,
                original="\n".join(alert["contents"]),
                effective=info["issueTime"],
                until=until,
                published=alert["updateTime"],
                coverage=info["issueTime"],
                expires=expiry,
            )
        )
    if seen != active_codes:
        raise ValueError("incomplete warning")
    return result


def valid_week(records, prior, checked):
    if len(records) != 1 or records[0].get("id") != "nino34":
        return False
    r = records[0]
    floor = max(c.WEEKLY["coverage"], prior.get("nino34", {}).get("coverage", ""))
    return floor <= r["coverage"] <= checked[:10] and checked < r["expires"]


def refresh(names=("live", "outlook", "warning", "weekly"), force=False):
    with LOCK:
        with c.connection() as db:
            c.expire(db)
            old = {x["source"]: dict(x) for x in db.execute("select * from health")}
        due = [
            name
            for name in names
            if force
            or name not in old
            or utc(old[name]["failed"] or old[name]["success"], 1 / 60) <= c.now()
        ]
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            tasks = {name: pool.submit(read_source, name) for name in due}
            for name, job in tasks.items():
                try:
                    records = job.result()
                except Exception:
                    records = None
                with c.connection() as db:
                    prior = {
                        r["id"]: r
                        for r in map(
                            lambda row: json.loads(row[0]),
                            db.execute("select body from catalogue"),
                        )
                        if r["source"] == name
                    }
                    checked = c.now()
                    if records is None or (
                        name == "weekly" and not valid_week(records, prior, checked)
                    ):
                        db.execute(
                            "insert into health values(?,null,?) on conflict(source) do update set failed=excluded.failed",
                            (name, checked),
                        )
                        c.expire(db)
                        continue
                    if name == "warning":
                        for rid, prev in prior.items():
                            if not prev.get("expired") and not any(
                                r["id"] == rid for r in records
                            ):
                                c.update(db, dict(prev, expired=True), kind="expired")
                    for r in records:
                        prev = prior.get(r["id"])
                        if (name == "weekly" and prev == r) or (
                            name == "warning"
                            and prev
                            and dict(prev, expires=r["expires"]) == r
                        ):
                            db.execute(
                                "update catalogue set body=?,retrieved=? where id=?",
                                (c.dump(r), checked, r["id"]),
                            )
                        else:
                            c.update(db, r, checked)
                    db.execute(
                        "insert or replace into health values(?,?,null)",
                        (name, checked),
                    )
                    c.expire(db)
        with c.connection() as db:
            return [dict(x) for x in db.execute("select * from health")]
