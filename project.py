"""Project entry point. Keep legacy generator paths inside an isolated workspace."""

import argparse, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
V = json.loads((ROOT / "spec.json").read_bytes())["version"]
if not V or not V[0].isalnum() or any(c not in "._-" and not c.isalnum() for c in V):
    raise ValueError("Invalid version")
REFERENCE = ROOT / "releases" / V
WORK = ROOT / "build" / V


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stage():
    WORK.mkdir(parents=True, exist_ok=True)
    for folder, target in [
        ("src", WORK / "src"),
        ("render3d", WORK / "render3d"),
        ("photo", WORK.parent / "photo"),
    ]:
        source = ROOT / folder
        for p in source.rglob("*"):
            if (
                not p.is_file()
                or p.suffix not in {".py", ".sh", ".js", ".html", ".md"}
                and p.name != "LICENSE"
            ):
                continue
            if (
                p.name == "snapshot.js"
                or p.name.endswith("_3D.html")
                or "output" in p.parts
                or "private" in p.parts
            ):
                continue
            dest = target / p.relative_to(source)
            dest.parent.mkdir(exist_ok=True, parents=True)
            shutil.copy2(p, dest)
    shutil.copyfile(ROOT / "spec.json", WORK / "spec.json")


def run(*args, **env):
    print(">", *args, flush=True)
    subprocess.run(
        args, cwd=WORK, check=True, env={**os.environ, "PYTHONUTF8": "1", **env}
    )


def verify():
    stage()
    run(sys.executable, "src/verify_plan.py")
    run(sys.executable, "src/regression.py")
    run("node", "--check", "render3d/web_viewer/build_scene.js")
    run(sys.executable, "render3d/audit.py")


def manifest(name):
    rows = {}
    for line in (REFERENCE / name).read_text(encoding="utf8").splitlines():
        digest, path = line.split("  ", 1)
        path = path.removeprefix("./")
        if path in rows or not (REFERENCE / path).resolve().is_relative_to(REFERENCE):
            raise ValueError(path)
        rows[path] = digest
    return rows


def core():
    files = manifest("SHA256SUMS")
    actual = {p.relative_to(REFERENCE).as_posix() for p in REFERENCE.rglob("*")
              if p.is_file()} - {"SHA256SUMS", "SHA256SUMS.full"}
    if actual != files.keys():
        raise ValueError(actual ^ files.keys())
    for name, digest in files.items():
        if sha(REFERENCE / name) != digest:
            raise ValueError(name)
    audit = REFERENCE / "render3d/geometry_check.json"
    assert json.loads(audit.read_bytes())["spec_sha256"] == sha(ROOT / "spec.json")
    if (REFERENCE / "SHA256SUMS.full").exists():
        full = manifest("SHA256SUMS.full")
        assert files == {k: v for k, v in full.items() if not k.startswith("render3d/output/")}
        frames = json.loads((REFERENCE / "render3d/image_check.json").read_bytes())
        assert full.keys() - files.keys() == {"render3d/" + k for k in frames}
    return files


def baseline():
    files = core()
    for name in ("openings.json", "openings.csv"):
        assert (REFERENCE / "drawings" / name).read_bytes() == (WORK / V / name).read_bytes(), name
    audit = "render3d/geometry_check.json"
    assert json.loads((REFERENCE / audit).read_bytes()) == json.loads((WORK / audit).read_bytes())
    run(sys.executable, "../photo/verify.py", PHOTO_AUDIT=str(REFERENCE / "photo/audit.json"))
    print(len(files), "archived files verified")


def release_pack():
    from zipfile import ZipFile, ZIP_DEFLATED
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    files = core()
    full = manifest("SHA256SUMS.full") if (REFERENCE / "SHA256SUMS.full").exists() else files
    target = dist / f"{V}-complete.zip"
    archive = dist / f"{V}-render3d-frames.zip"
    if full != files and not archive.is_file():
        raise FileNotFoundError(f"Download the original Release frames to {archive}")
    tmp = target.with_suffix(".tmp")
    with ZipFile(tmp, "w", ZIP_DEFLATED) as z:
        for key in files:
            z.write(REFERENCE / key, key)
        if full != files:
            # Read only the listed frames. Never include unreviewed render directories.
            with ZipFile(archive) as frames:
                for key in sorted(full.keys() - files.keys()):
                    data = frames.read(key)
                    if hashlib.sha256(data).hexdigest() != full[key]:
                        raise ValueError(key)
                    z.writestr(key, data)
        z.write(REFERENCE / ("SHA256SUMS.full" if full != files else "SHA256SUMS"), "SHA256SUMS")
    with ZipFile(tmp) as z:
        assert z.testzip() is None and set(z.namelist()) == full.keys() | {"SHA256SUMS"}
    tmp.replace(target)
    print(target, sha(target))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["verify", "boq", "build", "check", "baseline", "pages", "release-pack"])
    action = parser.parse_args().action
    if not __debug__ or os.getenv("PYTHONOPTIMIZE"):
        parser.error("Enable assertions before running")
    py = sys.executable
    if action == "pages":
        from src.pages import publish
        publish(ROOT, V, REFERENCE, core())
    elif action == "release-pack":
        release_pack()
    elif action != "boq":
        verify()
        if action == "baseline":
            baseline()
        if action in ("build", "check"):
            run(py, "src/generate_blueprints.py")
            run(py, "src/detail.py")
            run(py, "render3d/pack.py", "--viewer-only")
    if action in ("boq", "build", "check"):
        subprocess.run([py, "-X", "utf8", "src/boq.py"], cwd=ROOT, check=True)
    if action == "check":
        run(py, "src/check.py")
        run(py, "render3d/test_offline.py")
    print(action, "OK")


if __name__ == "__main__":
    main()
