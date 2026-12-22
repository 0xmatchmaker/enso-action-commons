"""ENSO Action Commons — local, versioned public catalogue and consent ledger."""

from datetime import datetime, timezone, date, timedelta
import hashlib
import json
import os
from pathlib import Path
import secrets
import sqlite3
from contextlib import contextmanager

ROOT = Path(__file__).resolve().parent
DB = Path(
    os.environ.get("ENSO_DB", Path.home() / ".enso-commons" / "community.sqlite3")
)
RETRIEVED = "2026-12-21T10:23:00Z"
VERSION = "0.2.1"
FEEDBACK = "https://github.com/0xmatchmaker/enso-action-commons/issues/new"
LAYERS = ("sea", "land", "rain", "water", "eco", "impact")
FIELDS = (
    "when",
    "duration",
    "signals",
    "actions",
    "worked",
    "failed",
    "lead",
    "applies",
    "limits",
)
RIGHTS = (
    "accuracy",
    "anonymous",
    "web",
    "translate",
    "agent",
    "redistribute",
    "permanent",
)


def read(name):
    return json.loads((ROOT / "data" / (name + ".json")).read_text(encoding="utf8"))


REGIONS, SOURCES, OCEAN = map(read, ["regions", "sources", "ocean"])
STATIC = read("atlas") + read("history") + read("examples")
SNAPSHOT_TIMES = {"nino34": OCEAN["weekly_retrieved"]}
for tile in OCEAN["tiles"]:
    day = tile["day"]
    SNAPSHOT_TIMES["oisst-" + day] = tile.get("retrieved", RETRIEVED)
    SOURCES[day] = dict(
        name="NOAA NCEI · OISST v2.1", url=tile["url"], published=None, cadence="daily"
    )
    STATIC.append(
        dict(
            id="oisst-" + day,
            region="pacific",
            type="observed",
            layer="sea",
            source=day,
            zh="全球海温距平网格" + ("（初步分析）" if tile["preliminary"] else ""),
            en="Global SST anomaly grid"
            + (" (preliminary)" if tile["preliminary"] else ""),
            unit="°C",
            basis="1971–2000",
            coverage=day,
            grid="/app/tiles/" + day + ".bin",
        )
    )


def weekly_record(day, value, sst):
    centre = datetime.fromisoformat(day + "T00:00:00+00:00")
    return dict(
        id="nino34",
        type="observed",
        region="pacific",
        layer="sea",
        source="weekly",
        zh=f"Niño 3.4 当周海温距平 {value:+.1f}°C。",
        en=f"Weekly Niño 3.4 anomaly {value:+.1f}°C.",
        coverage=day,
        sst=sst,
        unit="°C",
        basis="1991–2020",
        value=value,
        expires=(centre + timedelta(days=10)).isoformat(timespec="seconds"),
    )


