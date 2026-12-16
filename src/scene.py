from verify_plan import *

names = [str(i) + "F" for i in range(1, 6)] + [
    "South_Elevation",
    "West_Elevation",
    "North_Elevation",
    "Section_NS",
    "East_Elevation",
]
titles = [
    "首层 · 庭院与暖屋",
    "二层 · 餐厨与夹层",
    "三层 · 卧室与洗晒",
    "四层 · 家庭活动",
    "五层 · 坡顶与露台",
    "南立面",
    "西立面",
    "北立面",
    "南北剖面  A–A",
    "东立面",
]
ink = "#193347"
teal = "#007971"
dim = "#496d89"
rust = "#bc582f"
glass = "#c3e4ee"


def scene(j):
    data = []
    plan = j < 5
    flip = right if j < 6 else not right if j == 7 else j == 6

    def X(x):
        return 12000 - x if flip else x

    def line(x, y, u, v, w=28, c=ink, l="WALL", m=True):
        data.append((l, "L", X(x) if m else x, y, X(u) if m else u, v, w, c))

    def txt(x, y, t, h=245, c=ink, l="NOTE", m=True):
        data.append(
            (
                l,
                "T",
                X(x) if m else x,
                y,
                orient(str(t)) if l == "ROOM" else str(t),
                h,
                c,
            )
        )

    def rect(x, y, u, v, c="none", edge=ink, l="WALL", m=True):
        a, b = sorted([X(x), X(u)]) if m else (x, u)
        data.append((l, "R", a, y, b, v, c, edge))

    def rail(x, y, u, v):
        line(x, y, u, v, 56, teal, "RAIL")

    def panel(y, t, h=285, c=ink):
        txt(22000, y, t, h, c, "TITLE", False)

    Y = -3750 if plan else -2000
    rect(-4750, Y + 350, 25900, Y + 21925, "none", ink, "TITLE", False)
    line(18200, Y + 350, 18200, Y + 21925, 36, ink, "TITLE", False)
    panel(Y + 21000, version + "   /   A–" + str(j + 1).zfill(2), 385, teal)
    panel(Y + 20340, "K2–N    /    北墙升顶烟道", 208, dim)
    panel(Y + 19630, titles[j], 515)
    panel(Y + 18700, "东副楼  ·  主方案", 325, rust)
    panel(Y + 1670, "A3    /    1 : 75    /    mm     ·     方案深化", 300)
    panel(Y + 910, "试排柱网 · 方案校核   ·   不供直接施工", 265, rust)
    for y in [17900, 2520, 7500]:
        line(18700, Y + y, 25400, Y + y, 25, dim, "TITLE", False)
    for a in range(4):
        rect(
            20000 + a * 1000,
            Y + 2850,
            21000 + a * 1000,
            Y + 3010,
            ink if a % 2 == 0 else "white",
            ink,
            "TITLE",
            False,
        )
    panel(Y + 4040, "橙线为平开门   /   棕色为试排柱", 230, rust)
    panel(Y + 3370, "0             1             2             3             4 m", 220)
    notes = [
        [
            "院门双开 2000   /   农库仅向庭院",
            "青框雨廊   /   橙框地下沉淀井",
            "电视墙两侧轴距 900  /  净 850",
            "夹层下预算 2430   /   挑空约 5100",
        ],
        [
            "双桥 2400 + 1000   /   敞开 8600",
            "东添西炒 1050×1750 · 燃气对置",
            "密封移门 1400   /   厨房低 150",
            "出墙 +4840  /  桥上净高 ≥2215",
        ],
        [
            "回归 4000 轴  /  独卫另设降噪井",
            "床体 1800×2000   /   衣柜深 580",
            "家政走道直达露台   ·   降差 50",
            "独卫内开   /   不挡阳台过道",
        ],
        [
            "活动区与梯厅相连，无固定隔墙",
            "阳台前沿与卧室外墙齐平",
            "阳台框内联动   /   净开 1320",
            "左侧副楼上方不建房",
        ],
        [
            "室内框 40㎡   /   露台 48㎡",
            "北角通气井 250 × 250",
            "双排架长 4230   /   中间净宽 1100",
            "室内不设洁具   /   露台水点独立",
        ],
        [
            "三分格框窗  /  窗间实墙 550",
            "上层主窗宽 3000   ·   窗台 750",
            "阳台门与卧室窗顶同高 2700",
            "门厅柱廊另行深化",
        ],
        [
            "坡顶沿南北起坡   ·   脊高 15100",
            "副楼平顶   ·   露台面 5350",
            "烟囱顶 +15400   ·   刚性抱箍",
            "西向防西晒中空 Low-E 窗",
            "3F 独卫明卫窗   /   磨砂玻璃",
        ],
        [
            "深沟净带 1500   ·   双桥 2400 + 1000",
            "后路 +2500   /   截水沟另详",
            "通气帽位置示意   ·   高度待核",
            "梯窗 1600 × 1350   /   台上 900",
            "首窗上方总下挂 ≤350，梁底待核",
        ],
        [
            "剖切主楼靠院开间中线，向西看",
            "夹层仅覆盖北侧   ·   南侧挑空",
            "北路高出沟底 2670 至 2850",
            "150mm 入户防汛单级踏步",
        ],
        [
            "屋顶 40%  /  斜面约 21.8°",
            "北墙升顶 +15400  /  抱箍间距 1500",
            "北侧支架节点待核",
            "邻界与进风条件需现场复核",
        ],
    ][j]
    if j in (0, 9):
        notes = notes[:2] + world["site"]["note"].split("，")
    for k, t in enumerate(notes):
        panel(
            Y + 6990 - k * 615,
            (t if j in [6, 9] or j == 0 and k >= 2 else orient(t)),
            263,
            dim,
        )
    if plan:
        f = F[j]
        i = j + 1
        panel(Y + 17000, "分区   /   控制面积   /   扣墙柱井 ㎡", 315, teal)
        for k, r in enumerate(f["rooms"]):
            p = Polygon(r["poly"])
            x, y, u, v = p.bounds
            data.append(
                (
                    "ZONE",
                    "P",
                    [(X(a), b) for a, b in r["poly"]],
                    ["#f4efe5", "#ecf3f6", "#e7f3ee"][k % 3],
                )
            )
            panel(
                Y + 16100 - k * 800,
                f"{orient(r['name'])}      {p.area / 1e6:.3f}    /    {net(f, r, j):.3f}",
            )
        panel(Y + 7950, "主楼完成面    " + format(Z[j], "+d"), 350, rust)
        txt(15400, 10700, "北  N", 310, ink, "TITLE", False)
        for x, y in [(15400, 8700), (15180, 9600), (15620, 9600)]:
            line(x, y, 15400, 10100, 42, ink, "TITLE", False)
        if j == 0:
            rect(*s["canopy"], "none", teal, "RAIL")
            txt(6050, 5950, "横向通道", 230)
        if j < 2:
            line(0, 11500, 12000, 11500, 95, ink)
            if j:
                for b in s["bridges"]:
                    rect(*b, "#efe4ca")
                txt(3400, 11220, "运柴", 180)
                txt(6000, 11180, "桥 +2500", 205)
                txt(6000, 12000, "150mm 入户防汛单级踏步", 205, rust)
                line(5240, 10040, 6740, 10040, 56, rust)
            if not j:
                txt(6000, 4700, "电视墙 2200", 203)

            txt(1380, 10790, "明沟 1500", 230, teal)
            txt(9820, 10800, "← 1.5%  场内收集待接驳", 225, teal)
        if j == 2:
            txt(5900, 5550, "洗晒通道", 220)
        if j == 4:
            rect(9500, 5000, 12000, 6200, "#edf3f5", "none", "ZONE")
        for w in f["walls"]:
            a, b, c, d = bounds(w, j)
            shape = box(min(a, c), min(b, d), max(a, c), max(b, d))
            for o in O:
                if o["f"] != i:
                    continue
                p = o["line"]
                v = o["face"] in ("W", "V", "E")
                if (v and a <= p <= c and d - b > c - a) or (
                    not v and b <= p <= d and c - a > d - b
                ):
                    h, k = o["start"], o["end"]
                    shape = shape.difference(
                        box(a - 1, h, c + 1, k) if v else box(h, b - 1, k, d + 1)
                    )
            for part in getattr(shape, "geoms", [shape]):
                if not part.is_empty:
                    rect(*part.bounds, ink)
        for w in f["rails"]:
            rail(*w)
        for y in [-3300, 13900]:
            line(5650, y, 6350, y, 33, teal, "DIM")
            txt(6000, y + 125, "A", 230, teal, "DIM")
        for o in O:
            if o["f"] != i:
                continue
            a, b, p = o["start"], o["end"], o["line"]
            v = o["face"] in ["V", "W", "E"]
            if v and p == 12000:
                p = 11900
            if v and p == 0:
                p = 100
            if v and p == 4000 and j >= 2:
                p += 100
            if not v:
                p += (
                    -100
                    if p == 10000
                    else 100
                    if p in (0, -1000) or p == 5000 and (a < 4000 or j == 4)
                    else 0
                )

            def seg(t):
                return (p + t, a, p + t, b) if v else (a, p + t, b, p + t)

            line(*seg(0), 202, "white", "OPEN")
            for t in (-35, 35):
                line(*seg(t), 20, teal, "OPEN")
            if o.get("stair"):
                for x in [a, (a + b) / 2, b]:
                    line(x, 9800, x, 10000, 34, ink, "OPEN")
            if o.get("frame"):
                for x in [a, a + 1000, a + 2000, b]:
                    line(x, 0, x, 200, 48, ink, "OPEN")
                txt(
                    (a + b) / 2,
                    -370,
                    f"框窗  {o['bottom']}–{o['top']}",
                    195,
                    teal,
                    "OPEN",
                )
            if o["face"] == "E":
                for y0 in [a, b]:
                    line(p - 100, y0, p + 100, y0, 24, ink, "OPEN")
                if not o["frosted"]:
                    line(p - 85, (a + b) / 2, p + 85, (a + b) / 2, 24, ink, "OPEN")
            if o["type"] == "侧门":
                txt(-3300, 2100, "东院侧门 1200", 218, teal, "DIM")
                line(-2020, 2100, -210, 2100, 18, teal, "DIM")
            if o["kind"] == "swing":
                for arc in arcs(o):
                    line(*arc[0], *arc[-1], 30, rust, "OPEN")
                    for u, vv in zip(arc[1:], arc[2:]):
                        line(*u, *vv, 12, rust, "OPEN")
            elif o["kind"] == "in_frame_sliding":
                start = b - o["jamb"] - o["stack"]
                for dy in (-65, -22, 22, 65):
                    line(start, p + dy, b - o["jamb"], p + dy, 18, teal, "OPEN")
                for pos in (a + o["jamb"], start, b - o["jamb"]):
                    line(pos, p - 90, pos, p + 90, 24, teal, "OPEN")
                txt((a + b) / 2, -225, "框内联动  /  净开 1320", 166, rust, "OPEN")
            elif o["kind"] in ("sliding", "folding"):
                txt(
                    p if v else (a + b) / 2,
                    (a + b) / 2 if v else p,
                    o["type"],
                    165,
                    rust,
                    "OPEN",
                )
        for c in f["columns"]:
            rect(*c, "#994831", ink, "COLUMN")
        if j < 3:
            rect(*s["secondary"], "#f1d3b3", rust, "MEP")
        if j:
            if j == 1:
                pts = world["smoke"]["route"]
                for v0, v1 in zip(pts[:2], pts[1:3]):
                    line(
                        12000 - v0[0],
                        v0[1],
                        12000 - v1[0],
                        v1[1],
                        250,
                        "#e4a773",
                        "MEP",
                    )
                    line(12000 - v0[0], v0[1], 12000 - v1[0], v1[1], 22, rust, "MEP")
            rect(*s["flue_box"], "#f1d3b3", rust, "MEP")
        if j == 1:
            txt(3425, 8870, "西添柴", 177, rust)
            txt(1350, 8530, "东炒菜", 177, rust)
        n = s["risers"][min(j, 3)] // 2
        end = 6200 + (n - 1) * s["going"][min(j, 3)]
        for a in [9500, 10700]:
            rect(a, 6200, a + 1100, end, "white", dim, "STAIR")
            for k in range(1, n - 1):
                line(
                    a,
                    6200 + s["going"][min(j, 3)] * k,
                    a + 1100,
                    6200 + s["going"][min(j, 3)] * k,
                    16,
                    dim,
                    "STAIR",
                )
            d = 1 if a == 9500 else -1
            if j == 4:
                d = -d
            x = a + 550
            y = 7250 + d * 820
            line(x, 7250 - d * 820, x, y, 42, teal, "STAIR")
            for t in [-135, 135]:
                line(x + t, y - d * 230, x, y, 38, teal, "STAIR")
        if j < 2:
            line(9500, 8440, 11800, 8440, 18, dim, "DIM")
        for k, t in enumerate(
            [
                ["电视墙两端", "按轴线各留 900", "扣墙后各 850"],
                [
                    "厨房横向分带",
                    "西添柴 950  /  灶体 1050",
                    "操作 1100  /  台面 600",
                    "柴门 800  /  柴桥 1000",
                    "两桥净距 900",
                    "立管转折 +5050",
                    "管顶 +15400",
                    "柴堆 350×600",
                ],
                ["主卧净距", "西 650  /  东 720", "床尾扣帘后 700", "独卫坐便前 650"],
                [
                    "阳台移门",
                    "洞内多轨 2800",
                    "框边各 50  /  叠扇 1380",
                    "预计净开 1320",
                ],
                ["坡顶北窗", "窗台 +12200", "窗顶 +13400", "檐下余 700"],
            ][j]
        ):
            txt(15450, 3950 - k * 460, t, 222, rust, "DIM")
        txt(10750, 5680, "到达" if j == 4 else "上行起点", 213, teal)
        for t, x, y, u, v in f["items"]:
            rect(x, y, u, v, "#fffdfa", dim, "FIT")
            if t == "床":
                line(u - 100, y + 55, u - 100, v - 55, 60, ink, "FIT")
            if t == "厕":
                if u - x > v - y:
                    line(x + 65, y + 40, x + 65, v - 40, 40, teal, "FIT")
                else:
                    line(x + 40, v - 65, u - 40, v - 65, 40, teal, "FIT")
            if t and t != "柴灶":
                txt(
                    (x + u) / 2,
                    (y + v) / 2,
                    "双人床" if t == "双床" else t,
                    min(195, (u - x) * 0.91 / len(t)),
                    ink,
                    "FIT",
                )
        if j == 1:
            for px, y in world["kitchen"]["pots"]:
                import math

                for k in range(36):

                    def circ(n):
                        return 12000 - px + 355 * math.cos(
                            n * math.pi / 18
                        ), y + 355 * math.sin(n * math.pi / 18)

                    line(*circ(k), *circ(k + 1), 18, dim, "FIT")

        if j == 0:
            rect(*s["trap"], "none", rust, "MEP")
        for r in f["rooms"]:
            txt(*r["label"], r["name"], 245, ink, "ROOM")
        rect(*f["shaft"], "#f2dccb", rust, "MEP")
        for t, x, y in f["mep"]:
            if t == "风":
                line(x, y, x - 420, y - 620, 20, rust, "MEP")
                txt(x - 900, y - 650, "风 Φ150", 185, rust, "MEP")
            elif t == "水" and j == 1:
                line(x, y, x + 410, y - 430, 16, teal, "MEP")
                txt(x + 440, y - 535, "水", 156, teal, "MEP")
            elif t == "烟":
                txt(x, y, t, 156, ink, "MEP")
            else:
                txt(x, y, t, 187, rust, "MEP")
        for k, msg in enumerate(
            [
                "踏面 " + str(s["going"][min(j, 3)]),
                "梯段净宽 1100",
                "投影 1960 + 余 280" if j < 2 else "投影 2240",
                "核查见报告",
            ]
        ):
            txt(15450, 7100 - k * 480, msg, 225, dim, "DIM")
        xs = s["axes"][0]
        ys = (
            ([-1000] if j >= 2 else [])
            + [0, 5000, 6200, 10000]
            + ([11500] if j < 2 else [])
        )
        for k, x in enumerate(xs):
            txt(x, 15100, 5 - k, 290, teal, "DIM")
        for k, y in enumerate(s["axes"][1]):
            txt(-3000, y, "ABC"[k], 290, teal, "DIM")
    else:
        south = j == 5
        north = j == 7
        sec = j == 8
        xs = (
            [0, 4000, 8000, 12000] if south or north else [-1000, 0, 5000, 10000, 11500]
        )
        ys = Z + [15100]
        panel(Y + 17000, "主楼完成面    /    mm", 320, teal)
        for k, z in enumerate(Z):
            panel(Y + 15900 - 920 * k, str(k + 1) + " F      " + format(z, "+d"), 340)
        panel(Y + 10100, "坡顶檐口   +14100", 300)
        panel(Y + 9120, "屋脊   +15100", 300)
        line(-1500, 0, 13200, 0, 48)

        def fence(a, b, z):
            rail(a, z + 1150, b, z + 1150)
            for x in range(a, b + 1, 200):
                line(x, z, x, z + 1150, 17, teal, "RAIL")

        if south or north:
            rect(4000, 0, 12000, 14100, "#f7f5ef")
            rect(4000, 14100, 12000, 15100, ink)
            rect(0, -150, 4000, 5350, "#eeeae0")
            fence(0, 4000, 5350)
            if south:
                rect(0, -150, 4000, 1950, "#f1eddf")
            for z in Z[2:]:
                line(4000, z, 12000, z, 60)
            rect(9120, 14200, 9230, 15500, dim)
            a = 12000 - world["chimney"][0]
            if south:
                rect(a - 125, 15100, a + 125, 15400, dim)
                line(a - 180, 15400, a + 180, 15400, 60, ink)
        else:
            for k, z in enumerate(Z):
                x = 0 if k < 2 else 5000 if k == 4 else -1000
                top = Z[k + 1] if k < 4 else 14100
                if not sec:
                    rect(x, z, 10000, top, "#f5f3ea")
                else:
                    if k != 1:
                        rect(x, z, x + 200, top, ink)
                    else:
                        rect(0, z, 200, top, ink)
                    rect(9800, z, 10000, top, ink)
                    if k:
                        rect(
                            5000 if k == 1 else -1000,
                            z - s["depthBuild"][k - 1],
                            10000,
                            z,
                            ink,
                        )
                    if k in (2, 3):
                        line(
                            5000 if k == 2 else 4600,
                            z,
                            5000 if k == 2 else 4600,
                            top,
                            75,
                        )
                    if k in (2, 3):
                        line(
                            6350 if k == 2 else 5850,
                            z,
                            6350 if k == 2 else 5850,
                            top,
                            70,
                        )
                    if k == 0:
                        line(7000, z, 7000, top, 70)
            for a, b in zip(s["roof"], s["roof"][1:]):
                line(*a, *b, 140)
            fence(-1000, 5000, 11350)
            if sec:
                for o in O:
                    if (
                        o["face"] not in ["S", "N"]
                        or not o["start"] <= 6000 <= o["end"]
                    ):
                        continue
                    x = min(o["line"], 9800)
                    lo = o["bottom"]
                    hi = o["top"]
                    rect(x, lo, x + 200, hi, "white", "white", "OPEN")
                    rect(x + 70, lo, x + 130, hi, glass, teal, "OPEN")
                for z in Z[2:4]:
                    rect(200, z - s["beam_drop"], 550, z, ink)
                    txt(2240, z - 680, "梁底 +" + str(z - s["beam_drop"]), 212, rust)
                rect(4650, 4950, 5000, 5400, ink)
                txt(7470, 4620, "板下 2530  /  梁下 2300", 212, rust)
                txt(2380, 3500, "高窗 2950–4800", 215, teal)
                txt(2380, 1180, "下窗 450–2400", 215, teal)
                txt(2380, 1940, "实墙带 550", 210, rust)
                _, _, h, b = s["loft_band"]
                rect(-92, h - b / 2, 0, h + b / 2, rust)
                txt(11420, 3740, "150mm 入户防汛单级踏步", 215, rust)
                line(10000, 2650, 10000, 2500, 70, rust)
                line(10000, -260, 11500, -260, 80)
                line(11500, -260, 11500, 2500, 180)
                line(11500, 2500, 13400, 2500, 90)
                for x, y, t in [
                    (2200, 2550, "挑空 约5100"),
                    (7470, 1280, "储藏"),
                    (7470, 3970, "后厅"),
                    (2260, 6850, "次卧"),
                    (2200, 9840, "次卧"),
                    (7350, 12700, "多功能房"),
                    (12400, 3060, "后路"),
                ]:
                    txt(x, y, t, 260)
                rect(10000, 2350, 11500, 2500, dim)
                rect(4950, 0, 5050, 1600, ink)
                txt(11040, 480, "沟底 −260", 198, teal)
                txt(7440, 2060, "板下 2430", 205, rust)
                txt(7470, 7620, "板下 2750", 205, rust)
        for o in O:
            if o["face"] != ["S", "E", "N", "-", "W"][j - 5]:
                continue
            if south and o["f"] == 1 and o["line"] == 5000:
                continue
            a, b = o["start"], o["end"]
            z, h = o["bottom"], o["top"]
            if j == 6:
                rect(a, z, b, h, "#b0c4c4" if o["frosted"] else glass, ink, "OPEN")
                if not o["frosted"]:
                    line((a + b) / 2, z, (a + b) / 2, h, 40, ink, "OPEN")
                else:
                    txt((a + b) / 2, (z + h) / 2, "磨砂", 175, ink, "OPEN")
                txt(
                    (a + b) / 2,
                    z - 210,
                    str(b - a) + " × " + str(h - z),
                    160,
                    teal,
                    "DIM",
                )
                continue
            rect(a, z, b, h, glass, ink, "OPEN")
            for k in [1.5] if o.get("stair") else (1, 2):
                line(a + (b - a) * k / 3, z, a + (b - a) * k / 3, h, 22, dim, "OPEN")
            if o.get("frame"):
                t = o["frame"]
                q = h - o["transom"]
                rect(a + t, z + t, b - t, h - t, "none", ink, "OPEN")
                line(a, q, b, q, 52, ink, "OPEN")
                for d in (a, b - 1000):
                    rect(d + 99, z + 100, d + 901, q - 57, "none", dim, "OPEN")
                if o["f"] == 2:
                    rect(a - 94, h, b + 94, h + 105, rust, rust, "OPEN")
        if j == 6 and not right or j == 9 and right:
            rect(5000, -150, 10000, 5350, "#ebe6d9")
            rect(0, -150, 5000, 1950, "#f6f4eb")
            fence(5000, 10000, 5350)

            g = next(o for o in O if o["type"] == "侧门")
            a, b, z, h = [g[k] for k in ("start", "end", "bottom", "top")]
            rect(a, z, b, h, dim, ink, "OPEN")
            for n in range(1, 16):
                line(a + n * 75, z, a + n * 75, h, 14, ink, "OPEN")
            line((a + b) / 2, z, (a + b) / 2, h, 23, "white", "OPEN")
            rect(-45, h, 5045, h + 100, ink)
            txt(2100, 2650, "侧门 1200 × 2100", 202, rust)
        if north or j == 9:
            route = world["smoke"]["route"]

            def project(v):
                return (12000 - v[0] if north else v[1], v[2])

            for v0, v1 in zip(route, route[1:]):
                line(*project(v0), *project(v1), 250, dim, "MEP")
                line(*project(v0), *project(v1), 50, "#9ab7be", "MEP")
            a, h = project(route[-1])
            line(a - 185, h, a + 185, h, 70, ink, "MEP")
            for z in world["smoke"]["brackets"]:
                line(a - 150, z, a + 150, z, 42, ink, "MEP")
            if north:
                txt(1810, 6450, "出墙 +4840", 200, rust)
                txt(1800, 7040, "转折 +5050", 200, rust)
                txt(1750, 7700, "外径 250  /  坡角 9.18°", 194, teal)
                txt(1830, 8850, "管顶 +15400", 210, teal)
                for x, y, u, v in s["bridges"]:
                    rect(x, 2310, u, 2500, "#d7e4e6")
            else:
                txt(12200, 12900, "抱箍 @1500", 202, rust)
        if south:
            a, b, h, d = s["loft_band"]
            rect(12000 - b, h - d / 2, 12000 - a, h + d / 2, rust, rust, "OPEN")
            for z in Z[2:4]:
                fence(8000, 12000, z)
            fence(4000, 12000, 11350)
    for y in [max(ys) + 1040, min(ys) - 1000]:
        line(xs[0], y, xs[-1], y, 17, dim, "DIM")
        for x in xs:
            line(x - 70, y - 110, x + 70, y + 110, 22, dim, "DIM")
        for a, b in zip(xs, xs[1:]):
            txt((a + b) / 2, y + 213, b - a, 216, dim, "DIM")
        txt(
            (xs[0] + xs[-1]) / 2,
            y + (657 if y > 0 else -420),
            xs[-1] - xs[0],
            245,
            dim,
            "DIM",
        )
    for x in [xs[0] - 1230, xs[-1] + 1230]:
        line(x, ys[0], x, ys[-1], 18, dim, "DIM")
        for y in ys:
            line(x - 90, y - 70, x + 90, y + 70, 22, dim, "DIM")
        for a, b in zip(ys, ys[1:]):
            txt(x + 460, (a + b) / 2, b - a, 210, dim, "DIM")
    return data, Y
