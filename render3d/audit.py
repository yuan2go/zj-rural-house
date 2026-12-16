import subprocess, json, math, hashlib
from pathlib import Path
from PIL import Image, ImageStat

root = Path(__file__).resolve().parent


def read(n):
    return json.loads((root / n).read_text())


s = read("../spec.json")


def load(d):
    return json.loads(
        subprocess.check_output(
            ["node", root / "web_viewer/build_scene.js", root.parent / "spec.json", d]
        )
    )


x = load("true")
a = x["audit"]
o = s["openings"]


def write(name, data):
    (root / name).write_bytes(json.dumps(data, ensure_ascii=False, indent=2).encode("utf8"))


checks = {}


def test(key, b):
    checks[key] = bool(b)
    if not b:
        raise AssertionError(key)


test("两种屋顶共用同一建筑主体", a == load("false")["audit"])
test("所有洞口分别生成一次", sorted(a["openings"], key=str) == sorted(o, key=str))
test(
    "左主楼与东院三等宽",
    s["annex_side"] == "right"
    and s["axes"][0] == [0, 2550, 4000, 8000, 12000]
    and all(
        f["main"] == [0, 0 if i < 2 else -1000, 8000, 10000]
        for i, f in enumerate(s["floors"])
    ),
)
test(
    "五层与西窗",
    len(s["levels"]) == 5 and len(o) == 57 and sum(q["face"] == "W" for q in o) == 6,
)
test(
    "柱平面全数对应",
    [[p[0], p[1], p[3], p[4]] for p in a["columns"]]
    == [c for f in s["floors"] for c in f["columns"]],
)
cross = []
for q in o:
    v = q["face"] in ("V", "E", "W")
    for V, p, l, z, r, t, L, U in a["walls"]:
        if (
            v == V
            and p == q["line"]
            and min(r, q["end"]) > max(l, q["start"])
            and min(t, q["top"]) > max(z, q["bottom"])
        ):
            cross.append(q)
test("洞口剔除墙体", not cross)
for i in [3, 4]:
    w, d = sorted(
        [p for p in o if p["f"] == i and p["face"] == "S"], key=lambda p: p["line"]
    )
    test(
        str(i) + "F 共面及顶对齐",
        w["line"] == s["floors"][i - 1]["rails"][0][1] == -1000
        and w["top"] == d["top"] == s["levels"][i - 1] + 2700
        and w["end"] - w["start"] == 3000
        and d["end"] - d["start"] == 2800,
    )
test("上部东侧无额外建筑层", all(b[3] <= 8000 or b[5] <= 5350 for b in a["slabs"]))
test(
    "餐厨平窗",
    any(
        q["f"] == 2 and q["line"] == 5000 and (q["start"], q["end"]) == (9000, 11000)
        for q in o
    ),
)
test("烟囱", s["chimney"] == [7875, 10125, 15400])
test(
    "双桥与沟底",
    a["bridges"] == [[4800, 10000, 7200, 11500], [8100, 10000, 9100, 11500]]
    and s["ditch"] == [-350, -170],
)
test(
    "楼梯平台与梯窗",
    len(a["stairs"]) == 4
    and [q["bottom"] for q in o if q.get("stair")]
    == [s["levels"][j] + q[4] * q[5] + 900 for j, q in enumerate(a["stairs"])],
)
test(
    "梯窗无穿板",
    not any(
        t > q["bottom"]
        and z < q["top"]
        and y < 10000
        and v > 9800
        and u > q["start"]
        and x0 < q["end"]
        for q in o
        if q.get("stair")
        for x0, y, z, u, v, t in a["slabs"]
    ),
)
test("屋脊与檐", s["roof"] == [[5000, 14100], [7500, 15100], [10000, 14100]])
test(
    "几何数据均为有限值",
    all(math.isfinite(k) for b in x["meshes"].values() for v in b["v"] for k in v),
)
mesh = x["meshes"]


def verts(key):
    return mesh[key]["v"]


test("工程版本", bool(s["version"]) and root.parent.name == s["version"])
test(
    "西侧无邻宅及盖板",
    not any("neighbor" in k for k in mesh) and [-9000, 0, -148] in verts("site.grass"),
)
test(
    "院门双扇实际开启",
    all([11200, y, -130] in verts("floor0.metal") for y in (1500, 2658)),
)
test("侧门瓦帽", all([11755, y, 1950] in verts("floor0.tile") for y in (0, 5000)))
test(
    "菜畦土层",
    len(verts("garden.soil")) == 48
    and all(
        [l + 70, b + 70, 42] in verts("garden.soil")
        for l, b, r, t in s["landscape"]["beds"]
    ),
)
test(
    "窗台及窗间实墙连续",
    [
        w[3:6]
        for w in a["walls"]
        if w[:3] == [False, 0, 4500] and w[4] == 7500 and w[3] < 4800
    ]
    == [[0, 7500, 450], [2400, 7500, 2650], [2650, 7500, 2950]],
)
for i, (lo, hi) in enumerate([(450, 2400), (2950, 4800)]):
    test(
        str(i + 1) + "F 框窗玻璃",
        all(
            [u, 91, z] in verts(f"floor{i}.glass")
            for u in (4500, 7500)
            for z in (lo, hi)
        ),
    )
    test(
        str(i + 1) + "F 外框分格",
        all(
            [u, 54, z] in verts(f"floor{i}.metal")
            for u, z in [
                (4500, lo + 78),
                (5470, lo),
                (6470, lo),
                (7500, hi - 78),
                (4500, hi - 457),
            ]
        ),
    )
