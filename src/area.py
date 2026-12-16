from shapely.geometry import box, Polygon
from shapely.ops import unary_union


def bounds(w, j):
    a, b, c, d = w
    if a == c and a in (0, 12000):
        a, c = (0, 200) if a == 0 else (11800, 12000)
    elif b == d == 10000:
        b = 9800
    elif b == d and (
        b == -1000 or b == 0 and a != 7300 or b == 5000 and (a == 0 or j == 4)
    ):
        d += 200
    elif a == c == 9500:
        a -= 100
    elif a == c == 4000 and j == 1:
        a -= 100
        c += 100
    elif a == c == 4000 and (j >= 3 or j == 2 and b == -1000):
        a, c = 4000, 4200
    elif a == c:
        a -= 50
        c += 50
    else:
        b -= 50
        d += 50
    return min(a, c), min(b, d), max(a, c), max(b, d)


def solid(f, j):
    return unary_union([box(*bounds(w, j)) for w in f["walls"]] + [box(*f["shaft"])])


def net(f, r, j):
    return (
        0
        if "上空" in r["name"]
        else Polygon(r["poly"]).difference(solid(f, j)).area / 1e6
    )


import math


def blocks(f):
    return [
        box(*a)
        for a in f["columns"] + [f["shaft"]] + ([f["extra"]] if "extra" in f else [])
    ]


def solid(f, j):
    return unary_union([box(*bounds(w, j)) for w in f["walls"]] + blocks(f))


def door(o):
    v = o["face"] in ["V", "W", "E"]
    a, b, p = o["start"], o["end"], o["line"]
    if v and p == 12000:
        p = 11900
    if v and p == 0:
        p = 100
    if v and p == 4000 and o["f"] >= 3:
        p += 100
    if not v:
        p += (
            -100
            if p == 10000
            else 100
            if p in (0, -1000) or p == 5000 and (a < 4000 or o["f"] == 5)
            else 0
        )
    return a, b, p, v


def arcs(o):
    if o["kind"] != "swing":
        return
    a, b, p, v = door(o)
    r = (b - a) / o["leaves"]
    d = o["side"]
    for h in [a, b] if o["leaves"] == 2 else [a if o["hinge"] == "start" else b]:
        k = 1 if h == a else -1
        base = p + d * (100 if o["face"] in ("N", "S", "W") else 50)

        def xy(x, y):
            return (y, x) if v else (x, y)

        yield [xy(h, base)] + [
            xy(
                h + k * r * math.cos(math.radians(i)),
                base + d * r * math.sin(math.radians(i)),
            )
            for i in range(91)
        ]


def opening(o):
    a, b, p, v = door(o)
    return box(p - 100, a, p + 100, b) if v else box(a, p - 100, b, p + 100)


def walls(f, j, ops):
    for w in f["walls"]:
        a, b, c, d = bounds(w, j)
        p = box(a, b, c, d)
        for o in ops:
            x, y, z, v = door(o)
            if v and a <= z <= c and d - b > c - a:
                p = p.difference(box(a - 1, x, c + 1, y))
            elif not v and b <= z <= d and c - a > d - b:
                p = p.difference(box(x, b - 1, y, d + 1))
        yield p
