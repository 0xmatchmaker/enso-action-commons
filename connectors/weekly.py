"""NOAA CPC wksst9120.for: week centre, Niño 3.4 anomaly and SST."""

from datetime import date
import re


MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
# Negative anomalies can touch the preceding SST column, e.g. 26.5-0.2.
PAIR = r"\s+(\d{1,2}\.\d)(?:\s+|(?=-))(-?\d{1,2}\.\d)"
ROW = re.compile(r"(\d{2})([A-Z]{3})(\d{4})" + PAIR * 4)


def parse_week(row):
    m = ROW.fullmatch(row.strip())
    if not m:
        raise ValueError("invalid NOAA weekly row")
    day = date(int(m[3]), MONTHS.index(m[2]) + 1, int(m[1]))
    sst, anomaly = float(m[8]), float(m[9])
    if day.weekday() != 2 or not (0 < sst < 40 and abs(anomaly) < 15):
        raise ValueError("invalid Niño 3.4 observation")
    return day.isoformat(), anomaly, sst
