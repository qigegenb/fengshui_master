"""户型风水结果变化自测（200次）。

模拟 200 个用户：每人不同的八字(年/月/日/时/性别) + 不同的户型布局(轮流分配4种)，
统计 逐宫吉凶分析(floor_analysis) 与 降级报告(headline+score) 的雷同情况。

用法:
    python backend/scripts/selftest_floor_variation.py [次数，默认200]
"""

import sys
import json
from collections import Counter
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from fengshui.bazi import BaZiEngine
from fengshui.rules import FengshuiEngine
from fengshui.agent import ReportAgent
from fengshui.api.analysis import build_floor_analysis

DIRECTIONS = ["北", "东北", "东", "东南", "南", "西南", "西", "西北"]

# 4 种不同户型布局 (房间名+宫位分布、缺角、门向)
LAYOUTS = [
    {"door": "南", "rooms": [("客厅", "东"), ("主卧", "东南"), ("次卧", "南"),
                             ("厨房", "北"), ("卫生间", "西")], "missing": []},
    {"door": "东", "rooms": [("客厅", "南"), ("主卧", "东"), ("厨房", "东南"),
                             ("卫生间", "北")], "missing": ["西北"]},
    {"door": "南", "rooms": [("客厅", "南"), ("主卧", "北"), ("次卧", "东"), ("书房", "东南"),
                             ("厨房", "西"), ("卫生间", "东北")], "missing": ["西南"]},
    {"door": "北", "rooms": [("客厅", "东南"), ("主卧", "西南"), ("次卧", "西"),
                             ("厨房", "东"), ("卫生间", "北"), ("阳台", "南")], "missing": ["东北"]},
]


def gen_combos(n: int = 200) -> list[dict]:
    seen = set()
    combos = []
    i = 0
    hours = ["23:30", "01:30", "03:30", "05:30", "07:30", "09:30",
             "11:30", "13:30", "15:30", "17:30", "19:30", "21:30"]
    while len(combos) < n:
        y = 1950 + (i * 7) % 75
        m = (i * 5) % 12 + 1
        d = (i * 11) % 28 + 1
        h = hours[i % 12]
        sex = (i % 2 == 0)
        key = (y, m, d, h, sex)
        if key not in seen:
            seen.add(key)
            combos.append({"birth_time": f"{y:04d}-{m:02d}-{d:02d} {h}", "is_male": sex})
        i += 1
    return combos


def build_floor_plan_data(layout: dict) -> dict:
    rooms = [{"name": n, "palace": p, "polygon": [], "center": [0, 0]}
             for n, p in layout["rooms"]]
    eight_palaces = {d: {"missing_ratio": 0} for d in DIRECTIONS}
    missing_corners = []
    for d in layout.get("missing", []):
        eight_palaces[d]["missing_ratio"] = 0.3
        missing_corners.append({"palace": d, "missing_ratio": 0.3, "severity": "中"})
    return {
        "rooms": rooms,
        "main_door": {"direction": layout["door"], "position": [0, 0]},
        "center": [0, 0],
        "outline_polygon": [[0, 0]],
        "eight_palaces": eight_palaces,
        "missing_corners": missing_corners,
        "external_sha": [],
    }


def floor_analysis_sig(fa: dict | None) -> str:
    if fa is None:
        return "none"
    palaces = tuple((p["direction"], p["star"], tuple(p["rooms"])) for p in fa["palaces"])
    highlights = tuple((h["direction"], h["star"]) for h in fa["highlights"])
    return json.dumps({"score": fa["score"], "palaces": palaces,
                       "highlights": highlights, "compat": fa["compatibility"]},
                      ensure_ascii=False)


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    combos = gen_combos(n)
    print(f"生成 {len(combos)} 组输入, 轮流分配 {len(LAYOUTS)} 种户型布局")

    agent = ReportAgent(llm_api_key="")  # 强制降级
    fa_sigs, fb_sigs, combined = [], [], []

    for i, c in enumerate(combos):
        layout = LAYOUTS[i % len(LAYOUTS)]
        fpd = build_floor_plan_data(layout)
        dt = datetime.strptime(c["birth_time"], "%Y-%m-%d %H:%M")
        bazi = BaZiEngine().calculate(c["birth_time"], c["is_male"], 116.4)
        feng = FengshuiEngine().calculate(dt.year, c["is_male"], layout["door"], fpd)
        feng["structured_data"]["bazi"] = bazi

        fa = build_floor_analysis(feng, fpd)
        rep = agent._fallback_report(feng, feng["rules_traced"], "r_test")
        fb = json.dumps({"headline": rep["summary"]["headline"],
                         "score": rep["summary"]["score"]}, ensure_ascii=False)

        fa_sigs.append(floor_analysis_sig(fa))
        fb_sigs.append(fb)
        combined.append(fa_sigs[-1] + "||" + fb)

    for title, sigs in [
        ("逐宫吉凶分析 floor_analysis", fa_sigs),
        ("降级报告 headline+score", fb_sigs),
        ("综合(floor_analysis + 降级报告)", combined),
    ]:
        counter = Counter(sigs)
        total = len(sigs)
        uniq = len(counter)
        max_dup = max(counter.values())
        print(f"\n===== {title} =====")
        print(f"总次数: {total} | 唯一数: {uniq} | 唯一率: {uniq/total*100:.1f}% | 最大重复: {max_dup}")
        top = counter.most_common(3)
        for sig, cnt in top:
            if cnt < 2:
                break
            print(f"  [{cnt}次相同] {sig[:100]}...")


if __name__ == "__main__":
    main()
