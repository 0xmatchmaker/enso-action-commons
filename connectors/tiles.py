"""Merge downloaded NOAA files into the versioned ocean snapshot.

Run python3 -m connectors.tiles DIR with numpy and h5py. DIR/data is the CPC
table. Use YYYYMMDD.nc for daily OISST, keeping download times as file mtimes.
"""

from pathlib import Path
from datetime import datetime, timezone
import sys
import json
import numpy as np
import h5py

if __package__:
    from .weekly import parse_week
else:
    from weekly import parse_week

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.ncei.noaa.gov/data/sea-surface-temperature-optimum-interpolation/v2.1/access/avhrr/"


def retrieved(file):
    return datetime.fromtimestamp(file.stat().st_mtime, timezone.utc).isoformat(
        timespec="seconds"
    )


def grid(file, day):
    stamp = file.stem
    prefix = "oisst-avhrr-v02r01." + stamp
    with h5py.File(file) as nc:
        name = nc.attrs["id"].decode()
        if (
            name not in (prefix + ".nc", prefix + "_preliminary.nc")
            or nc.attrs["time_coverage_start"].decode()[:10] != day
        ):
            raise ValueError(f"wrong OISST file for {day}")
        src = nc["anom"]
        a = src[0, 0].astype(float)
        if a.shape != (720, 1440) or not nc["lat"][0] < 0 < nc["lon"][0]:
            raise ValueError("unexpected OISST grid")
        a[a == src.attrs["_FillValue"][0]] = np.nan
        a *= src.attrs["scale_factor"][0]
        if not np.isfinite(a).any():
            raise ValueError("empty OISST grid")
        # 0 = no sample. 128 = zero anomaly. 1 step = 0.05 C.
        encoded = np.where(np.isnan(a), 0, np.clip(np.rint(a * 20) + 128, 1, 255))
        tile = dict(
            day=day,
            url=BASE + stamp[:6] + "/" + name,
            preliminary=name.endswith("_preliminary.nc"),
            retrieved=retrieved(file),
        )
        return tile, encoded.astype("uint8").tobytes()


def convert(folder):
    manifest = ROOT / "data/ocean.json"
    old = json.loads(manifest.read_text())
    tiles = {t["day"]: t for t in old["tiles"]}
    table = folder / "data"
    series = [
        parse_week(row) for row in table.read_text().splitlines()[4:] if row.strip()
    ]
    series = [r for r in series if r[0][:4] in ("1997", "1998") or r[0] >= "2026"]
    days = [r[0] for r in series]
    if (
        not days
        or days != sorted(set(days))
        or not {r[0] for r in old["series"]}.issubset(days)
        or days[-1] > retrieved(table)[:10]
    ):
        raise ValueError("missing, regressed or inconsistent weekly data")
    dest = ROOT / "app/tiles"
    pending = {}
    for file in sorted(folder.glob("????????.nc")):
        day = datetime.strptime(file.stem, "%Y%m%d").date().isoformat()
        tile, data = grid(file, day)
        if day in tiles and not tiles[day]["preliminary"] and tile["preliminary"]:
            raise ValueError("cannot replace final OISST with preliminary")
        if not any(d <= day and d[:2] == day[:2] for d in days):
            raise ValueError("no matching weekly series")
        pending[dest / (day + ".bin")] = data
        tiles[day] = tile
    for path, data in pending.items():
        path.write_bytes(data)
    result = dict(
        tiles=[tiles[d] for d in sorted(tiles)],
        series=series,
        weekly_retrieved=retrieved(table),
    )
    manifest.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    convert(Path(sys.argv[1]))
