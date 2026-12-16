"""Build a reproducible public subset of the verified release, never a directory mirror."""
import shutil
from html.parser import HTMLParser
from pathlib import Path


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("src", "href"):
                self.links.add(value)
            if key == "id":
                self.ids.add(value)


def publish(root, version, reference, manifest):
    out = root / "build/pages"
    out.mkdir(parents=True, exist_ok=True)
    photos = [
        ("01_Hero_SSE", "南偏东 · 入口与小院"),
        ("02_Front_South", "正南 · 三开间"),
        ("03_Rear_NE_Bridge", "北侧 · 双桥"),
        ("04_Courtyard_Garden", "东院 · 借地菜园"),
        ("05_Aerial_SE", "东南 · 退台与屋顶"),
        ("06_Interior_Loft", "室内 · 挑空客厅"),
        ("07_West_Facade", "正西 · 六扇窗"),
        ("08_Kitchen_Interior", "餐厨 · 西添东炒"),
        ("09_North_Flue_Detail", "北墙 · 烟管转折"),
        ("01_Hero_SSE_NoGarden", "同机位 · 隐藏菜园"),
    ]
    gallery = [(f"photo/images/{key}.jpg", label) for key, label in photos]
    gallery += [("drawings/K2N_Detail.png", "餐厨及烟道详图"), (f"{version}_Views.jpg", "七机位总览")]
    release = [f"drawings/{version}.html", f"render3d/{version}_3D.html",
               f"drawings/{version}.pdf", "drawings/areas.csv", "drawings/openings.csv"]
    release.extend(path for path, _ in gallery)
    sources = {Path(key).name: reference / key for key in release if key in manifest}
    sources["structural-handoff.md"] = root / "engineering/structural-handoff.md"
    cards = "".join(
        f'<a href="{Path(path).name}"><img loading="lazy" alt="{label}" src="{Path(path).name}">'
        f'<span>{i:02}　{label}</span></a>' for i, (path, label) in enumerate(gallery, 1)
    )
    html = (root / "site/index.html").read_text(encoding="utf8")
    html = html.replace("BUILD_ID", version).replace("GALLERY_ITEMS", cards)
    parser = Links()
    parser.feed(html)
    assert all(v[1:] in parser.ids for v in parser.links if v.startswith("#"))
    assert {v for v in parser.links if not v.startswith("#")} == sources.keys()
    expected = set(sources) | {"index.html"}
    for file in out.iterdir():
        if file.name not in expected or file.is_symlink() or not file.is_file():
            raise ValueError(f"Unexpected Pages file, move it out before publishing: {file}")
    for name, source in sources.items():
        shutil.copyfile(source, out / name)
    (out / "index.html").write_bytes(html.encode())
    assert all((out / name).stat().st_size > 0 for name in expected)
    print(out, len(sources), "linked files verified")
