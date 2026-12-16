from area import *
from pathlib import Path
from shapely.geometry import Point
import json, sys, csv

root = Path(__file__).resolve().parents[1]
s = json.loads((root / "spec.json").read_text())
from coords import local
from opening_table import write_openings

world = s
right = True
s = local(world)
version = world["version"]
out = root / version
F = s["floors"]
O = s["openings"]
Z = s["levels"]
A = s["annex"]


def orient(t):
    return t.translate(str.maketrans("东西左右", "西东右左")) if right else t


def verify():
    out.mkdir(exist_ok=True)
    errors = []
    ok = []
    rows = []
    details = []

    def test(name, cond):
        (ok if cond else errors).append(name)
        if not cond:
            print("FAIL", name)

    test(
        "总尺寸",
        s["axes"][0] == [0, 4000, 8000, 9450, 12000]
        and all(
            f["main"] == [4000, 0 if j < 2 else -1000, 12000, 10000]
            for j, f in enumerate(F)
        ),
    )
    test(
        "标高及净高预算",
        Z == [0, 2650, 5400, 8400, 11400]
        and Z[1] - s["road"] == Z[1] - A[1] == 150
        and [b - a - d for a, b, d in zip(Z, Z[1:], s["depthBuild"])]
        == [2430, 2530, 2750, 2750],
    )
    test(
        "无梯井及顶卫",
        not any(k in str(s) for k in ["电梯", "elevator", "预留井"])
        and not any(k in str(F[-1]) for k in ["卫", "厕"]),
    )
    test("版本", bool(version) and world["version"] == version)
    test(
        "双桥",
        world["bridges"] == [[4800, 10000, 7200, 11500], [8100, 10000, 9100, 11500]],
    )
    test(
        "东副楼",
        world["annex_side"] == "right"
        and all(f["main"][0] == 0 and f["main"][2] == 8000 for f in world["floors"]),
    )
    west = [o for o in world["openings"] if o["face"] == "W"]
    test("全栋57洞", len(O) == 57)
    test(
        "西窗坐标",
        [[o[k] for k in ("f", "start", "end", "bottom", "top")] for o in west]
        == [
            [1, 1200, 2400, 1000, 2100],
            [2, 1200, 2400, 3600, 4800],
            [3, 1200, 2400, 6300, 7800],
            [3, 3350, 4100, 6850, 7500],
            [4, 1200, 2400, 9300, 10800],
            [5, 6900, 8100, 12600, 13800],
        ],
    )
    test(
        "西窗材质及位置",
        all(
            o["line"] == 0
            and o["frosted"] == (o["start"] == 3350)
            and o["glass"] == "Low-E"
            for o in west
        ),
    )
    test(
        "西山墙外轮廓余量",
        min(
            15100 - 0.4 * abs(y - 7500) - west[-1]["top"]
            for y in [west[-1]["start"], west[-1]["end"]]
        )
        > 1000,
    )
    test(
        "东侧禁排",
        not world["site"]["east_discharge"]
        and world["ditch"] == [-350, -170]
        and world["site"]["drain"] == "internal_pending",
    )
    test("书架", ["书架", 200, 2550, 600, 4150] in world["floors"][3]["items"])
    test("树位", world["landscape"]["trees"][0][:2] == [14600, 9090])
    test("木线", world["loft_band"] == [4000, 8000, 2475, 120])
    for j, f in enumerate(F):
        i = j + 1
        ops = [o for o in O if o["f"] == i]
        tag = str(i) + "F "
        test(
            tag + "梯井",
            f["core"]["折返梯"] == [9450, 6200, 12000, 10000]
            and s["flight"] >= 1080
            and s["clear"] == 2300,
        )
        if j < 4:
            n = s["risers"][j]
            r = (Z[i] - Z[j]) / n
            g = s["going"][j]
            run = g * (n // 2 - 1)
            p = 9800 - 6200 - run
            details.append([i, r, g, run, p, 2 * r + g])
            test(
                tag + "级数及舒适度",
                n == [16, 16, 18, 18][j]
                and r <= 175
                and g == 280
                and 600 <= 2 * r + g <= 630
                and p >= 1150,
            )
            test(tag + "梯段投影" + str(run), run == (1960 if j < 2 else 2240))
            (w,) = [o for o in ops if o.get("stair")]
            test(
                tag + "平台窗",
                w["bottom"] - (Z[j] + Z[i]) / 2 == 900
                and w["top"] == w["bottom"] + 1350
                and w["line"] == 10000
                and (12000 - w["end"], 12000 - w["start"]) == (550, 2150),
            )
            upper = (Z[i] + Z[i + 1]) / 2 if i < 4 else s["roof"][0][1]
            limits = s["stair_window_clearance"]
            test(
                tag + "上方平台或檐口最大允许总下挂",
                upper - w["top"] - limits["max_total_drop"][j]
                == limits["required"]
                == 100,
            )
            if i < 4:
                test(
                    tag + "上方平台板底",
                    upper - s["slab"] - w["top"] >= limits["required"],
                )
            if limits["beam_as_built"] is not None:
                test(
                    tag + "实测梁下净距",
                    upper - w["top"] - limits["beam_as_built"][j] >= limits["required"],
                )
            test(
                tag + "窗跨层避柱井",
                opening(w).intersection(unary_union(blocks(F[i]))).area == 0,
            )
            test(
                tag + "梯窗侧余量",
                12000 - w["end"] - 350 == 200 and 2500 - (12000 - w["start"]) == 350,
            )
            test(tag + "湿区", f["wet_core"] == [8000, 7500, 9450, 10000])
        test(tag + "通气井", f["shaft"] == [9050, 9550, 9300, 9800])
        for t, x, y in f["mep"]:
            if t == "污":
                test(
                    tag + "立管" + str(x),
                    all(
                        any(
                            box(*a).contains(Point(x, y))
                            for a in [b["shaft"], b.get("extra", [0, 0, 0, 0])]
                        )
                        for b in F[:i]
                    ),
                )
        stair = box(9500, 6200, 11800, 8440)
        cols = unary_union(blocks(f))
        ws = unary_union(list(walls(f, j, [o for o in ops if o["kind"] != "window"])))
        test(tag + "柱与楼梯", not cols.intersection(stair).area)
        if i == 1:
            test("电视墙实宽", box(4900, 4950, 7100, 5050).within(ws))
            test(
                "电视墙两端成品净宽850",
                all(
                    not ws.intersection(box(x, 4950, x + 850, 5050)).area
                    for x in [4050, 7100]
                ),
            )
        if i == 2:
            test(
                "仅一樘密封门",
                len([o for o in ops if o["line"] == 4000 and o["kind"] == "sliding"])
                == 1,
            )
            test(
                "门桥对应",
                all(
                    any(a <= o["start"] < o["end"] <= u for a, b, u, v in s["bridges"])
                    for o in ops
                    if o["face"] == "N" and o["kind"] == "swing"
                ),
            )
        items = []
        for a in f["items"]:
            p = box(*a[1:])
            test(
                tag + str(world["floors"][j]["items"][len(items)]),
                p.intersection(unary_union([solid(f, j), *items, stair])).area < 0.01,
            )
            items.append(p)
        obs = unary_union([cols, ws, stair, *items])
        sweeps = []
        for o in ops:
            k = tag + "D" + str(ops.index(o) + 1)
            test(k + "洞柱", opening(o).intersection(cols).area < 0.01)
            test(
                k + "洞井梯家具",
                opening(o).intersection(unary_union([stair, *blocks(f), *items])).area
                < 0.01,
            )
            for a in arcs(o):
                p = Polygon(a)
                test(
                    k + "扫掠", p.intersection(unary_union([obs, *sweeps])).area < 0.01
                )
                sweeps.append(p)
            if o["kind"] == "in_frame_sliding":
                clear = o["end"] - o["start"] - 2 * o["jamb"] - o["stack"]
                test(
                    k + "框内净开" + str(clear),
                    o["leaves"] == 4
                    and clear >= 1300
                    and o["stack"] >= (o["end"] - o["start"] - 2 * o["jamb"]) / 2,
                )
                obs = obs.union(box(o["start"], 0, o["start"] + o["jamb"], 200)).union(
                    box(o["end"] - o["stack"] - o["jamb"], 0, o["end"], 200)
                )
            if o["kind"] == "sliding":
                a, b, p, v = door(o)
                need = (b - a) / o["leaves"] + 100

                def has(x, y):
                    from shapely.geometry import LineString

                    l = LineString([(p, x), (p, y)] if v else [(x, p), (y, p)])
                    return ws.buffer(0.01).covers(l) and cols.intersection(l).length < 1

                test(
                    k + "推拉收纳墙",
                    has(a - need, a) and has(b, b + need)
                    if o["leaves"] == 2
                    else has(a - need, a) or has(b, b + need),
                )
        for r in f["rooms"]:
            p = Polygon(r["poly"])
            rows.append([i, orient(r["name"]), p.area / 1e6, net(f, r, j)])
            test(
                tag + orient(r["name"]) + "范围",
                p.is_valid
                and box(0, -1000, 12000, 10000).covers(p)
                and (j < 2 or p.bounds[0] >= 4000 or r["name"] == "晒衣露台"),
            )
        if i in (3, 4):
            w, d = sorted(
                [o for o in ops if o["face"] == "S"], key=lambda o: o["start"]
            )
            test(
                tag + "南面",
                w["line"] == f["rails"][0][1] == -1000
                and w["top"] == d["top"] == Z[j] + 2700,
            )
            test(
                tag + "阳台门型",
                d["kind"] == "in_frame_sliding" and d["end"] - d["start"] == 2800,
            )
            for a in f["items"]:
                t, x, y, u, v = a
                if t == "床":
                    test(
                        tag + "次卧靠墙",
                        a[1:] == [5800, 400, 7950, 2400]
                        and ws.covers(box(u, 400, u + 20, 2400)),
                    )
                    test(
                        tag + "次卧床尾与两侧上下床区",
                        all(
                            obs.intersection(q).area == 0
                            for q in [
                                box(x - 1600, y, x, v),
                                box(x, y - 1100, 7800, y),
                                box(x, v, u, v + 1100),
                            ]
                        ),
                    )
                    continue
                if t not in ["床", "双床"] or u - x < 1800:
                    continue
                test(
                    tag + "双人床" + str(x),
                    all(
                        obs.intersection(b).area < 0.1
                        for b in [
                            box(x - 600, y, x, v),
                            box(u, y, u + 600, v),
                            box(x, v, u, v + 700)
                            if t == "床"
                            else box(x, y - 700, u, y),
                        ]
                    ),
                )
        if i == 3:
            test("床尾及帘", s["bed"][1] - 400 >= 700 and s["bed"][1] - 200 >= 700)
            test(
                "洗烘前区",
                not unary_union([obs, *sweeps])
                .intersection(box(4350, 5050, 4950, 6050))
                .area,
            )
        if i == 2:
            it = {a[0]: a[1:] for a in f["items"]}
            wt = {a[0]: a[1:] for a in world["floors"][1]["items"]}
            test(
                "灶体",
                wt["柴灶"] == [9050, 8050, 10100, 9800]
                and wt["燃气"] == [11200, 7800, 11800, 8580],
            )
            test("添柴带", obs.intersection(box(2950, 8050, 3900, 9800)).area == 0)
            test(
                "东墙排风",
                ["风", 12000, 8190] in world["floors"][1]["mep"] and s["air"] == 150,
            )
            test(
                "灶前1100",
                not obs.intersection(box(800, 7800, 1900, 9200)).area
                and box(*it["冰箱"]).distance(box(*it["燃气"])) == 800,
            )
            test(
                "活动椅后600",
                all(
                    not obs.intersection(box(a[1], a[4], a[3], a[4] + 600)).area
                    for a in f["items"]
                    if a[0] == "椅"
                ),
            )
            test(
                "餐桌四向",
                wt["餐桌"] == [8950, 5700, 10300, 6500]
                and wt["餐桌"][1] - wt["卡座"][3] == 50
                and wt["冰箱"][0] - wt["餐桌"][2] >= 750
                and wt["柴灶"][1] - max(a[4] for a in f["items"] if a[0] == "椅")
                >= 1050,
            )
            test(
                "厨房西门",
                [(o["start"], o["end"]) for o in ops if o["face"] == "V"]
                == [(5350, 6750)],
            )
        wc_block = obs.union(solid(f, j))  # 前净深止于关门后的内墙完成面
        toilets = [a for a in f["items"] if a[0] == "厕"]
        test(
            tag + "坐便数量",
            len(toilets) == len(f["toilet_faces"]) == [1, 1, 2, 1, 0][j],
        )
        for n, ((_, x, y, u, v), face) in enumerate(zip(toilets, f["toilet_faces"])):

            def approach(depth):
                return (
                    box(x, y - depth, u, y)
                    if face == "south"
                    else box(x - depth, y, x, v)
                )

            lo, hi = 0, 4000
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if wc_block.intersection(approach(mid)).area:
                    hi = mid
                else:
                    lo = mid
            test(tag + "坐便" + str(n + 1) + "前净深" + str(lo), lo >= 600)
        if i == 3:
            test(
                "主卫全套位置",
                world["floors"][2]["items"][-4:-1]
                == [
                    ["淋", 1450, 4050, 2350, 5050],
                    ["厕", 700, 4400, 1150, 5050],
                    ["盆", 350, 3250, 1250, 3750],
                ],
            )
            test(
                "主卫内框",
                all(
                    ws.covers(box(*q))
                    for q in [
                        (11800, 3250, 11810, 5050),
                        (9650, 3150, 11800, 3250),
                        (9650, 5050, 11800, 5150),
                        (9550, 4000, 9650, 5050),
                    ]
                ),
            )
            test(
                "主卫内开",
                any(
                    o["line"] == 9600
                    and o["side"] == 1
                    and o["hinge"] == "start"
                    and o["start"] == 3250
                    and o["end"] == 4000
                    for o in ops
                ),
            )
            arc = Polygon(next(arcs(next(o for o in ops if o["line"] == 9600))))
            test("主卫门包络", arc.bounds == (9650, 3250, 10400, 4000))
            for nm, dist in [("盆", 350), ("淋", 50)]:
                item = next(
                    box(*r[1:]) for r in f["items"] if r[0] == nm and r[1] > 9500
                )
                test("主卫门包络避" + nm, arc.envelope.distance(item) >= dist)
            test(
                "主卧柜深及东侧720",
                ["衣柜", 8050, 500, 8630, 3100] in f["items"]
                and not obs.intersection(box(8630, 1100, 9350, 3100)).area,
            )
        # Occupancy with leaves fully open
        from shapely.geometry import LineString

        leafs = [LineString([a[0], a[-1]]).buffer(12) for o in ops for a in arcs(o)]
        base_closed = obs.union(box(9500, 8440, 11800, 9800))
        obs = obs.union(unary_union(leafs))
        test(
            tag + "平台柱边净深1210",
            box(9500, 8440, 11800, 9650).intersection(cols).area == 0
            and world["midlanding"] == [200, 8440, 2500, 9800],
        )
        test(
            tag + "柱截面",
            all(u - x == v - y and u - x in [350, 400] for x, y, u, v in f["columns"]),
        )
        test(
            tag + "门洞家具",
            all(
                opening(o).intersection(unary_union(items)).area < 0.1
                for o in ops
                if o["kind"] != "window"
            ),
        )
        test(
            tag + "分区不重叠",
            all(
                Polygon(a["poly"]).intersection(Polygon(b["poly"])).area == 0
                for k, a in enumerate(f["rooms"])
                for b in f["rooms"][:k]
            ),
        )
        if i == 2:
            test(
                "柴堆双角",
                all(
                    box(*wt["柴堆"]).distance(box(*wt[m])) >= 700
                    for m in ("柴灶", "餐桌")
                ),
            )
            test(
                "西侧柴堆与北端无遮挡",
                wt["柴堆"] == [8100, 7050, 8450, 7650]
                and not box(2950, 8050, 3900, 9800).intersection(obs).area,
            )
            test(
                "西添东炒与双锅",
                world["site"]["fuel"] == "west"
                and world["site"]["cooking"] == "east"
                and world["kitchen"]["pots"] == [[9575, 8460], [9575, 9340]],
            )
            test(
                "操作区止于水槽",
                world["kitchen"]["aisle"] == [10100, 7800, 11200, 9200]
                and wt["水槽"][1] == 9200,
            )
            test(
                "四分带",
                [
                    wt["柴灶"][0] - 8100,
                    wt["柴灶"][2] - wt["柴灶"][0],
                    wt["燃气"][0] - wt["柴灶"][2],
                    11800 - wt["燃气"][0],
                ]
                == [950, 1050, 1100, 600],
            )
            test(
                "切配与储藏",
                wt["备菜"] == [11200, 8580, 11800, 9650]
                and wt["切配"] == [11200, 7100, 11800, 7800]
                and wt["高柜"] == [11050, 5350, 11650, 6250],
            )
            test(
                "水点与窗",
                any(
                    q["f"] == 2
                    and q["face"] == "N"
                    and (q["start"], q["end"], q["bottom"], q["top"])
                    == (10150, 11150, 3450, 4600)
                    for q in world["openings"]
                )
                and ["水", 10650, 9500] in world["floors"][1]["mep"],
            )
            test(
                "厨房实物",
                wt["冰箱"] == [11050, 6250, 11800, 7000]
                and wt["水槽"] == [10150, 9200, 11150, 9800],
            )
            test(
                "运柴直行净宽800",
                not box(3000, 8050, 3800, 9800).intersection(obs).area,
            )
            test(
                "运柴门800",
                any(
                    o["start"] == 3000
                    and o["end"] == 3800
                    and o["hinge"] == "start"
                    and o["side"] == 1
                    for o in ops
                ),
            )
        if i == 3:
            test(
                "实床侧净空",
                all(
                    obs.intersection(b).area == 0
                    for b in [
                        box(8700, 1100, 9350, 3100),
                        box(11150, 1100, 11800, 3100),
                        box(9350, 400, 11150, 1100),
                    ]
                ),
            )
            test(
                "主轴与床",
                [8000, -1000, 8000, 5150] in f["walls"]
                and world["bed"] == [850, 1100, 2650, 3100],
            )
        if i < 4:
            test(tag + "西井", world["floors"][j]["extra"] == [200, 4550, 500, 5050])
        if i == 5:
            test("北檐窗", all(o["top"] == 13400 for o in ops if o["face"] == "N"))
        domain = box(4000, 0 if i < 3 else -1000, 12000, 10000)
        if i <= 3:
            domain = domain.union(box(0, 0 if i == 1 else 5000, 4000, 10000))
        if i == 2:
            domain = domain.difference(box(4000, 0, 8000, 5000))
        if i == 2:
            domain = domain.union(unary_union([box(*b) for b in s["bridges"]]))
        obs = obs.union(box(9500, 8440, 11800, 9800))
        free = domain.difference(obs).buffer(-350, resolution=64)
        start = Point(10400, 5650)
        c = next(
            (g for g in getattr(free, "geoms", [free]) if g.covers(start)), Polygon()
        )
        # 独卫门开启和关闭均须保持阳台可达。
        if i == 3:
            closed = domain.difference(
                base_closed.union(
                    unary_union(
                        [
                            LineString([a[0], a[-1]]).buffer(12)
                            for o in ops
                            if o["line"] != 9600
                            for a in arcs(o)
                        ]
                        + [box(9550, 3250, 9650, 4000)]
                    )
                )
            ).buffer(-350, resolution=64)
            cc = (
                next((g for g in closed.geoms if g.covers(start)), Polygon())
                if hasattr(closed, "geoms")
                else closed
            )
            test(
                "独卫关门前后均可到达玄关",
                all(g.covers(Point(8980, 3650)) for g in (c, cc)),
            )
        for pt in f["targets"]:
            shut = i == 3 and pt[1] < 1100
            if shut:
                test("独卫开门至阳台" + str(pt), c.covers(Point(*pt)))
            test(
                tag
                + "通路"
                + str([12000 - pt[0], pt[1]])
                + (" 独卫关门" if shut else ""),
                (cc if shut else c).covers(Point(*pt)),
            )
    north = [o for o in O if o["face"] == "N"]

    def elev(o):
        return box(o["start"], o["bottom"], o["end"], o["top"])

    test(
        "北窗无重复",
        all(
            elev(o).intersection(elev(p)).area == 0
            for i, o in enumerate(north)
            for p in north[:i]
        ),
    )
    test("屋面", math.degrees(math.atan((s["roof"][1][1] - 14100) / 2500)) >= 20)
    test("烟囱设计标高", world["chimney"][2] == 15400)
    # ZJ 3.6 facade and east garden interface in world coordinates
    windows = sorted(
        (q for q in world["openings"] if q.get("frame")), key=lambda q: q["bottom"]
    )
    test(
        "上下框窗与实体间隔",
        [
            (q["f"], q["face"], q["line"], q["start"], q["end"], q["bottom"], q["top"])
            for q in windows
        ]
        == [(1, "S", 0, 4500, 7500, 450, 2400), (2, "S", 0, 4500, 7500, 2950, 4800)],
    )
    test("无整幕", all(q["type"] != "幕" for q in O))
    test("窗框", all(75 <= q["frame"] <= 80 and q["divisions"] == 3 for q in windows))
    test(
        "西夹层齐顶",
        any(
            q["f"] == 2 and q["face"] == "S" and q["end"] == 3400 and q["top"] == 4800
            for q in world["openings"]
        ),
    )
    side = [q for q in world["openings"] if q["type"] == "侧门"]
    test(
        "侧门",
        [
            [
                q[k]
                for k in (
                    "face",
                    "f",
                    "line",
                    "start",
                    "end",
                    "bottom",
                    "top",
                    "kind",
                    "leaves",
                    "side",
                )
            ]
            for q in side
        ]
        == [["E", 1, 12000, 1500, 2700, -150, 1950, "swing", 2, -1]],
    )
    for q in O:
        if q["type"] == "侧门":
            for arc in arcs(q):
                test(
                    "侧门避井及洗台",
                    Polygon([(12000 - x, y) for x, y in arc]).disjoint(
                        unary_union(
                            [box(*world["trap"]), box(10000, 4200, 12000, 4850)]
                        )
                    ),
                )
    g = world["landscape"]
    path = box(*g["path"])
    cross = box(*g["cross"])
    test(
        "通道",
        path.intersects(cross)
        and g["path"][0] == 12000
        and 1500 <= g["path"][1] < g["path"][3] <= 2700
        and g["path"][3] - g["path"][1] >= 1000,
    )
    beds = [box(*b) for b in g["beds"]]
    test(
        "菜畦净空",
        len(beds) == 6
        and all(
            box(13200, 600, 20500, 8200).covers(b)
            and b.disjoint(path.union(cross))
            and all(b.disjoint(r) for r in beds[:i])
            for i, b in enumerate(beds)
        ),
    )
    # drawings
    from scene import scene

    pages = [scene(j)[0] for j in range(10)]
    for j, pg in enumerate(pages):
        if j < 5:
            for no, q in enumerate(O):
                if q["f"] != j + 1:
                    continue
                l, r, axis, v = door(q)
                points = (
                    (12000 - axis, l, 12000 - axis, r)
                    if v
                    else (12000 - l, axis, 12000 - r, axis)
                )
                test(
                    "平面图洞口定位" + str(no + 1),
                    sum(
                        e[:2] == ("OPEN", "L") and e[2:6] == points and e[6] == 202
                        for e in pg
                    )
                    == 1,
                )
                if q["face"] == "E":
                    test(
                        "西窗墙体扣洞" + str(no + 1),
                        all(
                            not box(*e[2:6]).intersection(box(0, l, 200, r)).area
                            for e in pg
                            if e[:2] == ("WALL", "R") and e[6] == "#193347"
                        ),
                    )
        texts = [e[4] for e in pg if e[1] == "T"]
        test(
            "旧版文案" + str(j + 1),
            not any(
                bad in t
                for t in texts
                for bad in ["3.2版", "3.3版", "左侧副楼", "西南次卧", "西副楼"]
            ),
        )
        test(
            "图签" + str(j + 1),
            any(version + "   /" in a for a in texts)
            and "东副楼  ·  主方案" in texts
            and not any("03.2" in a or "03.3" in a for a in texts),
        )
        if j in (2, 3):
            test("卧室方位" + str(j), orient("西南次卧") in texts)
        if j == 3:
            test("副楼方位", orient("左侧副楼上方不建房") in texts)
        if j == 1:
            test("操作方位", "西添柴" in texts and "东炒菜" in texts)
            test(
                "排风实际位置",
                any(e[1] == "T" and e[4] == "风 Φ150" and e[2] == 12900 for e in pg),
            )
    route = world["smoke"]["route"]
    r = world["smoke"]["diameter"] / 2
    test(
        "烟道全径与路线",
        r == 125
        and route
        == [
            [9175, 9800, 4840],
            [9175, 10125, 4840],
            [7875, 10125, 5050],
            [7875, 10125, 15400],
        ]
        and world["chimney"] == route[-1],
    )
    test(
        "烟道与露台",
        route[1][1] - r >= 10000
        and route[0][2] + r <= 5150
        and all(b[2] >= a[2] for a, b in zip(route, route[1:])),
    )
    test(
        "无首层烟道",
        min(p[2] for p in route) - r >= 2650
        and not any(m[0] == "烟" for m in F[0]["mep"]),
    )
    test(
        "桥上保守净空",
        min(p[2] for p in route) - r - world["road"]
        >= world["smoke"]["required_headroom"]
        == 2200,
    )
    test("墙箍", world["smoke"]["brackets"] == list(range(5400, 14100, 1500)))
    test(
        "桥间与敞沟",
        world["bridges"][1][0] - world["bridges"][0][2] == 900
        and 12000 - sum(b[2] - b[0] for b in world["bridges"]) == 8600,
    )
    test(
        "农库窗避桥",
        all(b[2] <= 9400 for b in world["bridges"])
        and any(
            o["face"] == "N" and o["f"] == 1 and (o["start"], o["end"]) == (9400, 11150)
            for o in world["openings"]
        ),
    )
    from shapely.geometry import LineString

    tube = LineString([(x, z) for x, y, z in route]).buffer(r)
    for k, q in enumerate(world["openings"]):
        if q["face"] == "N":
            test("烟路避北洞" + str(k), tube.disjoint(elev(q)))
    test(
        "北窗净距",
        min(
            world["flue_box"][0] - q["end"]
            for q in world["openings"]
            if q["face"] == "N" and q["f"] >= 3
        )
        == 1070,
    )
    test(
        "东窗绕角",
        min(
            10000 - q["end"]
            for q in world["openings"]
            if q["face"] == "E" and q["f"] >= 3
        )
        == 820,
    )
    test(
        "四组梯窗",
        [(o["bottom"], o["top"]) for o in north if o.get("stair")]
        == [(2225, 3575), (4925, 6275), (7800, 9150), (10800, 12150)],
    )
    test(
        "东北烟道",
        world["flue_box"] == [7750, 10000, 8000, 10250]
        and world["chimney"][:2] == [7875, 10125],
    )
    test("屋脊", 15050 <= s["roof"][1][1] <= 15100)
    test(
        "烟囱与卧室窗",
        s["chimney"][2]
        - max(
            o["top"]
            for o in O
            if o["f"] == 4 and o["kind"] == "window" and o.get("bedroom")
        )
        >= 850,
    )
    write_openings(out / "openings.csv", world["openings"])
    (out / "openings.json").write_bytes(
        json.dumps(
            world["openings"], ensure_ascii=False, separators=(",", ":")
        ).encode()
    )
    with open(out / "areas.csv", "w", encoding="utf-8-sig", newline="") as fp:
        csv.writer(fp).writerows([["楼层", "分区", "控制㎡", "扣墙柱井㎡"]] + rows)
    (out / "report.json").write_text(
        json.dumps(
            dict(
                version=version,
                annex_side=world["annex_side"],
                status="REVIEW" if errors else "PASS",
                passed=ok,
                failed=errors,
                stairs=details,
                stair_window_clearance=s["stair_window_clearance"],
                pending="平台梁底、排水接驳待专项核实",
            ),
            ensure_ascii=False,
            indent=1,
        )
    )
    print(len(ok), "passed,", len(errors), "failed")
    return errors


if __name__ == "__main__":
    sys.exit(bool(verify()))
