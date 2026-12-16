import bpy, sys, math, random, json, subprocess, hashlib, time, os
from pathlib import Path
from mathutils import Vector as V
from math import sin, cos, pi, radians
from random import uniform as u, choice as pick

random.seed(370)
P = Path(__file__).resolve().parent
sys.path.insert(0, str(P))
from project_paths import root
spec = root / "spec.json"
s = json.loads(spec.read_text())
scene = json.loads(
    subprocess.check_output(
        ["node", root / "render3d/web_viewer/build_scene.js", spec, "true", "true"]
    )
)
assert (
    scene["audit"]["openings"] == s["openings"]
    and len(s["openings"]) == 57
    and s["annex_side"] == "right"
)
assert scene["audit"]["smoke"] == s["smoke"] and s["chimney"] == [7875, 10125, 15400]
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = "CYCLES"
C = S.cycles
C.max_bounces = 10
C.diffuse_bounces = 4
C.glossy_bounces = 4
C.transmission_bounces = 8
C.transparent_max_bounces = 12
C.use_denoising = False
C.use_adaptive_sampling = True
C.adaptive_threshold = 0.015
C.adaptive_min_samples = 4
C.sample_clamp_indirect = 4
C.device = "CPU"
pref = bpy.context.preferences.addons["cycles"].preferences
for backend in ("OPTIX", "CUDA", "HIP", "METAL"):
    try:
        dev = pref.get_devices_for_type(backend)
        if any(d.type == backend for d in dev):
            pref.compute_device_type = backend
            for d in dev:
                d.use = d.type == backend
            C.device = "GPU"
            break
    except:
        pass
quick = os.getenv("DRAFT")
out = P / ("proof" if quick else os.getenv("OUT", "raw"))
out.mkdir(exist_ok=True)
S.render.resolution_x = 576 if quick else 2560
S.render.resolution_y = 324 if quick else 1440
C.samples = 3 if quick else 192
S.render.resolution_percentage = 100
S.render.image_settings.file_format = "PNG"
S.render.image_settings.color_depth = "16"
S.render.use_persistent_data = True
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
garden = bpy.data.collections.new("Temporary garden")
S.collection.children.link(garden)


def add(n, data, g=False):
    obj = bpy.data.objects.new(n, data)
    (garden if g else S.collection).objects.link(obj)
    return obj


