from pathlib import Path
import zipfile, json, re, os
from PIL import Image

os.chdir(Path(__file__).parent)
w = Path("web_viewer")
version = json.loads(Path("../spec.json").read_bytes())["version"]
(w / "snapshot.js").write_text(
    "window.snapshot=" + Path("../spec.json").read_text() + ";"
)
src = (w / "index.html").read_text().replace("BUILD_ID", version)
for f in ["three.min.js", "snapshot.js", "build_scene.js", "app.js"]:
    src = src.replace(
        '<script src="' + f + '"></script>',
        "<script>"
        + (w / f).read_text().replace("</script>", r"<\/script>")
        + "</script>",
    )
Path(f"{version}_3D.html").write_text(src)
if "--viewer-only" in __import__("sys").argv:
    raise SystemExit(0)
cams = json.load(open("cameras.json"))
stats = {}
for cam in cams:
    for mode, folder in [
        ("RGB", "preview"),
        ("Wire", "preview"),
        ("Beauty", "blender"),
    ]:
        p = Path("output") / folder / (cam[0] + "_" + mode + ".png")
        with Image.open(p) as im:
            assert im.size == (2048, 1536)
            im.load()
            a, b = im.convert("L").getextrema()
            assert b - a > 10, (p, a, b)
            stats[str(p)] = [im.size, im.mode]
for name in ["kitchen", "flue"]:
    p = Path("output/preview") / (name + ".png")
    with Image.open(p) as im:
        assert im.size == (2048, 1536)
        im.load()
        stats[str(p)] = [im.size, im.mode]
Path("image_check.json").write_text(json.dumps(stats, indent=1))
print(len(stats), "passes")
