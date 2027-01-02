"""Rebuild a compact, dated baseline from cached NASA POWER monthly responses."""

import calendar
import json
import statistics as st
import struct
import sys
import zipfile
from pathlib import Path


def seasonal(record, year, months, metric):
    d = record["properties"]["parameter"][metric]
    x = [(d[f"{year}{m:02}"], calendar.monthrange(year, m)[1]) for m in months]
    if any(v is None or v <= -999 or (metric == "PRECTOTCORR" and v < 0) for v, n in x):
        raise ValueError(f"Missing data {year}, {metric}")
    total = sum(v * n for v, n in x)
    return total if metric == "PRECTOTCORR" else total / sum(n for v, n in x)


def build(cache, seed):
    result = {}
    for key, xy in json.loads((cache / "coords.json").read_text()).items():
        r = json.loads((cache / (key + ".json")).read_text())
        d = r["data"]
        assert d["geometry"]["coordinates"][:2] == xy
        metric = "T2M" if key in ("es", "in") else "PRECTOTCORR"
        assert d["parameters"][metric]["units"] == (
            "C" if metric == "T2M" else "mm/day"
        )
        ms = (4, 5, 6) if key == "au" else (1, 2, 3)
        values = [round(seasonal(d, y, ms, metric), 6) for y in range(1991, 2021)]
        result[key] = dict(xy=xy, url=r["url"], metric=metric, season=values)
    sites = json.loads((seed / "sites.json").read_text())
    zones = {}
    for area in ("th", "my", "id", "vn"):
        series = []
        urls = []
        for key in sites:
            if not key.startswith(area):
                continue
            d = json.loads((seed / "raw" / ("monthly" + key)).read_text())
            urls.append(
                json.loads((seed / "raw" / ("monthly" + key + ".meta")).read_text())[0]
            )
            series.append(
                [seasonal(d, y, (1, 2, 3), "PRECTOTCORR") for y in range(1991, 2021)]
            )
        assert len(series) == 3
        zones[area] = dict(
            urls=urls, season=[round(st.mean(v), 7) for v in zip(*series)]
        )
    result["sea"] = dict(xy=[101, 7], zones=zones)
    result["yang"] = dict(xy=[114.3, 30.6])
    result["pac"] = dict(xy=[-145, 0])
    return result


def coast(z):
    # Natural Earth 1:110m land, public domain. Only polygon rings, no borders.
    d = zipfile.ZipFile(z).read("ne_110m_land.shp")
    start = 100
    out = []
    while start < len(d):
        _, length = struct.unpack_from(">2i", d, start)
        p = start + 8
        assert struct.unpack_from("<i", d, p)[0] == 5
        n, count = struct.unpack_from("<2i", d, p + 36)
        parts = list(struct.unpack_from(f"<{n}i", d, p + 44)) + [count]
        for a, b in zip(parts, parts[1:]):
            xy = [
                struct.unpack_from("<2d", d, p + 44 + 4 * n + 16 * i)
                for i in range(a, b)
            ]
            if max(y for x, y in xy) < -58:
                continue
            out.append(
                "M" + "L".join(f"{(x+180)*3:.1f},{(84-y)*3:.1f}" for x, y in xy) + "Z"
            )
        start = p + length * 2
    return "".join(out)


if __name__ == "__main__":
    cache, seed = map(Path, sys.argv[1:])
    Path("baseline.json").write_text(json.dumps(build(cache, seed), indent=1) + "\n")
    Path("land.path").write_text(coast(cache / "coast.zip"))
