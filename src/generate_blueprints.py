from drawing_fonts import cairo_input
from generate_dxf import *
import cairosvg, io
import pymupdf as fitz
from PIL import Image
from html import escape

if verify():
    raise SystemExit(1)
doc = fitz.open()
views = []
for j, n in enumerate(names):
    data, Y = scene(j)
    cad(data, n)
    v = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-5250 {-Y - 22275} 31500 22275" style="background:white;font-family:Noto Sans CJK SC,sans-serif"><rect x="-5250" y="{-Y - 22275}" width="31500" height="22275" fill="white"/>'
    for l, k, *p in data:
        if k == "T":
            x, y, t, h, c = p
            e = f'<text x="{x}" y="{-y + h * 0.35}" font-size="{h}" fill="{c}" text-anchor="middle">{escape(t)}</text>'
        elif k == "L":
            x, y, u, b, w, c = p
            e = f'<line x1="{x}" y1="{-y}" x2="{u}" y2="{-b}" stroke="{c}" stroke-width="{w}"/>'
        elif k == "P":
            e = (
                '<polygon fill="'
                + p[1]
                + '" points="'
                + " ".join(f"{x},{-y}" for x, y in p[0])
                + '"/>'
            )
        else:
            x, y, u, b, c, d = p
            e = f'<rect x="{x}" y="{-b}" width="{u - x}" height="{b - y}" fill="{c}" stroke="{d}" stroke-width="22"/>'
        v += f'<g class="{l}">{e}</g>'
    v += "</svg>"
    views.append(v)
    for sub in ["svg", "png"]:
        (out / sub).mkdir(exist_ok=True)
    (out / "svg" / (n + ".svg")).write_text(
        v.replace("<svg ", '<svg width="420mm" height="297mm" ', 1)
    )
    pdf = cairosvg.svg2pdf(
        bytestring=cairo_input(v),
        output_width=420 * 96 / 25.4,
        output_height=297 * 96 / 25.4,
    )
    doc.insert_pdf(fitz.open(stream=pdf, filetype="pdf"))
    pix = doc[-1].get_pixmap(dpi=300)
    pix.save(str(out / "png" / (n + ".png")))
doc.save(out / (version + ".pdf"), garbage=4, deflate=True)
d = out
d.mkdir(exist_ok=True)
(d / (version + ".html")).write_text(
    (root / "src/template.html")
    .read_text()
    .replace("BUILD_ID", version)
    .replace("VIEWS", json.dumps(views, ensure_ascii=False))
    .replace("NAMES", json.dumps(titles, ensure_ascii=False))
)
