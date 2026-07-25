"""结果变化自测脚本（200次）。

目的: 定位"不同输入产出相同结果"的雷同问题。

测试两条确定性链路（LLM 路径另行小样本抽查，因其慢且会限流）:
1. 八字解读链: BaZiEngine.calculate() → 复刻前端 buildReading() 的解读全文
   （对应 bazi-result 页用户实际看到的白话解读），hash 去重统计。
2. 报告降级链: FengshuiEngine.calculate() → ReportAgent._fallback_report()
   的 headline + score（对应 report 页顶部摘要），hash 去重统计。

用法:
    python backend/scripts/selftest_variation.py [次数，默认200]

注意: build_reading_text() 必须与 frontend/src/utils/baziReading.ts 的
buildReading() 保持一致，前端优化后需同步更新本脚本。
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


# ===== 复刻前端 baziReading.ts 的映射表（保持一致）=====
GAN_PERSONALITY = {
    "甲": "如参天大树，正直仁厚、有担当，上进心强，天生自带领导力，不轻易向困难低头",
    "乙": "如花草藤蔓，外柔内刚、适应力强，有耐心、能屈能伸，善于以柔克刚",
    "丙": "如太阳当空，热情大方、光明磊落，充满正能量，走到哪里都能温暖身边的人",
    "丁": "如灯烛之火，温柔细腻、洞察力强，外冷内热，善于照亮和照顾身边的人",
    "戊": "如高山厚土，忠厚稳重、守信重诺，包容心强，是值得托付依靠的人",
    "己": "如田园湿土，温和细致、善于包容，务实低调，擅长默默积累与滋养",
    "庚": "如刀剑之金，果断刚毅、重情重义，执行力强，敢作敢当有魄力",
    "辛": "如珠宝美玉，精致敏锐、自尊心强，气质优雅，追求品质与完美",
    "壬": "如江河湖海，聪明机敏、胆识过人，适应力强，气势磅礴善谋略",
    "癸": "如雨露甘霖，心思缜密、善解人意，温柔而有韧性，想象力丰富",
}
ELEMENT_PERSONALITY = {
    "金": "性格果断刚毅，重情重义，做事有原则、有魄力，天生自带气场",
    "木": "心地仁慈宽厚，有上进心，像大树一样坚韧向上，富有同情心",
    "水": "聪明机敏，适应力强，思维灵活善变通，洞察人心",
    "火": "热情开朗，行动力强，待人彬彬有礼，充满感染力",
    "土": "忠厚老实，稳重踏实，包容心强，是值得信赖的人",
}
STRENGTH_NOTE = {
    "旺": "{el}命日主自身能量充沛，主观意识强、有主见，但有时略显固执，宜多听取他人意见",
    "弱": "{el}命日主性格温和内敛，善于配合协调，但有时决断力稍弱，宜多结交贵人助力",
    "中和": "{el}命日主能量平衡，张弛有度，是比较理想的命局状态",
}
ELEMENT_EXCESS_DESC = {
    "金": "讲义气、执行力强，但容易固执己见、锋芒太露",
    "木": "上进心强、有主见，但容易钻牛角尖、不善变通",
    "水": "聪明多智、心思细腻，但容易想太多、优柔寡断",
    "火": "热情积极、雷厉风行，但容易急躁冲动、缺乏耐心",
    "土": "稳重可靠、踏实肯干，但容易安于现状、缺乏变通",
}
ELEMENT_DEFICIENT_DESC = {
    "金": "决断力稍弱，可多接触白色、金属饰品来补益",
    "木": "进取心稍弱，可多接触绿色、多亲近自然来补益",
    "水": "灵活性稍弱，可多接触黑色蓝色、近水而居来补益",
    "火": "行动力稍弱，可多接触红色、多晒太阳运动来补益",
    "土": "稳定性稍弱，可多接触黄色、规律作息来补益",
}
ELEMENT_LUCK = {
    "金": {"color": "白色、金色、银色", "direction": "西方", "number": "4、9", "industry": "金融、五金、珠宝"},
    "木": {"color": "绿色、青色", "direction": "东方", "number": "3、8", "industry": "教育、文化、园林"},
    "水": {"color": "黑色、蓝色", "direction": "北方", "number": "1、6", "industry": "贸易、物流、水产"},
    "火": {"color": "红色、紫色", "direction": "南方", "number": "2、7", "industry": "能源、餐饮、传媒"},
    "土": {"color": "黄色、棕色", "direction": "中宫、西南", "number": "5、0", "industry": "地产、农业、建筑"},
}


def fmt_count(n: float) -> str:
    """复刻前端 fmtCount: 3.0→'3', 3.2→'3.2'。"""
    r = round(n, 1)
    return str(int(r)) if float(r).is_integer() else f"{r:.1f}"


def build_reading_text(r: dict) -> str:
    """复刻前端 buildReading() + bazi-result 页渲染的全部解读文本。"""
    dm = r.get("day_master", "")
    dme = r.get("day_master_element", "")
    strength = r.get("strength") or ""
    wuxing = {k: r["wuxing_count"].get(k, 0) for k in ["金", "木", "水", "火", "土"]}
    favorable = r.get("favorable_elements") or []

    personality = (
        GAN_PERSONALITY.get(dm)
        or ELEMENT_PERSONALITY.get(dme)
        or "性格独特，兼具多种特质"
    )
    if "旺" in strength:
        sk = "旺"
    elif "弱" in strength:
        sk = "弱"
    else:
        sk = "中和"
    strength_note = STRENGTH_NOTE[sk].replace("{el}", dme)

    # 前端: Object.entries 按 金木水火土 插入序, sort((a,b)=>b[1]-a[1]) 为稳定排序
    entries = [(k, wuxing[k]) for k in ["金", "木", "水", "火", "土"]]
    sorted_e = sorted(entries, key=lambda kv: -kv[1])  # Python sorted 稳定, 等价 JS
    max_el, max_count = sorted_e[0]
    min_el, min_count = sorted_e[-1]
    strongest_text = f"五行中{max_el}最旺（占{fmt_count(max_count)}），{ELEMENT_EXCESS_DESC.get(max_el, '')}"
    weakest_text = f"五行中{min_el}最弱（占{fmt_count(min_count)}），{ELEMENT_DEFICIENT_DESC.get(min_el, '')}"

    fav = []
    seen = set()
    for el in favorable:
        if el and el not in seen:
            seen.add(el)
            fav.append(el)

    parts = [
        r.get("day_master_name", ""),
        strength,
        personality,
        strength_note,
        strongest_text,
        weakest_text,
    ]
    for el in fav:
        luck = ELEMENT_LUCK.get(el)
        if luck:
            parts.append(
                f"喜{el}:色{luck['color']}方{luck['direction']}数{luck['number']}业{luck['industry']}"
            )
    return "|".join(parts)


# ===== 生成互不相同的输入组合 =====
HOURS = ["23:30", "01:30", "03:30", "05:30", "07:30", "09:30",
         "11:30", "13:30", "15:30", "17:30", "19:30", "21:30"]


def gen_combos(n: int = 200) -> list[dict]:
    """生成 n 组互不相同的 (年, 月, 日, 时辰, 性别)。"""
    seen = set()
    combos = []
    i = 0
    while len(combos) < n:
        y = 1950 + (i * 7) % 75          # 1950-2024
        m = (i * 5) % 12 + 1             # 1-12
        d = (i * 11) % 28 + 1            # 1-28
        h = HOURS[i % 12]                # 12 时辰
        sex = (i % 2 == 0)               # 性别交替
        key = (y, m, d, h, sex)
        if key not in seen:
            seen.add(key)
            combos.append({
                "birth_time": f"{y:04d}-{m:02d}-{d:02d} {h}",
                "is_male": sex,
            })
        i += 1
    return combos


# ===== 两条链路 =====
def bazi_reading_sig(bazi_engine: BaZiEngine, combo: dict) -> str:
    r = bazi_engine.calculate(combo["birth_time"], combo["is_male"], 116.4)
    return build_reading_text(r)


def report_fallback_sig(agent: ReportAgent, combo: dict) -> str:
    dt = datetime.strptime(combo["birth_time"], "%Y-%m-%d %H:%M")
    bazi = BaZiEngine().calculate(combo["birth_time"], combo["is_male"], 116.4)
    feng = FengshuiEngine().calculate(dt.year, combo["is_male"], "南", None)
    feng["structured_data"]["bazi"] = bazi
    rep = agent._fallback_report(feng, feng["rules_traced"], "r_test")
    # 用户最先看到的是顶部 headline + score, 以此为雷同判定依据
    return json.dumps(
        {"headline": rep["summary"]["headline"], "score": rep["summary"]["score"]},
        ensure_ascii=False, sort_keys=True,
    )


# ===== 统计 =====
def report_stats(title: str, sigs: list[str], combos: list[dict]) -> None:
    total = len(sigs)
    counter = Counter(sigs)
    unique = len(counter)
    dup_groups = sum(1 for c in counter.values() if c > 1)
    max_dup = max(counter.values()) if counter else 0
    print(f"\n===== {title} =====")
    print(f"总次数: {total}")
    print(f"唯一结果数: {unique}")
    print(f"唯一率: {unique / total * 100:.1f}%")
    print(f"雷同组数(≥2次相同): {dup_groups}")
    print(f"最大重复次数: {max_dup}")
    # 打印重复最多的前 5 组及其样本输入
    print("--- 重复最多的前5组 ---")
    for sig, cnt in counter.most_common(5):
        if cnt < 2:
            break
        sample = next(c for c, s in zip(combos, sigs) if s == sig)
        preview = sig if len(sig) < 90 else sig[:90] + "..."
        print(f"  [{cnt}次相同] 样例输入 {sample['birth_time']} 性别{'男' if sample['is_male'] else '女'}")
        print(f"           内容: {preview}")


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    combos = gen_combos(n)
    print(f"生成 {len(combos)} 组互不相同的输入 (年/月/日/时辰/性别)")

    bazi_engine = BaZiEngine()
    agent = ReportAgent(llm_api_key="")  # 强制降级, 不触发 LLM

    bazi_sigs = [bazi_reading_sig(bazi_engine, c) for c in combos]
    fallback_sigs = [report_fallback_sig(agent, c) for c in combos]

    report_stats("八字解读链 (bazi-result 页白话解读)", bazi_sigs, combos)
    report_stats("报告降级链 (report 页 headline+score)", fallback_sigs, combos)


if __name__ == "__main__":
    main()
