"""姻缘时机预测（确定性引擎）。

基于单人八字推演未来最有结婚机缘的年份。方法论（传统子平姻缘理论）：
- 配偶星：男命看财星（正财为主/偏财次），女命看官星（正官为主/七杀次）
- 配偶宫：日支
- 流年信号：配偶星透出、配偶宫逢合/三合、天合地合、红鸾/天喜/桃花、大运走配偶星

纯确定性算法，输出结构化数据 + 规则兜底大白话文案（LLM 不可用时直接使用）。
LLM 润色由 agent 层 ReportAgent.polish_marriage 负责，本模块不依赖 agent。
"""

from datetime import datetime

from .ganzhi import (
    TIAN_GAN, GAN_WUXING, GAN_HE,
    ZHI_LIU_HE, ZHI_LIU_CHONG, ZHI_SAN_HE,
)
from .wuxing import KE
from .shishen import ten_god
from .dayun import liu_nian
from .shensha import taohua, hongluan, tianxi


# 流年扫描年数
SCAN_YEARS = 12
# 最佳姻缘年阈值
BEST_THRESHOLD = 65


# === 地支关系辅助 ===

def _is_liu_he(z1: str, z2: str) -> bool:
    return (z1, z2) in ZHI_LIU_HE or (z2, z1) in ZHI_LIU_HE


def _is_liu_chong(z1: str, z2: str) -> bool:
    return (z1, z2) in ZHI_LIU_CHONG or (z2, z1) in ZHI_LIU_CHONG


def _is_san_he(z1: str, z2: str) -> bool:
    if z1 == z2:
        return False
    for group in ZHI_SAN_HE:
        if z1 in group and z2 in group:
            return True
    return False


# === 配偶星推导 ===

def _spouse_star(day_gan: str, is_male: bool) -> dict:
    """推导配偶星：名称 + 对应天干 + 五行。

    男命配偶星为财星（我克者），女命为官星（克我者）。
    """
    primary_name = "正财" if is_male else "正官"
    secondary_name = "偏财" if is_male else "七杀"

    primary_gan = next((g for g in TIAN_GAN if ten_god(day_gan, g) == primary_name), "")
    secondary_gan = next((g for g in TIAN_GAN if ten_god(day_gan, g) == secondary_name), "")

    day_xing = GAN_WUXING.get(day_gan, "")
    if is_male:
        # 我克者为财
        spouse_element = KE.get(day_xing, "")
    else:
        # 克我者为官
        spouse_element = next((k for k, v in KE.items() if v == day_xing), "")

    return {
        "primary_name": primary_name,
        "secondary_name": secondary_name,
        "primary_gan": primary_gan,
        "secondary_gan": secondary_gan,
        "spouse_element": spouse_element,
    }


def _dayun_gan_for_age(dayun_list: list, age: int) -> str:
    """取某年龄所在大运的天干。"""
    for dy in dayun_list or []:
        a = dy.get("age", 0)
        if a <= age < a + 10:
            gz = dy.get("ganzhi", "")
            return gz[0] if gz else ""
    return ""


# === 命局分析 ===

def _analyze_natal(four_pillars: dict, day_gan: str, spouse: dict) -> dict:
    """分析命局姻缘特征：配偶星透干情况 + 配偶宫状态。"""
    star_gans = {spouse["primary_gan"], spouse["secondary_gan"]}
    pillar_gans = [four_pillars[k][0] for k in ("year", "month", "day", "hour")]
    star_count = sum(1 for g in pillar_gans if g in star_gans)

    day_zhi = four_pillars["day"][1]
    month_zhi = four_pillars["month"][1]
    hour_zhi = four_pillars["hour"][1]

    if _is_liu_he(day_zhi, month_zhi) or _is_liu_he(day_zhi, hour_zhi):
        palace_state = "配偶宫逢合"
    elif _is_liu_chong(day_zhi, month_zhi) or _is_liu_chong(day_zhi, hour_zhi):
        palace_state = "配偶宫逢冲"
    else:
        palace_state = "配偶宫安稳"

    return {
        "star_present": star_count > 0,
        "star_count": star_count,
        "palace_state": palace_state,
    }


# === 流年逐年评分 ===

def _score_year(
    ln_gz: str, day_gan: str, day_zhi: str, year_zhi: str,
    spouse: dict, dayun_gan: str,
) -> tuple[int, list[str], str]:
    """对单个流年计算姻缘评分、信号列表、强弱等级。"""
    ln_gan, ln_zhi = ln_gz[0], ln_gz[1]
    signals: list[str] = []
    score = 25

    # 天合地合（极强）：流年干支与日柱天合地合
    gan_he = (ln_gan, day_gan) in GAN_HE
    zhi_he = _is_liu_he(ln_zhi, day_zhi)
    if gan_he and zhi_he:
        score += 40
        signals.append("天合地合")
    elif zhi_he:
        score += 20
        signals.append("配偶宫逢合")

    # 配偶星透出
    if ln_gan == spouse["primary_gan"]:
        score += 25
        signals.append("配偶星透出")
    elif ln_gan == spouse["secondary_gan"]:
        score += 12
        signals.append("偏配偶星现")

    # 配偶宫三合
    if _is_san_he(ln_zhi, day_zhi):
        score += 10
        signals.append("配偶宫三合")

    # 神煞
    if ln_zhi == hongluan(year_zhi):
        score += 12
        signals.append("红鸾星动")
    if ln_zhi == tianxi(year_zhi):
        score += 8
        signals.append("天喜临门")
    if ln_zhi == taohua(day_zhi) or ln_zhi == taohua(year_zhi):
        score += 8
        signals.append("桃花显现")

    # 大运走配偶星（背景加成）
    if dayun_gan and dayun_gan in (spouse["primary_gan"], spouse["secondary_gan"]):
        score += 8
        signals.append("大运走配偶星")

    score = max(0, min(100, score))
    level = "强" if score >= 70 else ("中" if score >= 50 else "弱")
    return score, signals, level


