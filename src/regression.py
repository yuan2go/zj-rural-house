"""Exercise failure branches without writing to the design directory."""

from tempfile import TemporaryDirectory
from copy import deepcopy
from contextlib import redirect_stdout
from io import StringIO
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
