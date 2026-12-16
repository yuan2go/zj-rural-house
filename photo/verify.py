"""Compare imported source with untouched geometry and the prior signed-off manifest."""

import hashlib, json, subprocess, os
from pathlib import Path

P = Path(__file__).resolve().parent
from project_paths import root
s = json.loads((root / "spec.json").read_text())
a = json.loads(Path(os.getenv("PHOTO_AUDIT", P / "raw/audit.json")).read_text())
old = json.loads((root / "render3d/geometry_check.json").read_text())
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert h(root / "spec.json") == a["sha256"] == old["spec_sha256"]


def load(g):
    return json.loads(
        subprocess.check_output(
            [
                "node",
                root / "render3d/web_viewer/build_scene.js",
                root / "spec.json",
                "true",
                g,
            ]
        )
    )


sc = load("true")
off = load("false")
assert sc["audit"] == off["audit"] == old["audit"]
assert all(sc["meshes"][k] == v for k, v in off["meshes"].items())
assert all(k.startswith("garden") for k in sc["meshes"].keys() - off["meshes"].keys())
for n, b in sc["meshes"].items():
    if n not in a["groups"]:
        assert n.startswith(("gardenPlants.", "greenery."))
    else:
        assert (
            hashlib.sha256(json.dumps(b, separators=(",", ":")).encode()).hexdigest()
            == a["groups"][n]
        )
assert a["samples"] == 192 and abs(a["threshold"] - 0.015) < 1e-8
assert a["shots"][0][1:] == a["shots"][-1][1:]
for n in [0, 1, 3, 6]:
    _, p, t, *_ = a["shots"][n]
    assert p[2] == t[2]
assert s["annex_side"] == "right" and a["shots"][0][1][1] < 0
assert (
    len(s["openings"]) == 57
    and len([o for o in s["openings"] if o["face"] == "W"]) == 6
)
assert [
    (o["start"], o["end"], o["bottom"], o["top"])
    for o in s["openings"]
    if o.get("stair")
] == [(550, 2150, b, b + 1350) for b in [2225, 4925, 7800, 10800]]
assert s["smoke"]["route"] == [
    [9175, 9800, 4840],
    [9175, 10125, 4840],
    [7875, 10125, 5050],
    [7875, 10125, 15400],
]
assert ["柴堆", 8100, 7050, 8450, 7650] in s["floors"][1]["items"]
assert min(v[2] for v in sc["meshes"]["flue.steel"]["v"]) == 4715
print("OK", len(a["groups"]), "source mesh groups", len(s["openings"]), "openings")