# === 规则兜底文案（大白话） ===

def _rule_natal_reading(
    day_master_name: str, is_male: bool, spouse: dict, natal: dict,
) -> str:
    role = "男命" if is_male else "女命"
    star_meaning = "妻星（正财）" if is_male else "夫星（正官）"
    count = natal["star_count"]
    name = spouse["primary_name"]
    if count >= 2:
        star_desc = f"命中{name}明显（出现{count}处），异性缘较旺，感情机会偏多。"
    elif count == 1:
        star_desc = f"命中{name}清透（出现1处），姻缘较为专一稳定。"
    else:
        star_desc = f"命中{name}不显，姻缘需待大运流年引动，多为晚成之象。"
    palace_desc = {
        "配偶宫逢合": "配偶宫（日支）逢合，感情易得机缘撮合，婚期往往来得较顺。",
        "配偶宫逢冲": "配偶宫（日支）逢冲，感情易有波折起伏，宜用心经营、把握合年。",
        "配偶宫安稳": "配偶宫（日支）安稳，感情发展平顺，多能水到渠成。",
    }[natal["palace_state"]]
    return (
        f"你是{day_master_name}日主的{role}，{star_meaning}五行属{spouse['spouse_element']}。"
        f"{star_desc}{palace_desc}"
    )


def _rule_summary(best_years: list[int]) -> str:
    if best_years:
        yrs = "、".join(str(y) for y in best_years)
        return f"综合配偶星与配偶宫推演，{yrs} 年姻缘信号最强，是最值得把握的结婚机缘年。"
    return "近年姻缘信号偏弱，宜先充实自我、广结善缘，待配偶星旺年再图大事。"


def _rule_advice(spouse: dict, natal: dict) -> list[str]:
    advice = [
        f"多亲近五行属{spouse['spouse_element']}的人事物，有助催旺姻缘。",
        "感情贵在真诚经营，命理仅作传统文化参考，切勿因年份而草率决定终身大事。",
    ]
    if natal["palace_state"] == "配偶宫逢冲":
        advice.insert(0, "配偶宫逢冲，恋爱中宜多沟通包容，避开冲年仓促结婚。")
    if not natal["star_present"]:
        advice.insert(0, "命中配偶星不显，宜主动拓展社交圈，增加结识良缘的机会。")
    return advice


def _rule_year_comments(yearly: list[dict], best_years: list[int]) -> dict:
    comments = {}
    for yp in yearly:
        if yp["year"] in best_years:
            sig = "、".join(yp["signals"][:3]) if yp["signals"] else "姻缘星动"
            comments[str(yp["year"])] = (
                f"{yp['year']}年（{yp['ganzhi']}）{sig}，姻缘机会突出，宜主动把握。"
            )
    return comments


# === 主函数 ===

def marriage_timing(bazi_result: dict, is_male: bool) -> dict:
    """姻缘时机预测主函数。

    Args:
        bazi_result: BaZiEngine.calculate() 的完整输出
        is_male: 是否男命

    Returns:
        结构化姻缘预测 + 规则兜底大白话文案
    """
    day_gan = bazi_result["day_master"]
    day_master_name = bazi_result.get("day_master_name", day_gan)
    four_pillars = bazi_result["four_pillars"]
    day_zhi = four_pillars["day"][1]
    year_zhi = four_pillars["year"][1]
    dayun_list = bazi_result.get("dayun", [])

    # 配偶星
    spouse = _spouse_star(day_gan, is_male)

    # 命局分析
    natal = _analyze_natal(four_pillars, day_gan, spouse)

    # 出生年（用于算流年虚岁）
    current_year = datetime.now().year
    try:
        birth_year = int(str(bazi_result.get("solar_time", ""))[:4])
    except (ValueError, TypeError):
        birth_year = current_year - 30

    # 流年逐年扫描
    yearly: list[dict] = []
    for ln in liu_nian(current_year, SCAN_YEARS):
        yr = ln["year"]
        age = yr - birth_year
        dayun_gan = _dayun_gan_for_age(dayun_list, age)
        score, signals, level = _score_year(
            ln["ganzhi"], day_gan, day_zhi, year_zhi, spouse, dayun_gan,
        )
        yearly.append({
            "year": yr,
            "ganzhi": ln["ganzhi"],
            "age": age,
            "score": score,
            "signals": signals,
            "level": level,
        })

    # 最佳姻缘年：分数最高且达阈值者（取前3）；无达标则取最高2年
    ranked = sorted(yearly, key=lambda y: y["score"], reverse=True)
    best = [y["year"] for y in ranked if y["score"] >= BEST_THRESHOLD][:3]
    if not best:
        best = [y["year"] for y in ranked[:2]]

    # 规则兜底文案
    natal_reading = _rule_natal_reading(day_master_name, is_male, spouse, natal)
    summary = _rule_summary(best)
    advice = _rule_advice(spouse, natal)
    year_comments = _rule_year_comments(yearly, best)

    natal["description"] = natal_reading

    return {
        "spouse_star": spouse["primary_name"],
        "spouse_palace": day_zhi,
        "natal_analysis": natal,
        "yearly_predictions": yearly,
        "best_years": best,
        "natal_reading": natal_reading,
        "summary": summary,
        "advice": advice,
        "year_comments": year_comments,
    }
