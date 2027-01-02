"""Build the offline edition, requiring only Python 3.10+."""

from pathlib import Path
import csv, json, statistics as st

ROOT = Path(__file__).resolve().parent


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def bundle():
    points = json.loads(read("baseline.json"))
    sources = json.loads(read("sources.json"))
    lines = [
        x.split("|")
        for x in read("outlook.txt").splitlines()
        if x and not x.startswith("#")
    ]
    assert len(lines) % 4 == 0
    cards = []
    for n in range(0, len(lines), 4):
        row, why, check, reverse = lines[n : n + 4]
        key, kind, refs, *place = row
        data = points[key]
        assert all(
            len(line) == 3 and all(line) for line in (place, why, check, reverse)
        )
        assert all(ref in sources for ref in refs.split(","))
        assert kind in ("dry", "wet", "hot", "seed", "river", "ocean")
        card = dict(
            id=key,
            kind=kind,
            refs=refs.split(","),
            name=place,
            why=why,
            check=check,
            reverse=reverse,
            xy=data["xy"],
        )
        start, end, nextday = "01-01", "03-31", "01-31"
        if key == "yang":
            start, end, nextday = "06-01", "08-31", "02-28"
        if key == "au":
            start, end, nextday = "04-01", "06-30", "04-01"
        if key == "pac":
            nextday = "01-14"
        card.update(start="2027-" + start, end="2027-" + end, next="2027-" + nextday)
        if "season" in data:
            vals = data["season"]
            assert len(vals) == 30
            limits = st.quantiles(vals, n=3, method="inclusive")
            card.update(
                limit=round(limits[0 if kind == "dry" else 1], 2),
                avg=round(st.mean(vals), 2),
                urls=[data["url"]],
            )
        if key == "sea":
            card.update(urls=[], limits=[])
            for area in ("th", "my", "id", "vn"):
                z = data["zones"][area]
                v = z["season"]
                card["limits"].append(
                    round(
                        min(
                            st.quantiles(v, n=5, method="inclusive")[0],
                            st.mean(v) * 0.7,
                        ),
                        6,
                    )
                )
                card["urls"].extend(z["urls"])
        if key == "pac":
            card.update(
                urls=["https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt"],
                limit=2,
            )
        if key == "yang":
            card.update(urls=["https://www.mwr.gov.cn/", "https://www.cjw.gov.cn/"])
        cards.append(card)
    assert len(cards) == len(points) == len(set(c["id"] for c in cards))
    return dict(issued="2027-01-02", version="20270102.1", sources=sources, cards=cards)


def criterion(c):
    if c["id"] == "sea":
        return (
            "至少二区 ≤ 各自上限（泰、马、印尼、越） "
            + ", ".join(map(str, c["limits"]))
            + " mm"
        )
    if c["id"] == "yang":
        return "长江干流至少一次官方编号。另核流域性大洪水认定"
    if c["id"] == "pac":
        return "JFM 传统 ONI ≥ +2.00 °C"
    if c["kind"] == "hot":
        return f"季均温 ≥ {c['limit']:.2f} °C"
    return "季雨量 " + ("≤" if c["kind"] == "dry" else "≥") + f" {c['limit']:.2f} mm"


def build():
    d = bundle()
    out = (
        read("view.html")
        .replace("%%COAST%%", read("land.path"))
        .replace(
            "%%BUNDLE%%", json.dumps(d, ensure_ascii=False).replace("<", "\\u003c")
        )
        .replace("%%CODE%%", read("view.js"))
    )
    (ROOT / "Global-Outlook.html").write_text(out, encoding="utf8")
    with (ROOT / "Checkpoints.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "版本",
                "编号",
                "观察对象",
                "English",
                "Español",
                "经度",
                "纬度",
                "开始",
                "结束",
                "检查日",
                "气候或事件判据",
                "机制",
                "要补的证据",
                "反向证据",
                "展望来源与日期",
                "验证来源",
                "实况",
                "数据发布日期",
                "原始证据链接",
                "复核意见",
            ]
        )
        for c in sorted(d["cards"], key=lambda x: x["next"]):
            w.writerow(
                [
                    d["version"],
                    c["id"],
                    *c["name"],
                    *c["xy"],
                    c["start"],
                    c["end"],
                    c["next"],
                    criterion(c),
                    c["why"][0],
                    c["check"][0],
                    c["reverse"][0],
                    " | ".join(" ".join(d["sources"][key]) for key in c["refs"]),
                    " | ".join(
                        [
                            u.replace(
                                "start=1981&end=2026", "start=2027&end=2027"
                            ).replace("start=1991&end=2026", "start=2027&end=2027")
                            for u in c["urls"]
                        ]
                    ),
                    "",
                    "",
                    "",
                    "",
                ]
            )


if __name__ == "__main__":
    build()
