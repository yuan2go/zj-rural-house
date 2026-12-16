import json, os, subprocess, sys, time, zipfile, hashlib, shutil
from pathlib import Path
from project_paths import version
from PIL import Image

os.chdir(Path(__file__).resolve().parent)


def execute(name):
    subprocess.run([sys.executable, name + ".py"], check=True)


r = Path("raw")
W = Path("west")
a = json.loads((r / "audit.json").read_text())
times = {
    k: (t, dt)
    for k, t, dt in map(json.loads, (r / "time.jsonl").read_text().splitlines())
}
for W in [Path("west"), Path("loft")]:
    if not W.exists():
        continue
    b = json.loads((W / "audit.json").read_text())
    assert b["groups"] == a["groups"] and b["sha256"] == a["sha256"]
    if W.name == "west":
        a["shots"][6] = b["shots"][6]
    k, t, dt = json.loads((W / "time.jsonl").read_text().splitlines()[-1])
    times[k] = t, dt
    shutil.copyfile(W / (k + ".png"), r / (k + ".png"))
    (r / "audit.json").write_text(json.dumps(a, indent=1))
execute("verify")
execute("finish")
execute("contact")
files = []
for n, *_ in a["shots"]:
    p = Path("images") / (n + ".jpg")
    files.append(p)
    with Image.open(p) as im:
        assert im.size == (2560, 1440)
        im.verify()
assert len(files) == 10 and len(times) == 10
a["seconds"] = {k: round(v[1], 2) for k, v in times.items()}
a["elapsed_seconds"] = round(
    max(t + d for t, d in times.values()) - min(t for t, d in times.values()), 1
)
a["hashes"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
a["landscape_seconds"] = {
    k: round(d, 2)
    for k, t, d in map(json.loads, Path("hillside/times").read_text().splitlines())
}
if Path("ceiling/time.jsonl").exists():
    a["kitchen_ceiling_seconds"] = json.loads(
        Path("ceiling/time.jsonl").read_text().splitlines()[-1]
    )[2]
Path("audit.json").write_text(json.dumps(a, indent=1))
Path("timings.csv").write_text(
    "name,seconds,width,height,max_samples,adaptive_threshold\n"
    + "".join(f"{p.name},{times[p.stem][1]:.2f},2560,1440,192,0.015\n" for p in files)
)
with zipfile.ZipFile(f"{version}_Photo.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in files + list(
        map(
            Path,
            [
                f"{version}_Photo_Views.jpg",
                "audit.json",
                "timings.csv",
                "photo.py",
                "finish.py",
                "hillside.py",
                "verify.py",
                "project_paths.py",
                "contact.py",
                "package.py",
                "README.md",
            ],
        )
    ):
        z.write(p, f"{version}_Photo/" + str(p))
with zipfile.ZipFile(f"{version}_Photo.zip") as z:
    assert not z.testzip()
print(a["seconds"], a["elapsed_seconds"])
