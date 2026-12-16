"""Exercise failure branches without writing to the design directory."""

from tempfile import TemporaryDirectory
from copy import deepcopy
from contextlib import redirect_stdout
from io import StringIO
import csv
from boq import quantities, schedule
import verify_plan as v

with TemporaryDirectory() as d:
    v.out = v.Path(d)

    def run(change, expected):
        saved = deepcopy(v.world)
        change(v.world)
        v.s = v.local(v.world)
        v.F = v.s["floors"]
        v.O = v.s["openings"]
        with redirect_stdout(StringIO()):
            errors = v.verify()
        assert any(expected in x for x in errors), errors
        print("detected", expected)
        v.world = saved

    run(lambda s: s["floors"][2]["items"][-2].__setitem__(4, 3860), "坐便2前净深540")
    run(lambda s: s["floors"][2]["items"][-1].__setitem__(1, 3300), "独卫关门")
    run(lambda s: s["going"].__setitem__(0, 290), "梯段投影")
    run(
        lambda s: next(
            o for o in s["openings"] if o["kind"] == "in_frame_sliding"
        ).update(stack=1450),
        "框内净开1250",
    )
    run(lambda s: s["chimney"].__setitem__(2, 11800), "烟囱与卧室窗")
    run(
        lambda s: next(o for o in s["openings"] if o["line"] == 2400).update(side=1),
        "主卫内开",
    )
    run(
        lambda s: next(o for o in s["openings"] if o["face"] == "W").update(start=1000),
        "西窗坐标",
    )
    run(lambda s: s["site"].update(east_discharge=True), "东侧禁排")
    run(
        lambda s: next(o for o in s["openings"] if o.get("stair")).update(top=3125),
        "平台窗",
    )
    run(
        lambda s: s["floors"][1]["items"][2].__setitem__(
            slice(1, None), s["kitchen"]["requested_stack"]
        ),
        "2F 通路",
    )
    run(lambda s: s["smoke"]["route"][0].__setitem__(2, 4720), "桥上保守净空")

    rows = quantities(v.world)
    totals = {r[1]: float(r[5]) for r in rows if r[0] == "汇总"}
    assert totals["总建筑面积（估算）"] == 392
    assert totals["露台防水"] == 68 and totals["阳台防水"] == 8
    assert sum(r[4] for r in rows if r[0] == "洞口") == 57
    assert sum(r[4] for r in rows if r[1] == "西晒窗") == 6
    bad = deepcopy(v.world)
    bad["openings"][0]["end"] = bad["openings"][0]["start"]
    try:
        quantities(bad)
    except ValueError:
        print("detected zero-width opening")
    else:
        raise AssertionError("zero width accepted")

    path = v.Path(d) / "schedule.csv"
    schedule(v.world, path)
    with path.open(encoding="utf-8-sig", newline="") as f:
        header, *records = csv.reader(f)
    records[0][-2:] = ["123", "保留,报价"]
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows([header, *reversed(records)])
    changed = deepcopy(v.world)
    changed["openings"][0]["top"] += 10
    schedule(changed, path)
    with path.open(encoding="utf-8-sig", newline="") as f:
        first = list(csv.reader(f))[1]
    assert first[-3:] == ["0.561", "123", "保留,报价"]
    before = path.read_bytes()
    changed["openings"].pop()
    try:
        schedule(changed, path)
    except ValueError:
        assert path.read_bytes() == before
        print("detected unmatched purchase rows")
    else:
        raise AssertionError("purchase row silently lost")
