"""Assemble unmodified camera outputs, cross-check revision and export a sheet index."""

import csv, hashlib, json, subprocess
from pathlib import Path
import os

os.chdir(Path(__file__).resolve().parents[1])
s = json.load(open("spec.json"))
v = s["version"]
out = Path(v)
r = Path("render3d")
audit = json.load(open(r / "geometry_check.json"))
assert (
    audit["spec_sha256"] == hashlib.sha256(Path("spec.json").read_bytes()).hexdigest()
)
report = json.load(open(out / "report.json"))
assert not report["failed"] and all(audit["checks"].values())
with (out / "openings.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(
        [
            "序号",
            "楼层",
            "朝向或内墙",
            "类型",
            "墙线",
            "起点",
            "终点",
            "洞宽",
            "底标高",
            "顶标高",
            "洞高",
            "备注",
        ]
    )
    for n, q in enumerate(s["openings"], 1):
        assert audit["audit"]["openings"].count(q) == 1
        w.writerow(
            [
                n,
                str(q["f"]) + "F",
                q["face"],
                q["type"],
                q["line"],
                q["start"],
                q["end"],
                q["end"] - q["start"],
                q["bottom"],
                q["top"],
                q["top"] - q["bottom"],
                "半层平台上 900" if q.get("stair") else q.get("glass", ""),
            ]
        )
im = sorted((r / "output/blender").glob("*_Beauty.png"))
assert len(im) == 7
args = [
    "convert",
    "-size",
    "3152x2660",
    "xc:#f8f7f2",
    "-font",
    "Noto-Sans-CJK-SC",
    "-fill",
    "#193e3a",
    "-pointsize",
    "53",
    "-annotate",
    "+44+85",
    "浙派乡居    /    东院餐厨与北墙烟道",
    "-pointsize",
    "38",
    "-annotate",
    "+2654+81",
    v + "    ·    01 — 07",
]
for i, (n, title) in enumerate(
    [
        (1, "南偏东  ·  入口与分段框窗"),
        (7, "西立面  ·  六扇西窗"),
        (3, "北侧  ·  四组平台窗与双桥"),
        (2, "正南  ·  五层主楼与东院"),
        (4, "庭院  ·  临时菜园"),
        (5, "东南  ·  露台与屋面"),
        (6, "室内  ·  客厅挑空"),
    ]
):
    x, y, w = [
        (40, 132, 2048),
        (2120, 132, 992),
        (2120, 924, 992),
        (40, 1740, 744),
        (816, 1740, 744),
        (1592, 1740, 744),
        (2368, 1740, 744),
    ][i]
    args += [
        "(",
        str(im[n - 1]),
        "-resize",
        str(w) + "x",
        ")",
        "-geometry",
        f"+{x}+{y}",
        "-composite",
        "-pointsize",
        "28",
        "-annotate",
        f"+{x}+{y + w * 3 // 4 + 34}",
        f"0{n}   {title}",
    ]
args += [
    "-fill",
    "#367165",
    "-pointsize",
    "33",
    "-annotate",
    "+40+2450",
    "二层餐厨西添东炒，运柴桥宽 1000 mm。烟管出墙 +4840，转折 +5050，沿主楼北墙升至 +15400。",
    "-pointsize",
    "28",
    "-annotate",
    "+40+2530",
    "桥面至管底保守净高 2215 mm。抱箍节点、保温外径及平台梁底待专项复核。",
    "-quality",
    "94",
    v + "_Views.jpg",
]
subprocess.run(args, check=True)
