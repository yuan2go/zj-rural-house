"""Extract comparison quantities in world coordinates, using local() only for area.net."""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from shapely.geometry import Polygon, box
from area import net
from coords import local
from opening_table import write_openings

ROOT = Path(__file__).resolve().parents[1]
NOTE = "基于 spec.json 方案几何自动计算，不含施工损耗与结构梁柱深化展开，仅作比价基准与核对施工方报量用"
EXTRA = "开启方式,型材系列,玻璃配置,纱窗,防坠/限位,估算面积㎡,单价预估,备注".split(",")


def number(value):
    return f"{value:.5f}".rstrip("0").rstrip(".")


def save_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".csv.tmp")
    with temp.open("w", newline="", encoding="utf-8-sig") as stream:
        csv.writer(stream, lineterminator="\n").writerows(rows)
    temp.replace(path)


def area(o):
    return (o["end"] - o["start"]) * (o["top"] - o["bottom"]) / 1e6


def category(o, axes):
    face = o["face"]
    if o.get("stair"):
        return f"北楼梯窗 {o['end']-o['start']}×{o['top']-o['bottom']}"
    if face == "W":
        return "西晒窗"
    if o.get("divisions"):
        return f"{o['f']}F 分段框窗"
    if o["kind"] == "window":
        return "普通窗"
    if o["kind"] == "in_frame_sliding":
        return f"{o['f']}F 框内联动阳台门"
    if face in ("I", "V"):
        return "室内门·" + o["type"]
    if o["type"] == "侧门":
        return "侧门"
    if o["f"] == 1 and face == "S" and o["line"] == axes[1][0]:
        return "院门" if o["start"] >= axes[0][-2] else "入户门"
    return "其他外门·" + o["type"]


def glass(o, s):
    if o["face"] == "W":
        return "双银 Low-E 建议" + ("·磨砂" if o.get("frosted") else "")
    if o["kind"] == "window" or o["kind"] == "in_frame_sliding":
        return s["materials"]["glass"]
    return "门扇另核"


def schedule(s, target):
    # Share the exact openings.csv writer with 2D, including future versions.
    with TemporaryDirectory() as d:
        path = Path(d) / "openings.csv"
        write_openings(path, s["openings"])
        with path.open(encoding="utf-8-sig", newline="") as f:
            header, *rows = csv.reader(f)
    header[-1] = "图纸备注"
    original = {}
    if target.exists():
        with target.open(encoding="utf-8-sig", newline="") as f:
            fields, *old = csv.reader(f)
        if fields != header + EXTRA or len(old) != len(rows):
            raise ValueError("门窗表列或行数变化，请先人工核对映射")
        for row in old:
            if len(row) != len(fields) or row[0] in original:
                raise ValueError("门窗表缺列或序号重复")
            original[row[0]] = row
    result = [header + EXTRA]
    for row, o in zip(rows, s["openings"], strict=True):
        mode = {"swing": "平开", "folding": "折叠", "sliding": "推拉",
                "in_frame_sliding": "框内联动", "window": "待定"}[o["kind"]]
        ext = [mode, "", glass(o, s), "", "", "", "", ""]
        if original:
            old = original[row[0]]
            if old[1:5] != row[1:5] or old[5:7] != row[5:7] and any(
                other[1:7] == row[1:7] for other in original.values()
            ):
                raise ValueError(f"洞口 {row[0]} 身份变化，请核对采购列")
            ext = old[len(header):]
        ext[EXTRA.index("估算面积㎡")] = number(area(o))
        result.append(row + ext)
    save_csv(target, result)


