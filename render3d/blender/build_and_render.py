import bpy, sys, math, json, subprocess, argparse
from mathutils import Vector
from pathlib import Path

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
for k, v in [("width", 2048), ("samples", 5), ("start", 1), ("end", 7)]:
    parser.add_argument("--" + k, type=int, default=v)
parser.add_argument("--dormer", default="true", choices=["true", "false"])
parser.add_argument("--pass-type", default="both", choices=["both", "color", "aux"])
parser.add_argument("--garden", default="true", choices=["true", "false"])
opt = parser.parse_args(
    sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
)
spec = root.parent / "spec.json"
s = json.loads(spec.read_text())
scene = json.loads(
    subprocess.check_output(
        ["node", root / "web_viewer/build_scene.js", spec, opt.dormer, opt.garden]
    )
)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = "CYCLES"
S.cycles.use_denoising = False
S.cycles.max_bounces = 5
S.cycles.transparent_max_bounces = 8
S.render.resolution_x = opt.width
S.render.resolution_y = opt.width * 3 // 4
S.render.resolution_percentage = 100
S.render.image_settings.file_format = "PNG"
S.render.use_persistent_data = True
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
out = root / "output/blender"
out.mkdir(exist_ok=True, parents=True)


def linear(h):
    return [
        ((int(h[i : i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4)
    ] + [1]


def material(m, h):
    mat = bpy.data.materials.new(m)
    mat.use_nodes = True
    t = mat.node_tree
    p = t.nodes.get("Principled BSDF")
    i = p.inputs
    i["Base Color"].default_value = linear(h)
    i["Roughness"].default_value = {
        "metal": 0.35,
        "steel": 0.27,
        "wood": 0.55,
        "glass": 0.08,
    }.get(m, 0.8)
    i["Metallic"].default_value = {"metal": 0.55, "steel": 0.84, "iron": 0.36}.get(m, 0)
    if m == "frost":
        i["Transmission Weight"].default_value = 0.48
        i["Roughness"].default_value = 0.67
    if m == "glass":
        i["Transmission Weight"].default_value = 1
        i["IOR"].default_value = 1.52
        tr = t.nodes.new("ShaderNodeBsdfTransparent")
        mix = t.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = 0.65
        t.links.new(p.outputs[0], mix.inputs[1])
        t.links.new(tr.outputs[0], mix.inputs[2])
        t.links.new(mix.outputs[0], t.nodes.get("Material Output").inputs[0])
    if m == "light":
        i["Emission Color"].default_value = linear(h)
        i["Emission Strength"].default_value = 10
    if m in (
        "wood",
        "cedar",
        "wall",
        "rock",
        "stone",
        "sand",
        "road",
        "floor",
        "tile",
        "linen",
    ):
        n = t.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 135 if m == "wall" else 14
        tc = t.nodes.new("ShaderNodeTexCoord")
        vec = t.nodes.new("ShaderNodeVectorMath")
        vec.operation = "MULTIPLY"
        vec.inputs[1].default_value = (
            (0.25, 3, 6) if m in ("wood", "cedar") else (1, 1, 1)
        )
        t.links.new(tc.outputs["Object"], vec.inputs[0])
        t.links.new(vec.outputs[0], n.inputs[0])
        bump = t.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.33
        bump.inputs["Distance"].default_value = 0.002 if m == "wall" else 0.013
        t.links.new(n.outputs[0], bump.inputs["Height"])
        t.links.new(bump.outputs[0], i["Normal"])
        if m in ("rock", "sand", "stone", "wood", "cedar", "road"):
            t.links.new(n.outputs[0], i["Roughness"])
            r = t.nodes.new("ShaderNodeValToRGB")
            for a, k in zip(r.color_ramp.elements, (0.42, 1.48)):
                a.color = [v * k for v in linear(h)[:3]] + [1]
            t.links.new(n.outputs[0], r.inputs[0])
            t.links.new(r.outputs[0], i["Base Color"])
    return mat


mats = {m: material(m, h) for m, h in scene["palette"].items()}


def add(n, data):
    obj = bpy.data.objects.new(n, data)
    S.collection.objects.link(obj)
    return obj


def pos(p):
    return Vector(p) * 0.001


geo = []
for name, b in scene["meshes"].items():
    me = bpy.data.meshes.new(name)
    me.from_pydata([pos(v) for v in b["v"]], [], b["f"])
    me.update()
    m = name.split(".")[1]
    me.materials.append(mats[m])
    ob = add(name, me)
    geo.append(ob)
    if m == "glass":
        ob.visible_shadow = False
    if name.split(".")[0] not in ("detail", "greenery", "site"):
        for e in me.edges:
            e.use_freestyle_mark = True


def lamp(n, kind, xyz, power):
    data = bpy.data.lights.new(n, kind)
    data.energy = power if kind == "SUN" else power * 0.4
    data.color = (1, 0.72, 0.47)
    o = add(n, data)
    o.visible_glossy = False
    o.visible_transmission = False
    o.location = pos(xyz)
    return o


sun = lamp("Morning", "SUN", [0, 0, 0], 3.2)
sun.rotation_euler = Vector((-0.78, 0.68, -0.85)).to_track_quat("-Z", "Y").to_euler()
sun.data.angle = 0.062
for j, z in enumerate(s["levels"]):
    for x, y in [(2000, 2500), (6000, 2500), (6000, 7800)]:
        if (
            j == 1
            and x == 6000
            and y == 2500
            or j == 4
            and y < 5000
            or not j
            and x == 6000
            and y == 2500
        ):
            continue
        a = lamp("Warm", "POINT", [x, y, z + 2060], 105)
        a.data.shadow_soft_size = 0.65
for x, y, z in [(5940, 3430, 3950), (9830, 7170, 4350), (9970, 3780, 1970)]:
    a = lamp("Glow", "POINT", [x, y, z], 230)
    a.data.shadow_soft_size = 0.7
S.world = bpy.data.worlds.new("Nishita")
S.world.use_nodes = True
t = S.world.node_tree
sky = t.nodes.new("ShaderNodeTexSky")
sky.sky_type = "NISHITA"
sky.sun_elevation = 0.6
sky.sun_rotation = 2.3
sky.sun_disc = False
bg = t.nodes.get("Background")
bg.inputs[1].default_value = 0.21
t.links.new(sky.outputs[0], bg.inputs[0])
cam = add("Camera", bpy.data.cameras.new("Lens"))
S.camera = cam
cam.data.sensor_width = 36
cam.data.clip_start = 0.025
cam.data.clip_end = 240
layer = S.view_layers[0]
layer.use_pass_z = True
S.use_nodes = True
t = S.node_tree
t.nodes.clear()
rl = t.nodes.new("CompositorNodeRLayers")
comp = t.nodes.new("CompositorNodeComposite")
t.links.new(rl.outputs["Image"], comp.inputs[0])


def file(sock):
    o = t.nodes.new("CompositorNodeOutputFile")
    o.base_path = str(out)
    o.format.file_format = "PNG"
    o.format.color_depth = "16"
    o.format.color_mode = "BW"
    t.links.new(sock, o.inputs[0])
    return o


mp = t.nodes.new("CompositorNodeMapRange")
mp.inputs[1].default_value = 0
mp.inputs[2].default_value = 60
mp.inputs[3].default_value = 1
mp.inputs[4].default_value = 0
mp.use_clamp = True
t.links.new(rl.outputs["Depth"], mp.inputs[0])
depth = file(mp.outputs[0])
clay = material("Clay", "dfddd6")


def render(k, aux):
    name, p, target, f = scene["cameras"][k]
    print("Rendering", name, aux, flush=True)
    cam.location = pos(p)
    cam.rotation_euler = (
        (pos(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    cam.data.lens = f
    S.view_settings.exposure = 0 if k < 3 or k == 4 else 0.6
    S.cycles.samples = 2 if aux else opt.samples
    S.render.filepath = str(out / (name + ("_Clay" if aux else "_Color") + ".png"))
    depth.mute = not aux
    depth.file_slots[0].path = name + "_Depth"
    layer.material_override = clay if aux else None
    bpy.ops.render.render(write_still=True)


# BEGIN_RENDER
for aux in [False, True]:
    if opt.pass_type != ("aux" if aux else "color") and opt.pass_type != "both":
        continue
    if aux:
        for ob in geo:
            if ob.name.split(".")[0] in ("greenery", "detail"):
                ob.hide_render = True
        S.render.use_freestyle = True
        fs = layer.freestyle_settings
        fs.as_render_pass = True
        fs.linesets[0].show_render = False
        ls = fs.linesets.new("Architecture")
        ls.select_silhouette = False
        ls.select_border = False
        ls.select_crease = False
        ls.select_edge_mark = True
        ls.linestyle.thickness = 1.25
        over = t.nodes.new("CompositorNodeAlphaOver")
        over.inputs[1].default_value = (1, 1, 1, 1)
        t.links.new(rl.outputs["Freestyle"], over.inputs[2])
        line = file(over.outputs[0])
    for k in range(opt.start - 1, opt.end):
        if aux:
            line.file_slots[0].path = scene["cameras"][k][0] + "_Lineart"
        render(k, aux)
