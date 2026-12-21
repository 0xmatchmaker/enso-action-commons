"""Convert official OISST netCDF snapshots to a scalar layer for the globe.
Optional build dependencies: numpy, h5py. Input files named YYYYMMDD.nc.
"""

from pathlib import Path
from datetime import date, datetime
import sys
import json
import re
import numpy as np
import h5py

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.ncei.noaa.gov/data/sea-surface-temperature-optimum-interpolation/v2.1/access/avhrr/"


def convert(folder):
    dest = ROOT / "app/tiles"
    dest.mkdir(exist_ok=True)
    series = []
    for row in (folder / "data").read_text().splitlines()[4:]:
        if not row.strip():
            continue
        day = datetime.strptime(row[:10].strip(), "%d%b%Y").date()
        if day.year in (1997, 1998, 2026) and day <= date(2026, 12, 16):
            values = list(map(float, re.findall(r"-?\d+\.\d", row[10:])))
            series.append([day.isoformat(), values[5], values[4]])
    tiles = []
    for file in sorted(folder.glob("????????.nc")):
        stamp = file.stem
        day = datetime.strptime(stamp, "%Y%m%d").date().isoformat()
        suffix = "_preliminary" if stamp == "20261216" else ""
        url = BASE + stamp[:6] + "/oisst-avhrr-v02r01." + stamp + suffix + ".nc"
        with h5py.File(file) as nc:
            src = nc["anom"]
            a = src[0, 0].astype(float)
            assert a.shape == (720, 1440) and nc["lat"][0] < 0 < nc["lon"][0]
            a[a == src.attrs["_FillValue"][0]] = np.nan
            a *= src.attrs["scale_factor"][0]
            # 0 = no sample. 128 = zero anomaly. 1 step = 0.05 C.
            grid = np.where(np.isnan(a), 0, np.clip(np.rint(a * 20) + 128, 1, 255))
            (dest / (day + ".bin")).write_bytes(grid.astype("uint8").tobytes())
            tiles.append({"day": day, "url": url, "preliminary": bool(suffix)})
    (ROOT / "data/ocean.json").write_text(
        json.dumps(dict(tiles=tiles, series=series), indent=2) + "\n"
    )


if __name__ == "__main__":
    convert(Path(sys.argv[1]))
