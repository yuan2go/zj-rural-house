from pathlib import Path
from project_paths import version
import json, subprocess

P = Path(__file__).resolve().parent
import os

os.chdir(P)
names = [a[0] for a in json.load(open("raw/audit.json"))["shots"]]
titles = [
    "南偏东   /   入口与东院",
    "正南   /   三开间",
    "北侧   /   双桥与烟道",
    "东院   /   望向临时菜园",
    "东南   /   坡顶与退台",
    "室内   /   挑空起居室",
    "正西   /   六扇采光窗",
    "东副楼   /   西添柴 · 东炒菜",
    "北墙   /   烟管上坡转折",
    "同机位   /   隐藏临时菜园",
]
args = [
    "convert",
    "-size",
    "4000x4530",
    "xc:#f5f3eb",
    "-font",
    "Noto-Sans-CJK-SC",
    "-fill",
    "#203631",
    "-pointsize",
    "64",
    "-annotate",
    "+68+99",
    "浙东乡居    /    东院与山墙",
    "-pointsize",
    "36",
    "-annotate",
    "+3200+97",
    f"{version}     •     CYCLES     /     01–09",
]
for i, n in enumerate([0, 1, 9, 2, 8, 6, 4, 3, 5, 7]):
    w = 2560 if not i else 1264
    x = 68 if not i else 2660 if i < 3 else 68 + (i - 3) % 3 * 1296
    y = 162 if not i else 162 + (i - 1) * 817 if i < 3 else 1798 + (i - 3) // 3 * 829
    if i > 8:
        x = 68 + (i - 9) * 1296
    args += [
        "(",
        str(Path("images") / (names[n] + ".jpg")),
        "-resize",
        str(w) + "x",
        ")",
        "-geometry",
        f"+{x}+{y}",
        "-composite",
        "-pointsize",
        "34",
        "-annotate",
        f"+{x}+{y + w * 9 // 16 + 49}",
        ("01B" if n == 9 else f"{n + 1:02d}") + "    " + titles[n],
    ]
for j, t in enumerate(
    [
        "二层独立餐厨",
        "净宽 3700 mm     /     西侧开放添柴带 950 mm",
        "双锅灶 1050 × 1750 mm     /     东侧共用操作带 1100 mm",
        "柴堆 350 × 600 mm     /     外开运柴门 800 mm",
        "烟管中心 +4840 mm 穿墙，经 +5050 mm 转折，升至 +15400 mm。",
        "图像为建筑模型渲染。东侧菜园为临时展示用地。",
    ]
):
    args += [
        "-pointsize",
        "46" if not j else "34",
        "-annotate",
        f"+1450+{3580 + j * 98}",
        t,
    ]
args += ["-quality", "95", f"{version}_Photo_Views.jpg"]
subprocess.run(args, check=True)
