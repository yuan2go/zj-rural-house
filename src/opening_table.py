import csv


def write_openings(path, openings):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "序号",
                "楼层",
                "朝向或内墙",
                "类型",
                "墙线",
                "起点",
                "终点",
                "洞宽",
                "底标高",
                "顶标高",
                "洞高",
                "备注",
            ]
        )
        for n, q in enumerate(openings, 1):
            w.writerow(
                [
                    n,
                    str(q["f"]) + "F",
                    q["face"],
                    q["type"],
                    q["line"],
                    q["start"],
                    q["end"],
                    q["end"] - q["start"],
                    q["bottom"],
                    q["top"],
                    q["top"] - q["bottom"],
                    "半层平台上 900" if q.get("stair") else q.get("glass", ""),
                ]
            )
