import sys


def cairo_input(svg):
    # Cairo's Win32 backend selects the first family even when it lacks CJK glyphs.
    if sys.platform == "win32":
        svg = svg.replace("Noto Sans CJK SC,sans-serif", "Microsoft YaHei,sans-serif")
    return svg.encode("utf8")
