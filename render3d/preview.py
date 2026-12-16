import functools, base64, threading, os, http.server, json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

os.chdir(Path(__file__).parent)
Path("web_viewer/snapshot.js").write_text(
    "window.snapshot=" + Path("../spec.json").read_text() + ";"
)
out = Path("output/preview")
out.mkdir(exist_ok=True, parents=True)
server = http.server.ThreadingHTTPServer(
    ("127.0.0.1", 0),
    functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=str(Path.cwd().parent)
    ),
)
threading.Thread(target=server.serve_forever, daemon=True).start()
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
    p = b.new_page(viewport={"width": 1024, "height": 660})
    p.on("pageerror", lambda e: print(e, flush=True))
    p.on("console", lambda e: print(e.text[:200], flush=True))
    p.goto(f"http://127.0.0.1:{server.server_port}/render3d/web_viewer/?capture")
    p.wait_for_function("window.ready===true", polling=250, timeout=150000)
    cams = p.evaluate("data.cameras")
    Path("cameras.json").write_text(json.dumps(cams, indent=1))
    for wire in [False, True]:
        for j, cam in enumerate(cams):
            url = p.evaluate(f"shot({j},{str(wire).lower()},2048)")
            (out / (cam[0] + ("_Wire" if wire else "_RGB") + ".png")).write_bytes(
                base64.b64decode(url.split(",")[1])
            )
            print(cam[0], wire, flush=True)
    for key in ["kitchen", "flue"]:
        p.evaluate("id=>document.getElementById(id).click()", key)
        url = p.evaluate("id=>shot(id,false,2048)", key)
        (out / (key + ".png")).write_bytes(base64.b64decode(url.split(",")[1]))
    p.evaluate("preset(0)")
    p.uncheck("#dorm")
    p.check("#section")
    p.evaluate("document.getElementById('sun').value=18;update()")
    assert p.evaluate(
        'plane.constant===-3.2 && !document.getElementById("dorm").checked'
    )
    p.goto(Path("web_viewer/index.html").resolve().as_uri())
    p.wait_for_function("window.ready===true", polling=250, timeout=150000)
    b.close()
server.shutdown()
