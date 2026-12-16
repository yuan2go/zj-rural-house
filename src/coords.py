from copy import deepcopy


def local(data):
    s = deepcopy(data)

    def pt(p):
        p[0] = 12000 - p[0]

    def rect(p):
        p[0], p[2] = 12000 - p[2], 12000 - p[0]

    for k in (
        "canopy",
        "trap",
        "bed",
        "secondary",
        "flue_box",
        "stairs_opening",
        "landing",
        "tv",
    ):
        rect(s[k])
    for a in s["columns"] + s["bridges"]:
        rect(a)
    pt(s["chimney"])
    s["axes"][0] = [12000 - x for x in s["axes"][0][::-1]]
    for f in s["floors"]:
        for k in ("main", "extra", "wet_core", "shaft"):
            if k in f:
                rect(f[k])
        for a in list(f["core"].values()) + f["columns"]:
            rect(a)
        for a in f["rails"] + f["walls"]:
            a[0], a[2] = 12000 - a[0], 12000 - a[2]
        for r in f["rooms"]:
            for p in r["poly"] + [r["label"]]:
                pt(p)
            r["name"] = r["name"].translate(str.maketrans("东西", "西东"))
        for p in f["targets"]:
            pt(p)
        for a in f["items"]:
            a[1], a[3] = 12000 - a[3], 12000 - a[1]
        for a in f["mep"]:
            a[1] = 12000 - a[1]
    for o in s["openings"]:
        if o["face"] in ("E", "W", "V"):
            o["line"] = 12000 - o["line"]
            o["face"] = {"E": "W", "W": "E", "V": "V"}[o["face"]]
            if "side" in o:
                o["side"] *= -1
        else:
            o["start"], o["end"] = 12000 - o["end"], 12000 - o["start"]
            if "hinge" in o:
                o["hinge"] = "end" if o["hinge"] == "start" else "start"
    return s
