"""Project entry point. Keep legacy generator paths inside an isolated workspace."""

import argparse, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
V = "ZJ_3.7"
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
                or p.name.startswith("ZJ_")
                or "output" in p.parts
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["verify", "build", "check", "baseline"])
    action = parser.parse_args().action
    if not __debug__ or os.getenv("PYTHONOPTIMIZE"):
        parser.error("Enable assertions before running")
    stage()
    py = sys.executable
    run(py, "src/verify_plan.py")
    run(py, "src/regression.py")
    run("node", "--check", "render3d/web_viewer/build_scene.js")
    run(py, "render3d/audit.py")
    if action == "baseline":
        lines = (REFERENCE / "SHA256SUMS").read_text().splitlines()
        for line in lines:
            digest, name = line.split("  ", 1)
            if sha(REFERENCE / name) != digest:
                raise ValueError(name)
        assert (REFERENCE / "drawings/openings.json").read_bytes() == (
            WORK / V / "openings.json"
        ).read_bytes()
        assert json.loads((REFERENCE / "render3d/geometry_check.json").read_text())[
            "spec_sha256"
        ] == sha(ROOT / "spec.json")
        run(py, "../photo/verify.py", PHOTO_AUDIT=str(REFERENCE / "photo/audit.json"))
        print(len(lines), "archived files verified")
    if action in ("build", "check"):
        run(py, "src/generate_blueprints.py")
        run(py, "src/detail.py")
        run(py, "render3d/pack.py", "--viewer-only")
    if action == "check":
        run(py, "src/check.py")
        run(py, "render3d/test_offline.py")
    print(action, "OK", WORK)


if __name__ == "__main__":
    main()
