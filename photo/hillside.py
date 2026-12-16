from pathlib import Path

# Same calibrated camera and scene. Only new hillside/undergrowth visible, all existing geometry occludes it.
exec(
    compile(
        Path(__file__).with_name("photo.py").read_text().split("# BEGIN_RENDER")[0],
        __file__,
        "exec",
    )
)
hold = bpy.data.materials.new("Camera mask")
hold.use_nodes = True
tr = hold.node_tree
tr.links.new(
    tr.nodes.new("ShaderNodeHoldout").outputs[0], tr.nodes["Material Output"].inputs[0]
)
for obj in S.objects:
    if obj.type == "MESH":
        obj.data.materials[0] = hold
S.render.film_transparent = True
S.render.image_settings.color_mode = "RGBA"
random.seed(975)
for j in range(5):
    vs = []
    for k in range(141):
        x = -70 + k
        for l in [j, j + 1]:
            y = 16.7 + 6 * l
            z = 2.49 + (y - 16.7) * 0.345 + 0.1 * sin(0.3 * x) * min(l, 1)
            vs.append((x, y, z))
    poly("hill", vs, [(i, i + 2, i + 3, i + 1) for i in range(0, 280, 2)])
for j in range(2600):
    x = u(-41, 42)
    y = u(17, 44)
    z = 2.42 + (y - 16.7) * 0.345
    h = u(0.3, 1.3) + 0.4 * cos(0.9 * x) + 0.32 * sin(2 * x + y * 0.13)
    for k in range(3):
        spray(
            (x, y, z + h * k * 0.35),
            u(0.45, 1.18),
            10,
            pick([["green", "sage", "olive"], ["green", "olive", "leaf"]]),
        )
for j in range(53):
    x = u(-32, 34)
    y = u(18, 30)
    tree(x, y, 2.15 + (y - 16.7) * 0.345, u(1.7, 4.6))
for (g, m), (vs, fs) in buf.items():
    mesh("Hillside." + m, m, vs, fs, g)
out = P / ("backproof" if quick else "hillside")
out.mkdir(exist_ok=True)
for k in [1, 2, 4, 5, 7]:
    name, p, target, f, shift, ex = shots[k - 1]
    cam.location = p
    cam.rotation_euler = (V(target) - V(p)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = f
    cam.data.shift_y = shift
    S.view_settings.exposure = ex
    S.render.filepath = str(out / (name + ".png"))
    start = time.time()
    bpy.ops.render.render(write_still=True)
    with (out / "times").open("a") as fp:
        fp.write(json.dumps([name, start, time.time() - start]) + "\n")
