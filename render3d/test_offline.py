from pathlib import Path
import os, json
from playwright.sync_api import sync_playwright

os.chdir(Path(__file__).parent)
version = json.loads(Path("../spec.json").read_bytes())["version"]
with sync_playwright() as pw:
    b = pw.chromium.launch(
        executable_path=os.getenv("CHROME") or None,
        args=[
            "--no-sandbox",
            "--use-gl=angle",
            "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader",
            "--disable-dev-shm-usage",
        ],
    )
    p = b.new_page(viewport={"width": 800, "height": 570}, offline=True)
    p.on("pageerror", lambda e: print(e))
    p.goto(Path(f"{version}_3D.html").resolve().as_uri())
    p.wait_for_function("window.ready===true", timeout=120000, polling=500)
    assert p.evaluate("window.snapshot") == json.load(open("../spec.json"))
    assert p.locator("nav button").count() == 7
    p.locator("nav button").last.click()
    assert p.evaluate("index===6")
    for enabled in (False, True):
        p.locator("#garden").set_checked(enabled, timeout=90000)
        assert (
            p.evaluate("Object.keys(data.meshes).some(k=>k.startsWith('garden'))")
            == enabled
        )
        assert p.evaluate(
            "data.audit.openings.length===57 && !!data.meshes['site.grass']"
        )
    for key in ["kitchen", "flue"]:
        p.locator("#" + key).click(timeout=90000)
        assert p.evaluate("index") == key
    print("Offline spec, garden toggle, 57 openings and 7 cameras OK")
    b.close()
