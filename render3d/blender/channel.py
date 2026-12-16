# Additional drainage view, not one of the six presentation cameras.
from pathlib import Path

p = Path(__file__).with_name("build_and_render.py")
exec(compile(p.read_text().split("# BEGIN_RENDER")[0], str(p), "exec"))
b1, b2 = s["bridges"]
Y = (s["retainingY"] + s["axes"][1][-1]) / 2
scene["cameras"].append(
    [
        "Check_Drain",
        [b2[0] - 120, Y - 210, s["road"] + 540],
        [b1[2] - 520, Y + 20, s["road"] - 1270],
        19,
    ]
)
lamp("inspection", "POINT", [b1[2] + 830, Y, s["road"] - 580], 380)
render(6, False)
