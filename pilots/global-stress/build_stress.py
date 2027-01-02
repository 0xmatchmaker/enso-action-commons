"""Rebuild the 2027-01-02 stress exercise from frozen, local inputs. Python 3.10+."""

import csv
import json
import statistics as st
import sys
from pathlib import Path
from math import isfinite

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "global-outlook"
sys.path.insert(0, str(BASE))
from build import bundle, criterion


def water(rows):
    assert rows
    out = []
    for week in range(4):
        vals = [x["weeks"][week] for x in rows]
        assert all(len(v) == 3 and min(v) >= 0 and v[2] <= 7 for v in vals)
        p, e, r = map(st.mean, zip(*vals))
        out.append([round(p, 2), round(e, 2), round(p - e, 2), round(r / 7, 3)])
    return out


def tail(v, lower):
    assert len(v) == 30 and all(isfinite(x) and x > -999 for x in v)
    return st.quantiles(v, n=10, method="inclusive")[0 if lower else -1]


def build():
    b = bundle()
    assert b["version"] == "20270102.1"
    src = json.loads((BASE / "baseline.json").read_text())
    daily = json.loads((ROOT / "december.json").read_text())
    assert all(
        x["read"] == "2027-01-02" and len(x["weeks"]) == 4 for x in daily.values()
    )
    agency = b["sources"]
    cases = {c["id"]: c for c in b["cards"]}
    stress = {}
    hist = {str(y): [] for y in range(1991, 2021)}
    for key, c in cases.items():
        base = src[key]
        if "season" not in base:
            continue
        dry = c["kind"] == "dry"
        q = tail(base["season"], dry)
        assert q < c["limit"] if dry else q > c["limit"]
        stress[key] = dict(
            q=q,
            cut=("≤" if dry else "≥")
            + f" {q:.2f} "
            + ("°C" if c["kind"] == "hot" else "mm"),
        )
        if key == "au":
            continue
        for y, val in zip(hist, base["season"]):
            if val <= q if dry else val >= q:
                hist[y].append(key)
    assert len(stress) == 14
    extras = {
        "sea": "≥3/4",
        "yang": "水利部或长江委认定流域性大洪水及以上",
        "pac": "保留原海温门槛。礁区影响另查 NOAA CRW 和现场报告",
    }
    zones = {"th": "泰南", "my": "马来西亚", "id": "苏门答腊", "vn": "越南湄公河三角洲"}
    groups = {
        k: [v for n, v in daily.items() if n.startswith(k) and n[-1].isdigit()]
        for k in zones
    }
    assert all(len(g) == 3 for g in groups.values())
    groups.update({k: [x] for k, x in daily.items() if k in cases})
    assert len(groups) == 15
    budgets = {k: water(x) for k, x in groups.items()}

    def csvfile(filename, rows):
        with (ROOT / filename).open("w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)

    rows = [
        [
            "首版ID",
            "对象",
            "English",
            "Español",
            "时段",
            "原判据（保持不变）",
            "压力测试门槛（展示）",
            "未舍入分位值",
            "灾害或影响另查",
            "撤回或降级依据",
            "来源及日期",
            "原版数据或核验入口",
            "核查来源",
            "资料日期",
            "实况",
            "处置与复核日",
        ]
    ]
    for k, c in cases.items():
        rows.append(
            [
                k,
                *c["name"],
                c["start"] + " ~ " + c["end"],
                criterion(c),
                extras.get(k, stress.get(k, {}).get("cut")),
                stress.get(k, {}).get("q", ""),
                c["check"][0],
                c["reverse"][0],
                " | ".join(" ".join(agency[x]) for x in c["refs"]),
                " | ".join(c["urls"]),
                "",
                "",
                "",
                "",
            ]
        )
    csvfile("Stress-checks.csv", rows)
    csvfile(
        "December-water.csv",
        [
            [
                "ID",
                "地区",
                "点数",
                "当月日期（2026年12月，当地太阳时）",
                "周降雨 mm",
                "周陆面蒸发 mm",
                "雨减蒸发 mm",
                "根区湿度周均 0–1",
                "数据提取日，未标逐值发布日期",
                "NASA POWER GEOS-IT",
            ]
        ]
        + [
            [
                k,
                zones.get(k) or cases[k]["name"][0],
                len(groups[k]),
                f"{7*i+1}–{7*i+7} 日",
                *row,
                "2027-01-02",
                " | ".join(x["url"] for x in groups[k]),
            ]
            for k, v in budgets.items()
            for i, row in enumerate(v)
        ],
    )
    csvfile(
        "History.csv",
        [["年份", "一季度13点触线数", "触线ID（不含东澳、两题及太平洋）"]]
        + [[y, len(keys), " ".join(keys)] for y, keys in hist.items()],
    )
    return dict(
        cards=cases,
        stress=stress,
        budgets=budgets,
        hist=hist,
        sources=agency,
        urls={k: [x["url"] for x in g] for k, g in groups.items()},
    )


if __name__ == "__main__":
    data = build()
    encoded = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    result = (ROOT / "view.html").read_text().replace("%%DATA%%", encoded)
    (ROOT / "Extreme-2027.html").write_text(result, encoding="utf-8")