def col(h, f=1):
    return [
        ((int(h[i : i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 * f for i in (0, 2, 4)
    ] + [1]


def material(m, h):
    mat = bpy.data.materials.new(m)
    mat.use_nodes = True
    t = mat.node_tree
    p = t.nodes.get("Principled BSDF")
    i = p.inputs

    def N(k):
        return t.nodes.new("ShaderNode" + k)

    def L(a, b):
        t.links.new(a, b)

    def ramp(val, a, b, lo=0.19, hi=0.82):
        r = N("ValToRGB")
        L(val, r.inputs[0])
        for e, c, k in zip(r.color_ramp.elements, [a, b], [lo, hi]):
            e.color = c if type(c) == list else [c] * 3 + [1]
            e.position = k
        return r.outputs[0]

    def mul(a, b, f=1):
        r = N("MixRGB")
        r.blend_type = "MULTIPLY"
        r.inputs[0].default_value = f
        L(a, r.inputs[1])
        L(b, r.inputs[2])
        return r.outputs[0]

    def scale(v, a):
        n = N("VectorMath")
        n.operation = "MULTIPLY"
        L(v, n.inputs[0])
        n.inputs[1].default_value = a
        return n.outputs[0]

    v = N("TexCoord").outputs["Object"]

    def noise(d, w=v):
        n = N("TexNoise")
        L(w, n.inputs[0])
        n.inputs["Scale"].default_value = d
        n.inputs["Detail"].default_value = 3
        return n.outputs[0]

    rough = (0.52, 0.84)
    grain = noise(55)
    base = noise(1.25)
    amp = 0.002
    lo = 0.61
    hi = 1.2
    if m == "wall":
        rough = (0.72, 0.85)
        grain = noise(350)
        amp = 0.00045
        lo = 0.84
        hi = 1.04
    if m in ("metal", "iron", "steel"):
        i["Metallic"].default_value = 0.95 if m == "steel" else 0.8
        rough = (0.22, 0.32) if m == "steel" else (0.28, 0.42)
        grain = noise(750, scale(v, (0.04, 0.04, 1)) if m == "steel" else v)
        amp = 0.0001
    if m in ("wood", "cedar", "bamboo"):
        grain = noise(9, scale(v, (0.45, 6, 11)))
        base = noise(4, scale(v, (0.4, 2, 6)))
        rough = (0.35, 0.48)
        amp = 0.001
        lo = 0.35
        i["Coat Weight"].default_value = 0.1
    if m in ("tile", "seam"):
        rough = (0.45, 0.65)
        grain = noise(95)
    if m in ("soil", "grass", "hill"):
        amp = 0.03
        lo = 0.24
        hi = 1.25
        grain = noise(60)
    if m == "light":
        i["Emission Color"].default_value = col(h)
        i["Emission Strength"].default_value = 5
    color = mul(ramp(base, col(h, lo), col(h, hi)), ramp(grain, 0.6, 1.15), 0.38)
    if m in ("rock", "stone", "sand", "road", "path", "floor", "soil"):
        vo = N("TexVoronoi")
        vo.feature = "DISTANCE_TO_EDGE"
        vo.inputs["Scale"].default_value = 3.3 if m != "soil" else 34
        L(v, vo.inputs[0])
        edge = ramp(vo.outputs[0], 0.09, 1, 0.001, 0.023)
        if m == "rock":
            sep = N("SeparateXYZ")
            L(v, sep.inputs[0])
            xyz = N("CombineXYZ")
            for j, k in enumerate([0, 2, 1]):
                L(sep.outputs[k], xyz.inputs[j])
            b = N("TexBrick")
            L(xyz.outputs[0], b.inputs[0])
            b.inputs["Scale"].default_value = 1.12
            b.inputs["Mortar Size"].default_value = 0.008
            b.inputs["Mortar Smooth"].default_value = 0.7
            b.inputs["Brick Width"].default_value = 0.46
            b.inputs["Row Height"].default_value = 0.18
            for j, k in enumerate(["a59b89", "d9c8b0", "524e44"]):
                b.inputs[j + 1].default_value = col(k)
            color = mul(b.outputs[0], ramp(grain, 0.42, 1.23))
            grain = mul(b.outputs[0], grain)
            amp = 0.023
            rough = (0.55, 0.9)
        else:
            color = mul(color, edge, 0.34)
            grain = mul(grain, edge, 0.68)
            amp = 0.012 if m != "soil" else 0.035
    if m in ("wall", "rock", "stone"):
        ao = N("AmbientOcclusion")
        ao.samples = 1
        ao.inputs["Distance"].default_value = 0.34
        color = mul(color, ao.outputs[0], 0.16)
    L(color, i["Base Color"])
    L(ramp(grain, *rough), i["Roughness"])
    bump = N("Bump")
    bump.inputs["Distance"].default_value = amp
    bump.inputs["Strength"].default_value = 0.45
    L(grain, bump.inputs["Height"])
    if m in ("metal", "rock", "wood", "cedar", "wall", "iron", "linen", "tan", "steel"):
        b = N("Bevel")
        b.samples = 2
        b.inputs["Radius"].default_value = 0.004
        L(b.outputs[0], bump.inputs["Normal"])
    L(bump.outputs[0], i["Normal"])
    if m in ("glass", "frost"):
        i["IOR"].default_value = 1.52
        i["Transmission Weight"].default_value = 1
        L(
            ramp(base, 0.24, 0.26) if m == "frost" else ramp(base, 0.013, 0.04),
            i["Roughness"],
        )
        bump.inputs["Distance"].default_value = 0.000015
        if m == "glass":
            fr = N("Fresnel")
            fr.inputs[0].default_value = 1.52
            mix = N("MixShader")
            tr = N("BsdfTransparent")
            tr.inputs[0].default_value = (0.89, 0.95, 0.94, 1)
            L(ramp(fr.outputs[0], 0.24, 1, 0, 0.8), mix.inputs[0])
            L(tr.outputs[0], mix.inputs[1])
            L(p.outputs[0], mix.inputs[2])
            L(mix.outputs[0], t.nodes["Material Output"].inputs[0])
    if m == "veil":
        i["Transmission Weight"].default_value = 0.23
        i["Sheen Weight"].default_value = 0.4
    return mat


pal = scene["palette"]
pal.update(
    veil="eee6d7",
    grass="667046",
    green="3a542c",
    sage="243f26",
    lime="92a94f",
    leaf="62803b",
    olive="53612c",
    hill="395541",
    haze="79918b",
    distant="a0b1b1",
    stone="a4a39c",
    wood="966339",
    road="8d8c83",
    steel="c5c6c5",
    tan="996846",
    cedar="a97a52",
    rock="b2a48d",
    tile="34383a",
)
mats = {m: material(m, h) for m, h in pal.items()}


def mesh(n, m, v, f, g=False):
    me = bpy.data.meshes.new(n)
    me.from_pydata(v, [], f)
    me.update()
    me.materials.append(mats[m])
    ob = add(n, me, g)
    if m in ("glass", "veil"):
        ob.visible_shadow = False
    return ob


locked = {}
for name, b in scene["meshes"].items():
    group, m = name.split(".")
    if (
        group == "greenery"
        and m != "pot"
        or group == "gardenPlants"
        and m not in ("fruit", "bamboo")
    ):
        continue
    ob = mesh(
        name, m, [V(v) * 0.001 for v in b["v"]], b["f"], group.startswith("garden")
    )
    if m == "floor" and group.startswith("floor") and os.getenv("LOFT") == "1":
        ob.data.materials.append(mats["wall"])
        for face in ob.data.polygons:
            if face.normal.z < -0.95:
                face.material_index = 1
    locked[name] = hashlib.sha256(
        json.dumps(b, separators=(",", ":")).encode()
    ).hexdigest()
    assert len(ob.data.vertices) == len(b["v"]) and all(
        max(abs(z * 1000 - o) for z, o in zip(q.co, xyz)) < 0.02
        for q, xyz in zip(ob.data.vertices, b["v"])
    )
from collections import defaultdict

buf = defaultdict(lambda: ([], []))
G = False


def poly(m, vs, fs=None):
    v, f = buf[G, m]
    k = len(v)
    v.extend(vs)
    f.extend(tuple(k + i for i in face) for face in (fs or [range(len(vs))]))


def stick(m, a, b, r, r2=None, n=6):
    a = V(a)
    b = V(b)
    d = (b - a).normalized()
    x = d.orthogonal().normalized()
    y = d.cross(x)
    poly(
        m,
        [
            pt + rad * (x * cos(t * 2 * pi / n) + y * sin(t * 2 * pi / n))
            for pt, rad in [(a, r), (b, r if r2 == None else r2)]
            for t in range(n)
        ],
        [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]
        + [tuple(reversed(range(n))), tuple(range(n, 2 * n))],
    )


def radial(a, d, z=0):
    return V((d * cos(a), d * sin(a), z))


def leaf(p, a, l, w, h, m, fold=0.12):
    p = V(p)
    q = p + radial(a, l, h)
    c = p.lerp(q, 0.55) + V((0, 0, fold * l))
    b = radial(a + pi / 2, w)
    poly(
        m,
        [p, c - b, c + V((0, 0, -w * 0.29)), c + b, q],
        [(0, 1, 2), (2, 3, 0), (1, 4, 2), (2, 4, 3)],
    )


def spray(pt, l, n=17, colors=["green", "olive", "leaf"]):
    for j in range(n):
        a = u(0, 6.28)
        leaf(
            pt,
            a,
            l * u(0.22, 1),
            l * u(0.08, 0.18),
            l * u(-0.25, 1),
            pick(colors),
            0.32,
        )


def tree(x, y, z, h):
    p = V((x, y, z))
    stick("wood", p, p + V((0.04, 0, h * 0.74)), h * 0.032, h * 0.009)
    for j in range(20):
        a = j * 2.4
        b = p + radial(a, 0, h * u(0.28, 0.61))
        c = p + radial(a, h * u(0.14, 0.38), h * u(0.56, 1))
        stick("wood", b, c, h * 0.014, 0.008)
        for k in range(11):
            e = c + radial(k * 2.4, h * u(0.02, 0.185), h * u(-0.09, 0.13))
            stick("wood", c, e, 0.009, 0.002, 4)
            for t in range(24):
                ang = u(0, 6.3)
                leaf(
                    e + radial(ang, h * u(0, 0.055), h * u(-0.057, 0.05)),
                    ang,
                    h * 0.065,
                    h * 0.02,
                    h * u(-0.06, 0.04),
                    pick(["sage", "green", "olive", "leaf"]),
                )


# lawn and distant mountains
for j, m in enumerate(["hill", "haze", "distant"]):
    r = [38, 61, 90][j]
    pts = []
    for k in range(481):
        a = k * pi / 240
        h = (
            0.115
            + 0.045 * sin(8 * a + j * 3)
            + 0.061 * sin(4 * a + j)
            + 0.08 * sin(a)
            + u(-0.006, 0.006)
            + 0.036 * j
        ) * r
        pts.extend([radial(a, r, -2), radial(a, r, h)])
    poly(m, pts, [(i, i + 1, i + 3, i + 2) for i in range(0, 960, 2)])
for j in range(500):
    x = u(-39, 42)
    y = u(17, 43)
    if -1 < x < 24 and y < 31:
        continue
    z = 2.35 + (y - 16.7) * 0.325
    h = u(6, 14)
    p = V((x, y, z))
    q = p + V((u(-1, 1), u(-0.6, 0.6), h))
    stick("sage", p, q, 0.061, 0.014)
    for k in range(1, 16):
        b = p.lerp(q, k / 16)
        stick("olive", b, b + V((0, 0, 0.026)), 0.069 - 0.003 * k)
    for k in range(13):
        a = k * 2.4 + j
        b = p.lerp(q, 0.42 + 0.044 * k)
        e = b + radial(a, u(0.75, 2.1) * (1 - k * 0.049), u(0.45, 1.6))
        stick("green", b, e, 0.018, 0.004, 3)
        for t in range(11):
            f = e + radial(a + t * 2.4, u(0.01, 0.56), u(-0.42, 0.42))
            leaf(
                f,
                a + u(-2, 2),
                u(0.24, 0.68),
                u(0.038, 0.1),
                u(-0.39, 0.18),
                pick(["green", "sage", "leaf", "olive"]),
                0.34,
            )
    if j % 35 == 0:
        for _, m in list(buf):
            vs, fs = buf[_, m]
            if len(vs) > 28000:
                mesh("Grove", m, vs, fs)
                del buf[_, m]
for j in range(28):
    x = u(-29, 30)
    y = pick([u(17.8, 19), u(23, 32)])
    if -1 < x < 24 and y < 31:
        continue
    tree(x, y, 2.3 + (y - 16.7) * 0.3, u(4, 9))
for j in range(58):
    a = j * 2.4
    d = u(39, 48)
    if sin(a) < 0.45:
        tree(d * cos(a) + 5, d * sin(a), -0.6, u(4, 10))
for j in range(2300):
    x = u(-8.9, -0.1)
    y = u(0.8, 10)
    spray((x, y, -0.15), u(0.045, 0.14), 6)
for j in range(370):
    x = u(-8.9, -3)
    y = u(1, 10)
    spray((x, y, -0.15), u(0.13, 0.65))
for j in range(260):
    x = u(-12, 25)
    y = u(-9, -6.6)
    spray((x, y, -0.15), u(0.36, 0.89))
for j in range(140):
    x = u(-5, 15)
    y = u(-6, 0)
    leaf((x, y, -0.146), j, 0.089, 0.024, 0.003, pick(["olive", "tan", "wood"]))
for z in [5.4, 8.4]:
    for x in [0.405, 3.58]:
        spray((x, -0.51, z + 0.265), 0.52, 40)
    for x in [1.91, 2.08]:
        stick("white", (x, -0.5, z + 0.51), (x, -0.5, z + 0.589), 0.035, 0.046, 18)
for x, y, z in [
    (0.45, -0.4, 11.35),
    (0.31, 3.45, 11.35),
    (7.53, -0.44, 11.35),
    (11.46, 5.6, 5.35),
    (8.39, 5.6, 5.35),
    (8.35, 0.58, -0.15),
    (11.4, 0.98, -0.15),
    (7.56, 0.67, 0),
    (0.46, -0.565, 0),
    (3.54, -0.54, 0),
]:
    for k in range(5):
        spray((x, y, z + 0.315 + k * 0.09), 0.46 - k * 0.034, 16)
G = True
for x, y, h in s["landscape"]["trees"]:
    tree(x / 1000, y / 1000, -0.15, h / 1000)
for x, y, X, Y in s["landscape"]["beds"]:
    for a in range(x + 265, X - 160, 412):
        for b in range(y + 235, Y - 135, 405):
            p = V((a / 1000, b / 1000, 0.043))
            for j in range(22):
                l = 0.211 - j * 0.007
                leaf(
                    p,
                    2.4 * j + u(-0.18, 0.18),
                    l,
                    l * 0.43 + 0.02,
                    0.06 + j * 0.009,
                    pick(["olive", "leaf", "green"] if j < 13 else ["lime", "sprout"]),
                    0.35,
                )
            if y > 5400 and b < y + 760:
                for j in range(10):
                    spray(p + radial(j * 2.4, 0.055, 0.22 + 0.128 * j), 0.186, 8)
for j in range(235):
    spray((u(12.28, 21.9), u(-0.93, -0.2), -0.15), u(0.24, 0.66))
G = False
for x in [0.82, 3.18]:
    stick("iron", (x, -0.09, 1.44), (x, -0.09, 1.84), 0.068)
    stick("light", (x, -0.09, 1.48), (x, -0.09, 1.79), 0.07)
for o in s["openings"]:
    if o["face"] != "S" or o["kind"] != "window" or o["line"] == 5000:
        continue
    for end, d in [("start", 1), ("end", -1)]:
        pp = []
        for k in range(55):
            x = o[end] * 0.001 + d * (k * 0.007 - 0.09)
            y = o["line"] * 0.001 + 0.32 + 0.027 * sin(k * 0.69)
            pp.extend([(x, y, o["bottom"] * 0.001 + 0.035), (x, y, o["top"] * 0.001)])
        poly("veil", pp, [(j, j + 1, j + 3, j + 2) for j in range(0, 108, 2)])
# second tree line, beyond forecourt
for j in range(38):
    a = j * 2.4
    x, y = (
        (u(-17, 24), u(26, 32))
        if j < 17
        else (pick([-1, 1]) * u(19, 24) + 5, u(-3, 11))
    )
    if x > 20 and y < 10:
        continue
    tree(x, y, 2.1 + (y - 16.7) * 0.3 if y > 20 else -0.2, u(3.4, 6.2))
for j in range(1100):
    x = u(-23, 31)
    y = u(17.1, 18.9)
    spray((x, y, 2.5 + (y - 16.7) * 0.30), u(0.45, 1.42), 10)
# roof-edge finish, above solid walls only
for y, h in s["roof"][::2]:
    if y == 5000:
        stick(
            "metal",
            (0.04, y * 0.001 - 0.028, h * 0.001 - 0.074),
            (7.96, y * 0.001 - 0.028, h * 0.001 - 0.074),
            0.058,
            None,
            16,
        )
# joinery and everyday small objects
for label, x, y, xx, yy in s["floors"][1]["items"]:
    if label not in ("燃气", "高柜", "冰箱", "备菜", "切配", "柴灶"):
        continue
    x, y, xx, yy = [v * 0.001 for v in (x, y, xx, yy)]
    top = 4.45 if label in ("高柜", "冰箱") else 3.36
    if label == "柴灶":
        stick("iron", (x, y - 0.005, top - 0.041), (xx, y - 0.005, top - 0.041), 0.014)
        for a in (8.46, 9.34):
            for j in [-1, 1]:
                stick(
                    "iron",
                    (9.575 + j * 0.28, a - 0.09, 3.416),
                    (9.575 + j * 0.28, a + 0.09, 3.416),
                    0.022,
                )
        continue
    for z in [2.57, top - 0.035, top - 0.27 if top < 4 else 3.21]:
        stick("iron", (x - 0.002, y, z), (x - 0.002, yy, z), 0.003)
    stick(
        "metal",
        (x - 0.016, y + 0.05, top - 0.14),
        (x - 0.016, y + 0.29, top - 0.14),
        0.011,
    )
    if label == "冰箱":
        stick("metal", (x - 0.023, y + 0.04, 3.35), (x - 0.023, y + 0.04, 4.21), 0.019)
for x, y, z in [(9.94, 6.31, 3.25), (9.75, 6.32, 3.25), (5.69, 2.68, 0.38)]:
    stick("white", (x, y, z), (x, y, z + 0.074), 0.041, 0.081, 28)
    stick("tan", (x, y, z + 0.074), (x, y, z + 0.076), 0.067, None, 28)
for a in range(7):
    b = 2 * pi * a / 7
    stick(
        "wood",
        (11.49, 8.98, 3.36),
        (11.49 + cos(b) * 0.073, 8.98 + sin(b) * 0.06, 3.7 + u(0, 0.09)),
        0.012,
    )
stick("white", (11.49, 8.98, 3.36), (11.49, 8.98, 3.563), 0.077, None, 24)
for (g, m), (vs, fs) in buf.items():
    mesh("Leafwork." + m, m, vs, fs, g)
buf.clear()


def light(name, kind, pt, energy, color):
    l = bpy.data.lights.new(name, kind)
    l.energy = energy
    l.color = color
    o = add(name, l)
    o.location = pt
    o.visible_glossy = False
    o.visible_transmission = False
    return o


sun = light("09:30", "SUN", (0, 0, 0), 3.65, (1, 0.88, 0.72))
sun.rotation_euler = (
    V((-0.66, 0.75, -math.tan(radians(34)))).to_track_quat("-Z", "Y").to_euler()
)
sun.data.angle = 0.028
for j, z in enumerate(s["levels"]):
    for x, y in [(2, 2.6), (6, 2.9), (6, 7.7)]:
        if j == 1 and x == 6 and y < 5 or j == 4 and y < 5:
            continue
        a = light(
            "3000K",
            "AREA",
            (x, y, z * 0.001 + (4.8 if not j and x == 6 and y < 5 else 2.21)),
            24,
            (1, 0.441, 0.157),
        )
        a.data.size = 2.3
light("Kitchen", "AREA", (9.88, 6.77, 4.92), 35, (1, 0.441, 0.157)).data.size = 1.9
for pt in [(9.7, 6.12, 4.91), (6, 1.8, 4.86)]:
    light("Soft bounce", "AREA", pt, 115, (1, 0.9, 0.78)).data.size = 2.4
S.world = bpy.data.worlds.new("Nishita")
S.world.use_nodes = True
t = S.world.node_tree
sky = t.nodes.new("ShaderNodeTexSky")
sky.sky_type = "NISHITA"
sky.sun_elevation = radians(34)
sky.sun_rotation = 2.4
sky.sun_disc = False
sky.air_density = 1.2
sky.dust_density = 1.4
bg = t.nodes.get("Background")
bg.inputs[1].default_value = 0.43
t.links.new(sky.outputs[0], bg.inputs[0])
cam = add("Camera", bpy.data.cameras.new("Lens"))
S.camera = cam
cam.data.sensor_width = 36
cam.data.clip_start = 0.014
cam.data.clip_end = 240
shots = [
    ("01_Hero_SSE", (18.7, -25.9, 5.1), (7.6, 3.4, 5.1), 32, 0.065, -0.48),
    ("02_Front_South", (6, -28, 6.5), (6, 0, 6.5), 31, 0.033, -0.48),
    ("03_Rear_NE_Bridge", (13, 23, 15.4), (6.2, 9.5, 8.0), 16, 0, 0.05),
    ("04_Courtyard_Garden", (10.35, 2.06, 1.24), (15, 2.16, 1.24), 18, -0.046, 0),
    ("05_Aerial_SE", (26, -17, 25.6), (9, 4.5, 6.9), 24, 0, -0.45),
    ("06_Interior_Loft", (7.49, 4.56, 1.43), (5.0, 1.37, 2.45), 12, 0, 0.55),
    ("07_West_Facade", (-12.4, 4.5, 6.7), (0, 4.5, 6.7), 14, 0.039, -0.32),
    ("08_Kitchen_Interior", (9.61, 5.27, 4.06), (9.86, 8.91, 3.45), 13, 0, 0.65),
    ("09_North_Flue_Detail", (9.86, 14.5, 4.68), (8.28, 10, 4.54), 24, 0, 0.42),
]
shots.append(("01_Hero_SSE_NoGarden", *shots[0][1:]))
# BEGIN_RENDER
data = dict(
    sha256=hashlib.sha256(spec.read_bytes()).hexdigest(),
    groups=locked,
    openings=len(s["openings"]),
    device=C.device,
    shots=shots,
    samples=C.samples,
    threshold=C.adaptive_threshold,
)
(out / "audit.json").write_text(json.dumps(data, indent=1))
for k in map(int, os.getenv("SHOTS", "1 2 3 4 5 6 7 8 9 10").split()):
    name, p, target, f, shift, ex = shots[k - 1]
    garden.hide_render = k == 10
    cam.location = p
    cam.rotation_euler = (V(target) - V(p)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = f
    cam.data.shift_y = shift
    S.view_settings.exposure = ex
    if os.getenv("PATCH"):
        S.render.use_border = True
        S.render.use_crop_to_border = True
        S.render.border_min_y = 0.72
    S.render.filepath = str(out / (name + ".png"))
    start = time.time()
    print("SHOT", name, flush=True)
    bpy.ops.render.render(write_still=True)
    with (out / "time.jsonl").open("a") as fp:
        fp.write(json.dumps([name, start, time.time() - start]) + "\n")