def quantities(s):
    rows = []

    def add(group, label, value, unit="㎡", count="", face="", glazing=""):
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"工程量异常 {label} = {value}")
        rows.append([group, label, face, glazing, count, number(value), unit, NOTE])

    floors = s["floors"]
    (west, _, mid, east, end), (south, half, north) = s["axes"]
    eave, ridge, back = s["roof"]
    levels = s["levels"] + [eave[1]]
    control = indoor = envelope = balconies = terraces = 0
    for j, (f, mapped) in enumerate(zip(floors, local(s)["floors"])):
        label = f"{j + 1}F"
        shell = box(*f["main"])
        void = usable = balcony = 0
        for room, r in zip(f["rooms"], mapped["rooms"]):
            name = room["name"]
            shape = Polygon(room["poly"])
            size = shape.area / 1e6
            if "露台" in name or "阳台" in name:
                add("防水", label + name, size)
                if "阳台" in name:
                    balcony += size
                else:
                    terraces += size
                shell = shell.difference(shape)
            elif "上空" in name:
                void += shell.intersection(shape).area / 1e6
            elif "小院" not in name:
                usable += net(mapped, r, j)
        balconies += balcony
        height = levels[j + 1] - levels[j]
        gross = shell.area / 1e6 - void + balcony / 2
        # Split main/annex wall runs at the common boundary (different storey heights).
        perimeter = shell.length
        if j + 1 < len(s["annex"]):
            annex = box(east, half, end, north)
            shared = annex.boundary.intersection(shell.boundary).length
            perimeter -= shared
            envelope += (annex.length - shared) * (s["annex"][j+1] - s["annex"][j])
            gross += annex.area / 1e6
        envelope += perimeter * height
        add("面积", label + "控制建筑面积", gross)
        add("面积", label + "净室内", usable)
        control += gross
        indoor += usable
    add("汇总", "总建筑面积（估算）", control)
    add("汇总", "净室内合计", indoor)
    add("汇总", "露台防水", terraces)
    add("汇总", "阳台防水", balconies)

    groups = defaultdict(list)
    deductions = stone_doors = 0
    for o in s["openings"]:
        if o["end"] <= o["start"] or o["top"] <= o["bottom"]:
            raise ValueError(o)
        kind = category(o, s["axes"])
        groups[kind, o["face"], glass(o, s)].append(area(o))
        if kind not in ("侧门", "院门") and o["face"] not in ("I", "V"):
            deductions += area(o)
        if o["f"] == 1 and o["face"] == "S" and o["line"] == south and o["end"] <= mid:
            stone_doors += area(o)
    for (kind, face, glazing), areas in sorted(groups.items()):
        add("洞口", kind, sum(areas), "㎡", len(areas), face, glazing)
    count = sum(len(values) for values in groups.values())
    if not count or count != len(s["openings"]):
        raise ValueError("洞口统计不符")
    add("汇总", "门窗洞口", sum(map(sum, groups.values())), "㎡", count)
    west_windows = [o for o in s["openings"] if o["face"] == "W" and o["kind"] == "window"]
    add("汇总", "西向防西晒 Low-E 窗", sum(map(area, west_windows)), "㎡", len(west_windows))

    width = floors[-1]["main"][2] - floors[-1]["main"][0]
    add("屋面", "双坡水平投影", width * (back[0] - eave[0]) / 1e6)
    add("屋面", "双坡斜面瓦", width * (math.dist(eave, ridge) + math.dist(ridge, back)) / 1e6)
    rail = 0
    for j, f in enumerate(floors, 1):
        length = sum(math.dist(a[:2], a[2:]) for a in f["rails"]) / 1000
        if length:
            add("栏杆", f"{j}F 栏杆", length, "m")
            rail += length
    bridges = sum(2 * (d - b) for a, b, c, d in s["bridges"]) / 1000
    ditch = (end - west - sum(c - a for a, b, c, d in s["bridges"])) / 1000
    add("栏杆", "双桥两侧", bridges, "m")
    add("栏杆", "沟边扣桥口", ditch, "m")
    add("汇总", "铁艺栏杆合计（含待分材）", rail + bridges + ditch, "m")
    walls = (envelope + (back[0] - eave[0]) * (ridge[1] - eave[1])) / 1e6
    stone = (mid - west) * (levels[1] - levels[0]) / 1e6 - stone_doors
    add("立面", "外墙毛面积", walls)
    add("立面", "外墙洞口扣减", deductions)
    add("立面", "1F 南面西开间文化石净面", stone)
    add("立面", "真石漆净面", walls - deductions - stone)
    route = s["smoke"]["route"]
    add("烟道", "双层保温不锈钢管", sum(math.dist(a, b) for a, b in zip(route, route[1:])) / 1000, "m")
    add("烟道", "刚性抱箍", len(s["smoke"]["brackets"]), "道")
    return rows


def main():
    s = json.loads((ROOT / "spec.json").read_bytes())
    rows = quantities(s)
    schedule(s, ROOT / "engineering/window-door-schedule.csv")
    output = ROOT / "procurement"
    header = ["类别", "分项", "朝向", "玻璃口径", "数量（樘）", "工程量", "单位", "说明"]
    save_csv(output / "boq.csv", [header] + rows)
    md = [f"# {s['version']} 工程量核对表", "", "> " + NOTE, "",
          "分项与汇总请勿叠加。洞口按墙洞外包计，I/V 为内墙。玻璃为询价口径，西窗含磨砂高窗，门扇另核。",
          "", "|" + "|".join(header[:-1]) + "|", "|---|---|---|---|---:|---:|---|"]
    md += ["|" + "|".join(map(str, r[:-1])) + "|" for r in rows]
    md += ["", "## 算量边界", "",
           "- 控制建筑面积按主楼轮廓加副楼，扣院落、露台和客厅上空，阳台暂计半，报建以属地核定为准。净室内按 areas.csv 分区扣墙柱井后加总，含楼梯，不含室外。",
           "- 露台与阳台计水平面，不计上翻。屋面按两坡实长（本版坡度 40%，投影乘 √1.16），不含老虎窗及另加挑檐。",
           "- 墙按各层外轮廓分主副楼层高展开，含两片山尖及阳台侧返墙，共墙、院墙、标高差小收边另核。扣外洞一次，跨层梯窗按整窗扣。文化石按首层南面西开间扣入户门，其余为真石漆，未扣饰条或加洞口侧壁。",
           "- 栏杆按 rails 全计（含挑空边，玻璃与铁艺分材复核），加两桥侧边及沟边净段。烟管沿 smoke.route 三维中心线，含穿墙起段，三通、帽、套筒和锚固件另报。"]
    (output / "boq_summary.md").write_bytes(("\n".join(md) + "\n").encode())
    print(len(rows), "BOQ rows,", len(s["openings"]), "openings")


if __name__ == "__main__":
    main()
