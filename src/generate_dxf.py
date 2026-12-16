from scene import *
import ezdxf
from ezdxf.enums import TextEntityAlignment


def cad(data, name):
    doc = ezdxf.new("R2010", units=4)
    m = doc.modelspace()
    doc.styles.new("CN", dxfattribs={"font": "simhei.ttf"})
    for l, k, *p in data:
        if l not in doc.layers:
            doc.layers.add(l, color={"DIM": 4, "MEP": 1, "OPEN": 3, "FIT": 8}.get(l, 7))
        a = {"layer": l}
        if k == "T":
            x, y, t, h, c = p
            m.add_text(t, height=h * 0.8, dxfattribs=dict(a, style="CN")).set_placement(
                (x, y), align=TextEntityAlignment.MIDDLE_CENTER
            )
        elif k == "L":
            if l == "MEP" and p[4] == world["smoke"]["diameter"] and p[:2] != p[2:4]:
                m.add_lwpolyline([p[:2], p[2:4]], dxfattribs=dict(a, const_width=p[4]))
            elif p[:2] != p[2:4]:
                m.add_line(p[:2], p[2:4], dxfattribs=a)
        elif k == "P":
            m.add_lwpolyline(p[0], close=True, dxfattribs=a)
        else:
            x, y, u, v = p[:4]
            m.add_lwpolyline([(x, y), (u, y), (u, v), (x, v)], close=True, dxfattribs=a)
    path = out / "dxf"
    path.mkdir(exist_ok=True, parents=True)
    file = path / (name + ".dxf")
    doc.saveas(file)
    assert not ezdxf.readfile(file).audit().errors


if __name__ == "__main__":
    verify()
    for j, n in enumerate(names):
        cad(scene(j)[0], n)