test("木线", all([u, -92, 2415] in verts("floor0.wood") for u in [4000, 8000]))
test(
    "老虎窗及开关",
    all([u, 5165, 14100] in verts("roof.wood") for u in (5100, 6900))
    and "roof.glass" not in load("false")["meshes"],
)
for i, q in enumerate(o):
    test("洞口%02d" % (i + 1), a["openings"].count(q) == 1)
    if q["face"] == "W":
        k = "floor" + str(q["f"] - 1) + (".frost" if q["frosted"] else ".glass")
        test(
            "西窗玻璃" + str(i),
            all(
                [91, y, z] in verts(k)
                for y in (q["start"], q["end"])
                for z in (q["bottom"], q["top"])
            ),
        )
test("主卫门内开", [1600, 3250, 5400] in verts("floor2.wood"))
test("书架新位置", [200, 2550, 8400] in verts("interior.cedar"))
test(
    "门厅左右包石",
    all([v, 0, 0] in verts("floor0.rock") for v in [0, 1000, 3000, 4000])
    and [4000, 0, 0] in verts("floor0.wall"),
)
test("居中雨棚", all([530, -1000, h] in verts("trim.wood") for h in (2395, 2555)))
test("西立面机位", len(x["cameras"]) == 7 and x["cameras"][6][1][0] < 0)
off = json.loads(
    subprocess.check_output(
        [
            "node",
            root / "web_viewer/build_scene.js",
            root.parent / "spec.json",
            "true",
            "false",
        ]
    )
)
test(
    "临时菜园开关",
    any(k.startswith("garden") for k in mesh)
    and off["meshes"] == {k: v for k, v in mesh.items() if not k.startswith("garden")}
    and off["audit"] == a,
)
stairs = [q for q in o if q.get("stair")]
test("北梯窗4组", len(stairs) == 4)
for j, q in enumerate(stairs):
    test(
        "梯窗实模" + str(j + 1),
        q["line"] == 10000
        and q["face"] == "N"
        and q["end"] - q["start"] == 1600
        and q["top"] - q["bottom"] == 1350
        and all(
            [u, 9891, z] in verts(f"floor{j}.glass")
            for u in (550, 2150)
            for z in (q["bottom"], q["top"])
        ),
    )
    test(
        "平台板避窗" + str(j + 1),
        all(
            not (z < q["top"] and z + s["slab"] > q["bottom"])
            for z in [
                s["levels"][i] + v[4] * v[5] - s["slab"]
                for i, v in enumerate(a["stairs"])
            ]
        ),
    )
test(
    "实模烟道",
    a["smoke"] == s["smoke"]
    and math.isclose(min(v[2] for v in verts("flue.steel")), 4715)
    and max(v[2] for v in verts("flue.steel")) == 15400,
)
test("双锅朝向", a["stove"] == dict(fuelX=9050, cookX=10100, pots=s["kitchen"]["pots"]))
test("取消副楼东角立管", all(v[0] < 9400 for v in verts("flue.steel")))
test("刚性支架", len(verts("flue.metal")) == 6 * (8 + 64))
test(
    "57洞口逐字节",
    json.dumps(a["openings"], ensure_ascii=False, separators=(",", ":")).encode()
    == (root.parent / s["version"] / "openings.json").read_bytes(),
)
prompts = {}
for (n, eye, target, lens), lock in zip(
    x["cameras"],
    [
        "保留西侧草地和东院门、三层腰线，西阳台东卧室。",
        "三等宽开间，主楼在左，阳台外缘与卧室共面，窗门齐顶。",
        "保留两座桥、靠山沟、四组错层梯窗和主楼东北角北墙烟囱，背面观看东西反向。",
        "院侧双开门通菜园，保留三轮车及清洗台。",
        "保留两层副楼、主楼五层南露台与双坡顶、东侧晒台及院落，不增建屋顶小屋。",
        "保持挑空双层框窗和夹层玻璃栏板以及沙发、暖木家具原位。",
        "西墙六窗，独卫磨砂，顶部高窗对屋脊。",
    ],
):
    prompts[n] = dict(
        eye_mm=eye,
        target_mm=target,
        lens_mm=lens,
        positive=f"{s['version']} 东副楼。保持输入相机、裁切、遮挡、轮廓及所有窗框位置。"
        + lock
        + "仅润色毛竹、石材纹理、暖米白真石漆、原木与清晨光影；如提供 refs/style_ref.jpg，仅作材质色彩参考。",
        negative="加层，移窗，扭曲透视，镜像，机房，多余阁楼，新增坡顶，人物文字，移位，改变尺度",
        control={
            "lineart": 1.1,
            "depth": 0.85,
            "denoise": 0.18,
            "resize": "no crop 2048x1536",
            "mask": "只开放植被和材质内部，保护结构边缘，最终叠图检查；权重不能保证零漂移",
        },
    )
write("ai_refinement_prompts.json", prompts)
write(
    "geometry_check.json",
    dict(
        spec_sha256=hashlib.sha256(
            (root.parent / "spec.json").read_bytes()
        ).hexdigest(),
        checks=checks,
        cutouts=len(o),
        audit=a,
    ),
)
print(len(checks), len(o))