WEEKLY = weekly_record(*OCEAN["series"][-1])
STATIC.append(WEEKLY)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def dump(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def tag(x):
    return hashlib.sha256(dump(x).encode()).hexdigest()[:16]


def resolve(q):
    key = q.strip().casefold()
    return [
        r
        for r in REGIONS
        if key in {s.casefold() for s in (r["id"], r["zh"], r["en"], *r["aliases"])}
    ]


@contextmanager
def connection():
    DB.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    db = sqlite3.connect(DB, timeout=8)
    db.row_factory = sqlite3.Row
    try:
        db.execute("pragma secure_delete=ON")
        db.execute("begin immediate")
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def init():
    with connection() as db:
        db.execute(
            "create table if not exists catalogue(id primary key, body, version, retrieved)"
        )
        db.execute(
            "create table if not exists changes(n integer primary key, id, version, region, layer, kind, previous, current, channels, stamp)"
        )
        db.execute(
            "create table if not exists stories(id primary key, keyhash, state, body, updated)"
        )
        db.execute(
            "create table if not exists health(source primary key, success, failed)"
        )
        db.execute("create table if not exists meta(key primary key,value)")
        db.execute(
            "insert or ignore into meta values('instance',?)", (secrets.token_hex(6),)
        )
        for rec in STATIC:
            existing = db.execute(
                "select body from catalogue where id=?", (rec["id"],)
            ).fetchone()
            stamp = SNAPSHOT_TIMES.get(rec["id"], RETRIEVED)
            if existing:
                prev = json.loads(existing["body"])
                if rec["id"] == "nino34":
                    # Preserve later observations and same-week live corrections.
                    if prev["coverage"] > rec["coverage"] or (
                        prev["coverage"] == rec["coverage"]
                        and (prev["value"] != rec["value"] or "sst" in prev)
                    ):
                        continue
                prev.pop("expired", None)
                if prev == rec:
                    continue
            update(db, rec, stamp)
        expire(db)


def event(db, r, version, kind, previous=None, stamp=None, channels="web,agent"):
    # Never duplicate a contributor's words in the immutable change log.
    def excerpt(entry):
        if not entry or entry["type"] == "experience":
            return None
        return {k: entry.get(k) for k in ("zh", "en", "coverage", "expires", "source")}

    db.execute(
        "insert into changes(id,version,region,layer,kind,previous,current,channels,stamp) values(?,?,?,?,?,?,?,?,?)",
        (
            r["id"],
            version,
            r["region"],
            r["layer"],
            kind,
            dump(excerpt(previous)),
            dump(None if kind in ("withdrawn", "expired") else excerpt(r)),
            channels,
            stamp or now(),
        ),
    )


def update(db, r, stamp=None, kind=None):
    old = db.execute("select * from catalogue where id=?", (r["id"],)).fetchone()
    prev = json.loads(old["body"]) if old else None
    if r == prev:
        return False
    stamp = stamp or now()
    version = tag([r, stamp, old["version"] if old else ""])
    db.execute(
        "insert or replace into catalogue values(?,?,?,?)",
        (
            r["id"],
            dump(r),
            version,
            old["retrieved"] if old and kind == "expired" else stamp,
        ),
    )
    event(db, r, version, kind or ("revised" if old else "new"), prev, stamp)
    return True


def expire(db):
    cutoff = (datetime.now(timezone.utc) - timedelta(days=30)).isoformat(
        timespec="seconds"
    )
    for row in db.execute(
        "select id,body from stories where state='approved' and updated<?", (cutoff,)
    ).fetchall():
        if not json.loads(row["body"])["rights"]["permanent"]:
            story(db, "pause", {"id": row["id"]}, reviewer=True)
    for row in db.execute(
        "select * from catalogue where body like '%expires%'"
    ).fetchall():
        r = json.loads(row["body"])
        if not r.get("expires") or r.get("expired"):
            continue
        # Old snapshots used Z. Compare instants, including the exact boundary.
        deadline = datetime.fromisoformat(r["expires"].replace("Z", "+00:00"))
        if deadline.tzinfo is None:
            deadline = deadline.replace(tzinfo=timezone.utc)
        if r["id"] == "hk-next":
            deadline = min(
                deadline, datetime.fromisoformat(r["coverage"] + "T00:00:00+08:00")
            )
        if deadline <= datetime.fromisoformat(now().replace("Z", "+00:00")):
            update(db, dict(r, expired=True), kind="expired")


def validate(body):
    if not isinstance(body, dict) or body.get("region") not in [
        r["id"] for r in REGIONS[1:]
    ]:
        raise ValueError("region")
    if body.get("layer") not in LAYERS or body.get("language") not in ("zh", "en"):
        raise ValueError("language / hazard")
    rights = body.get("rights")
    if (
        not isinstance(rights, dict)
        or any(type(rights.get(k)) != bool for k in RIGHTS)
        or not rights["accuracy"]
    ):
        raise ValueError("consent")
    if body.get("confirm") is not True or body.get("redacted") is not True:
        raise ValueError("confirmation")
    clean = {k: body[k] for k in ("region", "layer", "language")}
    clean["rights"] = {k: rights[k] for k in RIGHTS}
    for key in FIELDS:
        val = body.get(key)
        if not isinstance(val, str) or not 1 <= len(val.strip()) <= 600:
            raise ValueError(key)
        clean[key] = val.strip()
    if rights["translate"] and body.get("translation"):
        if not isinstance(body["translation"], str) or len(body["translation"]) > 3000:
            raise ValueError("translation")
        clean["translation"] = body["translation"]
    return clean


def story(db, action, p, reviewer=False):
    if action == "submit":
        b = validate(p)
        sid = "story-" + secrets.token_hex(8)
        token = secrets.token_urlsafe(32)
        db.execute(
            "insert into stories values(?,?,?,?,?)",
            (sid, tag(token), "pending", dump(b), now()),
        )
        return dict(id=sid, token=token, state="pending")
    row = db.execute("select * from stories where id=?", (p.get("id"),)).fetchone()
    if (
        not row
        or not reviewer
        and not secrets.compare_digest(tag(p.get("token")), row["keyhash"])
    ):
        raise PermissionError()
    sid, state, b = row["id"], row["state"], json.loads(row["body"])
    if action == "mine":
        return dict(id=sid, state=state, body=b)
    if state == "withdrawn" or action not in (
        "pause",
        "withdraw",
        "edit",
        "approve",
        "reject",
    ):
        raise ValueError("state")
    if action in ("approve", "reject") and (not reviewer or state != "pending"):
        raise PermissionError()
    target = dict(
        edit="pending",
        pause="paused",
        withdraw="withdrawn",
        approve="approved",
        reject="rejected",
    )[action]
    if "approved" in (state, target):
        channels = ",".join(k for k in ("web", "agent") if b["rights"][k])
        if channels:
            event(
                db,
                dict(b, id=sid, type="experience"),
                secrets.token_hex(8),
                "new" if target == "approved" else "withdrawn",
                channels=channels,
            )
    if action == "withdraw":
        b = None
    elif action == "edit":
        b = validate(p)
    db.execute(
        "update stories set state=?,body=?,updated=? where id=?",
        (target, dump(b), now(), sid),
    )
    return dict(id=sid, state=target)


def public_records(db, channel):
    for row in db.execute("select * from catalogue"):
        r = json.loads(row["body"])
        if r["type"] == "experience" and not r["rights"][channel]:
            continue
        source = SOURCES[r["source"]]
        yield dict(
            r,
            version=row["version"],
            retrieved=row["retrieved"],
            publisher=source["name"],
            url=source["url"],
            published=r.get("published", source["published"]),
            review="example" if r.get("synthetic") else "sourced",
            freshness=(
                "expired"
                if r.get("expired")
                else "valid" if r.get("expires") else "unknown"
            ),
        )
    for row in db.execute("select * from stories where state='approved'"):
        b = json.loads(row["body"])
        if not b["rights"][channel]:
            continue
        sid = row["id"]
        v = db.execute(
            "select version from changes where id=? order by n desc limit 1", (sid,)
        ).fetchone()[0]
        lang = b["language"]
        content = {lang: b["signals"] + " · " + b["actions"] + " · " + b["worked"]}
        if b.get("translation"):
            content["en" if lang == "zh" else "zh"] = b["translation"]
        yield dict(
            b,
            **content,
            id=sid,
            type="experience",
            review="approved",
            version=v,
            coverage=b["when"],
            publisher="ENSO Action Commons",
            url="/app/#stories/" + sid,
            source="community",
            unit="—",
            basis="—",
            freshness="unknown",
            published=row["updated"],
            retrieved=row["updated"],
        )


def query(db, op, q):
    expire(db)
    channel = q.get("channel", "agent")
    lang = q.get("lang", "zh")
    layer = q.get("layer", "")
    selected = set(layer.split(",")) if layer else set()
    if (
        channel not in ("web", "agent")
        or lang not in ("zh", "en")
        or not selected.issubset(LAYERS)
    ):
        raise ValueError("invalid filter")
    allrows = list(public_records(db, channel))
    for r in allrows:
        r["text"] = r.get(lang) or r.get("zh") or r.get("en")
        r["map"] = "/app/#region/" + r["region"]
    if op == "lookup":
        rid = q.get("id", "")
        current = next((r for r in allrows if r["id"] == rid), None)
        meta = db.execute(
            "select version,kind from changes where id=? and channels like ? order by n desc limit 1",
            (rid, "%" + channel + "%"),
        ).fetchone()
        requested = q.get("version")
        state = meta["kind"] if meta else "missing"
        if current:
            state = (
                "revised"
                if requested and requested != current["version"]
                else "current"
            )
        return dict(
            id=rid,
            status=state,
            requested=requested,
            current=current,
            feedback=FEEDBACK,
            checked=now(),
        )
    candidates = resolve(q.get("region", "world"))
    if len(candidates) != 1:
        return dict(
            status="ambiguous" if candidates else "outside",
            candidates=candidates,
            records=[],
            changes=[],
            gaps=["region"],
            checked=now(),
        )
    region = candidates[0]["id"]
    scopes = {region} if region != "world" else {r["id"] for r in REGIONS}
    include = scopes | {"world", "pacific"}
    start, end = q.get("start", ""), q.get("end", "")
    for bound in (start, end):
        if bound:
            date.fromisoformat(bound)
    if start and end and start > end:
        raise ValueError("range")

    def within(r):
        period = r["coverage"].split("/")
        if not start and not end:
            return True
        if not period[0][:4].isdigit():
            return False
        return (not start or period[-1][:10].ljust(10, "~") >= start) and (
            not end or period[0][:10] <= end
        )

    local = [
        r
        for r in allrows
        if r["region"] in scopes
        and (not selected or r["layer"] in selected)
        and within(r)
    ]
    rows = local
    if op == "history":
        term = q.get("context", "").strip().casefold()
        rows = [
            r
            for r in local
            if r["type"] in ("research", "experience") and term in dump(r).casefold()
        ]
    if op == "situation":
        rows = [
            r
            for r in allrows
            if r in local
            or r["region"] in include - scopes
            and r["type"] in ("observed", "forecast", "research")
            and within(r)
        ]
    if op == "atlas":
        return dict(
            regions=REGIONS,
            sources=SOURCES,
            ocean=OCEAN,
            records=allrows,
            checked=now(),
            version=VERSION,
        )
    if op not in ("history", "coverage", "situation", "changes"):
        raise ValueError("unknown operation")
    health = [
        dict(x)
        for x in db.execute("select * from health")
        if x["source"] == "weekly" or region in ("world", "hk")
    ]
    failures = [h for h in health if h["failed"]]
    gaps = [
        k
        for k in ("observed", "forecast", "official_alert", "experience")
        if not any(
            r["type"] == k and r["freshness"] != "expired" and not r.get("synthetic")
            for r in local
        )
    ]
    instance = db.execute("select value from meta where key='instance'").fetchone()[0]
    scope = tag([instance, region, channel, layer, start, end])
    seq = db.execute("select coalesce(max(n),0) from changes").fetchone()[0]
    changes = []
    if op == "changes":
        cursor = q.get("cursor")
        last = 0
        if cursor:
            prefix, sep, num = cursor.partition(".")
            if prefix != scope or not sep or not num.isdigit() or int(num) > seq:
                raise ValueError("cursor / scope mismatch")
            last = int(num)
        for item in db.execute("select * from changes where n>? order by n", (last,)):
            if channel not in item["channels"] or item["region"] not in include:
                continue
            if selected and item["layer"] not in selected and item["region"] in scopes:
                continue
            delta = dict(item)
            for key in ("previous", "current"):
                delta[key] = json.loads(delta[key])
            if (
                (start or end)
                and (delta["previous"] or delta["current"])
                and not any(
                    side and within(side)
                    for side in (delta["previous"], delta["current"])
                )
            ):
                continue
            changes.append(delta)
    status = (
        "unreachable"
        if failures
        else (
            ("changed" if changes else "unchanged")
            if op == "changes"
            else "ok" if rows else "missing"
        )
    )
    return dict(
        status=status,
        region=candidates[0],
        candidates=candidates,
        records=[] if op in ("coverage", "changes") else rows,
        changes=changes,
        cursor=f"{scope}.{seq}",
        checked=now(),
        gaps=gaps,
        health=health,
        failures=failures,
        types=sorted({r["type"] for r in local}),
        layers=sorted({r["layer"] for r in local}),
        sources={
            r["source"]: SOURCES[r["source"]] for r in local if r["source"] in SOURCES
        },
        last_success=max(
            (r["retrieved"] for r in local if not r.get("synthetic")), default=None
        ),
    )
