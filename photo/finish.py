from pathlib import Path
import subprocess
import oidn, numpy as np, json, time, sys
from PIL import Image

root = Path(__file__).resolve().parent
d = oidn.NewDevice()
oidn.CommitDevice(d)
out = root / "images"
out.mkdir(exist_ok=True)
stats = {}
for name in sorted((root / "raw").glob("*.png")):
    dst = out / (name.stem + ".jpg")
    if name.stem.startswith("06") and (root / "loft" / name.name).exists():
        name = root / "loft" / name.name
    if name.stem.startswith("07") and (root / "west").exists():
        name = root / "west" / name.name
    layer = root / "hillside" / name.name.replace("_NoGarden", "")
    patch = root / "ceiling" / name.name
    if dst.exists() and dst.stat().st_mtime > max(
        name.stat().st_mtime,
        layer.stat().st_mtime if layer.exists() else 0,
        patch.stat().st_mtime if patch.exists() else 0,
    ):
        continue
    if patch.exists():
        assert Image.open(patch).size[0] == 2560
        tmp = root / "merge.png"
        subprocess.run(
            [
                "convert",
                str(name),
                str(patch),
                "-gravity",
                "North",
                "-compose",
                "Over",
                "-composite",
                str(tmp),
            ],
            check=True,
        )
        name = tmp
    if layer.exists():
        tmp = root / "join.png"
        subprocess.run(
            [
                "convert",
                str(name),
                str(layer),
                "-compose",
                "Over",
                "-composite",
                str(tmp),
            ],
            check=True,
        )
        name = tmp
    a = np.asarray(Image.open(name).convert("RGB"), np.float32) / 255
    b = np.empty_like(a)
    h, w = a.shape[:2]
    assert (w, h) == (2560, 1440)
    f = oidn.NewFilter(d, "RT")
    for k, v in [("color", a), ("output", b)]:
        oidn.SetSharedFilterImage(f, k, v, oidn.FORMAT_FLOAT3, w, h)
    oidn.CommitFilter(f)
    oidn.ExecuteFilter(f)
    oidn.ReleaseFilter(f)
    assert np.isfinite(b).all() and b.std() > 0.01
    stats[name.name] = np.percentile(b, [0.1, 50, 99.9]).tolist()
    Image.fromarray((b * 255).clip(0, 255).astype("uint8")).save(
        dst, quality=97, subsampling=0
    )
    print(dst, stats[name.name], flush=True)
oidn.ReleaseDevice(d)
