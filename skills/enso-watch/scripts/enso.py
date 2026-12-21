"""Independent Python client / foreground authorization-aware scheduler."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import time
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

BASE = os.getenv("ENSO_URL", "http://127.0.0.1:8000").rstrip("/")
HOME = Path(os.getenv("ENSO_HOME", Path.home() / ".enso-watch"))
CONFIG = HOME / "watch.json"
OPS = ("coverage", "situation", "changes", "history", "lookup")


def call(op, **query):
    if urlsplit(BASE).hostname not in ("127.0.0.1", "localhost", "::1"):
        raise ValueError("use a local instance")
    action = op == "refresh"
    url = BASE + "/api/" + op
    req = Request(
        url + ("?" + urlencode(query) if query else ""),
        data=b"{}" if action else None,
        headers={"Content-Type": "application/json", "X-ENSO": "1"},
    )
    with urlopen(req, timeout=40) as res:
        return json.load(res)


def emit(obj):
    print(json.dumps(obj, ensure_ascii=False), flush=True)


def load():
    return json.loads(CONFIG.read_text("utf8")) if CONFIG.exists() else {}


def save(w):
    HOME.mkdir(mode=0o700, parents=True, exist_ok=True)
    tmp = HOME / ("." + str(os.getpid()) + ".tmp")
    tmp.write_text(json.dumps(w), "utf8")
    tmp.replace(CONFIG)


def active(w):
    return (
        w.get("enabled") is True
        and w.get("until", 0) > time.time()
        and w.get("instance") == BASE
    )


def tick(w):
    if not active(w) or time.time() < w["next"]:
        return False
    try:
        if w["refresh"]:
            call("refresh")
            if not active(load()) or load() != w:
                return False
        result = call("changes", **w["query"], cursor=w["cursor"])
        if not result.get("cursor"):
            raise ValueError("unknown scope")
    except (OSError, ValueError):
        if w == load() and active(w):
            if not w.get("error"):
                emit({"status": "unreachable", "last_success": w["success"]})
            save(dict(w, error=True, next=time.time() + w["every"]))
        return False
    if w != load() or not active(w):
        return False
    deadline = not w.get("deadline") and w["until"] - time.time() <= min(
        w["every"] * 2, 86400
    )
    if result["changes"] or deadline or result["failures"] and not w.get("error"):
        emit(dict(result, deadline=deadline))
    save(
        dict(
            w,
            cursor=result["cursor"],
            success=result["checked"],
            error=bool(result["failures"]),
            next=time.time() + w["every"],
            deadline=w.get("deadline") or deadline,
        )
    )
    return True


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "op",
        choices=(
            *OPS,
            "brief",
            "authorize",
            "run",
            "status",
            "pause",
            "resume",
            "cancel",
            "draft",
        ),
    )
    parser.add_argument("--region", default="world")
    parser.add_argument("--layer", default="")
    parser.add_argument("--lang", choices=("zh", "en"), default="zh")
    for arg in ("context", "start", "end", "id", "version", "cursor"):
        parser.add_argument("--" + arg)
    parser.add_argument("--allow-checks", action="store_true")
    parser.add_argument("--allow-notify", action="store_true")
    parser.add_argument(
        "--refresh", action="store_true", help="also request public provider checks"
    )
    parser.add_argument("--every", type=int, default=3600, help="seconds")
    parser.add_argument("--minutes", type=int, default=1440)
    parser.add_argument("--cycles", type=int, help="exit after this many checks")
    a = parser.parse_args()
    params = dict(region=a.region, layer=a.layer, lang=a.lang)
    for k in ("context", "start", "end", "id", "version", "cursor"):
        if getattr(a, k):
            params[k] = getattr(a, k)
    if a.op in OPS:
        return emit(call(a.op, **params))
    if a.op == "draft":
        return emit(
            json.loads(
                (
                    Path(__file__).resolve().parents[1] / "assets" / "draft.json"
                ).read_text("utf8")
            )
        )
    if a.op == "brief":
        d = call("situation", **params)
        zh = a.lang == "zh"
        d["records"] = [
            r
            for r in d["records"]
            if not r.get("synthetic")
            and not r.get("grid")
            and r["freshness"] != "expired"
        ]
        d["records"].sort(key=lambda r: r["type"] != "official_alert")
        d["options"] = [
            (
                "核对本地官方信息，确认后再评估日程。"
                if zh
                else "Check local notices before reconsidering plans."
            )
        ]
        d["limits"] = (
            "不能从 ENSO 推断当地危险。"
            if zh
            else "ENSO alone cannot establish a local hazard."
        )
        d["review"] = "当地通告更新时复查。" if zh else "Review on local bulletins."
        return emit(d)
    w = load()
    if a.op == "authorize":
        if not (a.allow_checks and a.allow_notify and a.every >= 1 and a.minutes >= 1):
            parser.error(
                "separate --allow-checks and --allow-notify and a positive duration are required"
            )
        if a.context or a.cursor or a.id or a.version:
            parser.error("store only a regional scope")
        d = call("situation", **params)
        if not d.get("region"):
            parser.error("no unambiguous region")
        params["region"] = d["region"]["id"]
        w = dict(
            enabled=True,
            query=params,
            every=a.every,
            until=time.time() + 60 * a.minutes,
            refresh=a.refresh,
            cursor=d["cursor"],
            success=d["checked"],
            next=time.time() + a.every,
            instance=BASE,
        )
        save(w)
    if a.op in ("resume", "pause"):
        if not w or w["until"] <= time.time():
            parser.error("no current authorization")
        w.update(enabled=a.op == "resume", next=time.time() + w["every"])
        save(w)
    if a.op == "cancel":
        CONFIG.unlink(missing_ok=True)
        w = {}
    if a.op == "run":
        if not active(w):
            parser.error("checks disabled, expired or wrong instance")
        cycles = 0
        while active(w):
            if time.time() >= w["next"]:
                tick(w)
                cycles += 1
                if a.cycles and cycles >= a.cycles:
                    break
            time.sleep(min(1, max(0.1, w["next"] - time.time())))
            w = load()
        return
    emit({"active": active(w), "watch": w})


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        sys.exit("ENSO service unavailable or invalid request: " + str(exc))
