from pathlib import Path
import oidn, numpy as np
from PIL import Image

p = Path(__file__).resolve().parents[1] / "output/blender"
d = oidn.NewDevice()
oidn.CommitDevice(d)
for name in p.glob("*0001.png"):
    name.replace(name.with_name(name.name[:-8] + ".png"))
for name in sorted(p.glob("*_Color.png")) + sorted(p.glob("*_Clay.png")):
    dst = name.with_name(
        name.stem.replace("Color", "Beauty").replace("Clay", "White") + ".png"
    )
    if dst.exists() and dst.stat().st_mtime >= name.stat().st_mtime:
        continue
    a = np.asarray(Image.open(name).convert("RGB"), np.float32) / 255
    b = np.empty_like(a)
    h, w = a.shape[:2]
    f = oidn.NewFilter(d, "RT")
    for k, v in [("color", a), ("output", b)]:
        oidn.SetSharedFilterImage(f, k, v, oidn.FORMAT_FLOAT3, w, h)
    oidn.CommitFilter(f)
    oidn.ExecuteFilter(f)
    oidn.ReleaseFilter(f)
    assert np.isfinite(b).all() and b.std() > 0.01
    Image.fromarray((b * 255).clip(0, 255).astype("uint8")).save(dst)
    print(dst)
oidn.ReleaseDevice(d)
