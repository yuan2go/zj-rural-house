from verify_plan import *
from playwright.sync_api import sync_playwright
from PIL import Image
import pymupdf as fitz

if verify():
    raise SystemExit(1)
with sync_playwright() as pw:
    b = pw.chromium.launch(
        executable_path=__import__("os").environ.get("CHROME"), args=["--no-sandbox"]
    )
    for d in [out]:
        path = d if d != root else root / "output"
        doc = fitz.open(path / (version + ".pdf"))
        assert len(doc) == 10
        for page in doc:
            glyphs = [glyph for span in page.get_texttrace() for glyph in span["chars"]
                      if 0x4E00 <= glyph[0] <= 0x9FFF]
            assert glyphs and all(glyph[1] != 0 for glyph in glyphs), page.number
        pg = b.new_page(offline=True)
        pg.goto((d / (version + ".html")).as_uri())
        for k in range(10):
            pg.select_option("select", index=k)
            bad = pg.evaluate(
                """()=>{let a=[...document.querySelectorAll('text')],bad=[];a.forEach((t,i)=>{let x=t.getBBox();for(let r of a.slice(i+1)){let y=r.getBBox();if(Math.min(x.x+x.width,y.x+y.width)>Math.max(x.x,y.x)&&Math.min(x.y+x.height,y.y+y.height)>Math.max(x.y,y.y))bad.push([t.textContent,r.textContent])}});return bad}"""
            )
            print(k, bad)
            assert not bad
        pg.evaluate(
            """()=>{let s=document.querySelector('svg');for(let x of [0,4000]){let p=new DOMPoint(x,0).matrixTransform(s.getScreenCTM());s.onclick({clientX:p.x,clientY:p.y})}}"""
        )
        assert pg.locator("output").inner_text() == "4000.0 mm"
        for k, c in enumerate(["DIM", "MEP"]):
            pg.locator("input").nth(k).uncheck()
            assert not pg.locator("." + c).first.is_visible()
        for file in (path / "png").glob("*.png"):
            im = Image.open(file)
            assert abs(im.info["dpi"][0] - 300) < 0.1
            assert im.size == (4961, 3508)
            im.verify()
