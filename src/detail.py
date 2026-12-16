"""K2-N enlarged plan and flue projection. Reads the plotted second floor and model."""

from pathlib import Path
from drawing_fonts import cairo_input
import json, math, cairosvg
from shapely.geometry import box
from shapely.ops import nearest_points

root = Path(__file__).resolve().parents[1]
s = json.loads((root / "spec.json").read_text())
p = root / s["version"]
v = (p / "svg/2F.svg").read_text()
import re

v = re.sub(r'<text [^>]*>明沟 1500</text>|<line x1="12000" y1="-8190"[^>]*/>', "", v)
a = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1650 1310" font-family="Noto Sans CJK SC,sans-serif"><rect width="1650" height="1310" fill="#faf9f4"/>'
]
ink = "#193347"
rust = "#ab4b27"
teal = "#007971"


def t(x, y, m, h=21, c=ink):
    a.append(f'<text x="{x}" y="{y}" font-size="{h}" fill="{c}">{m}</text>')


def line(x, y, u, b, w=2, c=teal):
    a.append(
        f'<path d="M{x} {y}L{u} {b}" fill="none" stroke="{c}" stroke-width="{w}"/>'
    )


t(55, 67, "二层餐厨   /   柴堆转角与北墙烟道", 39)
t(1310, 65, f"{s['version']}     ·     K2–N", 26, teal)
line(55, 97, 1595, 97)
a.append(
    '<svg x="55" y="132" width="842" height="1120" viewBox="7600 -10800 4510 6000">'
    + v.split(">", 1)[1]
)
items = {m: box(*r) for m, *r in s["floors"][1]["items"]}
t(942, 179, "01    西侧添柴带", 29, teal)
t(942, 230, "柴堆 350 × 600 mm     /     西添柴，东炒菜")
for i, item in enumerate(["餐桌", "柴灶"]):
    p1, p2 = nearest_points(items["柴堆"], items[item])
    x, y, u, b = [
        55 + (q.x - 7600) * 842 / 4510
        if k % 2 == 0
        else 132 + (10800 - q.y) * 1120 / 6000
        for k, q in enumerate([p1, p1, p2, p2])
    ]
    line(x, y, u, b, 4, rust)
    t((x + u) / 2 - 8, (y + b) / 2 - 7, chr(65 + i), 22, rust)
    t(
        942,
        288 + 49 * i,
        chr(65 + i)
        + "    柴堆至"
        + item
        + "最近角点     "
        + format(p1.distance(p2), ".1f")
        + " mm",
        23,
        rust,
    )
t(942, 398, "按直径 700 mm 圆盘校验，较窄处余量约 21 mm。")
t(942, 442, "木柴按边界码齐，椅子按图示位置收回。")
t(942, 487, "左图北向朝上，橙色粗线表示门上方烟管投影。", 19)
line(942, 535, 1590, 535, 1)
t(942, 598, "02    运柴桥上方烟管", 29, teal)
t(942, 647, "从北向南看，左东右西。局部投影仅示出墙与转折。", 19)
r = s["smoke"]["route"]
A, B = r[1:3]
d = s["smoke"]["diameter"]
road = s["road"]
X = lambda x: 1000 + (9450 - x) * 0.25
Y = lambda z: 895 - (z - 4500) * 0.25
for w in [d / 4, 2]:
    line(X(A[0]), Y(A[2]), X(B[0]), Y(B[2]), w, ink if w > 2 else "white")
    line(X(B[0]), Y(B[2]), X(B[0]), 685, w, ink if w > 2 else "white")
t(946, 746, "出墙 +" + str(A[2]), 22, rust)
t(1300, 840, "转折 +" + str(B[2]), 22, rust)
t(
    942,
    943,
    "水平 1300 mm    /    抬升 210 mm    /    %.2f°"
    % math.degrees(math.atan2(B[2] - A[2], A[0] - B[0])),
)
t(
    942,
    1018,
    "保守净高    %d − %d − %d = %d mm" % (A[2], d // 2, road, A[2] - d // 2 - road),
    24,
    teal,
)
t(942, 1078, "外径按 250 mm。接头、保温与安装误差须复核。")
t(942, 1131, "立管沿主楼北墙升至 +15400，支架间距 1500 mm。")
t(942, 1230, "方案核对图   /   单位 mm   /   不供直接施工", 19, rust)
v = "".join(a) + "</svg>"
(p / "K2N_Detail.svg").write_text(v)
cairosvg.svg2png(bytestring=cairo_input(v), write_to=str(p / "K2N_Detail.png"), scale=1.5)
