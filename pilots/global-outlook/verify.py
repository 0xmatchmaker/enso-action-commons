"""Produce local, dated verification records for the project's rainfall/temperature tests.

Run after the target months are published. No network request before a season ends.
"""

import argparse
import datetime as dt
import json
from pathlib import Path
import time
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import urlopen

from build import bundle
from prepare import seasonal


def data_url(base):
    parts = urlsplit(base)
    if (parts.scheme, parts.netloc, parts.path) != (
        "https",
        "power.larc.nasa.gov",
        "/api/temporal/monthly/point",
    ):
        raise ValueError("unexpected provider")
    args = {k: v[0] for k, v in parse_qs(parts.query).items()}
    args.update(start="2027", end="2027")
    return parts._replace(query=urlencode(args)).geturl()


def value(raw, source, metric, months):
    params = parse_qs(urlsplit(source).query)
    if raw["geometry"]["coordinates"][:2] != [
        float(params[k][0]) for k in ("longitude", "latitude")
    ]:
        raise ValueError("wrong point")
    if raw["parameters"][metric]["units"] != ("C" if metric == "T2M" else "mm/day"):
        raise ValueError("wrong units")
    return seasonal(raw, 2027, months, metric)


def result(c, values):
    if c["id"] == "sea":
        if len(values) != 12:
            raise ValueError("need 12 points")
        avg = [sum(values[i : i + 3]) / 3 for i in range(0, 12, 3)]
        return avg, sum(a <= p for a, p in zip(avg, c["limits"])) >= 2
    if len(values) != 1:
        raise ValueError("expected one point")
    v = values[0]
    return values, (v <= c["limit"] if c["kind"] == "dry" else v >= c["limit"])


def check(c, today, fetch):
    info = {"id": c["id"], "to": c["end"], "status": "pending", "sources": []}
    if today <= c["end"]:
        return info
    if c["kind"] in ("ocean", "river"):
        return {**info, "status": "manual", "sources": c["urls"]}
    metric = "T2M" if c["kind"] == "hot" else "PRECTOTCORR"
    months = (4, 5, 6) if c["id"] == "au" else (1, 2, 3)
    try:
        vals = []
        for base in c["urls"]:
            url = data_url(base)
            info["sources"].append(url)
            vals.append(value(fetch(url), url, metric, months))
        obs, hit = result(c, vals)
        info.update(status="met" if hit else "not_met", observations=obs, metric=metric)
    except (KeyError, ValueError, IndexError, TypeError, OSError) as exc:
        info.update(status="incomplete", reason=str(exc))
    return info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        required=True,
        help="new local folder for results and raw responses",
    )
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    now = dt.datetime.now(dt.timezone.utc)
    data = bundle()

    def fetch(url):
        time.sleep(1)
        with urlopen(url, timeout=35) as r:
            body = r.read()
        (
            args.out / f'point-{len(list(args.out.glob("point-*.json")))+1:02}.json'
        ).write_bytes(body)
        return json.loads(body)

    results = [check(c, now.date().isoformat(), fetch) for c in data["cards"]]
    summary = {
        "version": data["version"],
        "retrievedUTC": now.isoformat(),
        "records": results,
    }
    (args.out / "verification.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2)
    )
    print([(x["id"], x["status"]) for x in results])


if __name__ == "__main__":
    main()
