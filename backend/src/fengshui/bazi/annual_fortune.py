"""流年运势报告算法。

生成用户当年/未来十年的完整运势分析报告。
包含运势曲线、关键节点预警、化解建议。

对应 PRD 2.2 流年运势报告
"""

from datetime import date, datetime

from .ganzhi import (
    TIAN_GAN, DI_ZHI, GAN_WUXING, ZHI_WUXING,
    ZHI_LIU_HE, ZHI_LIU_CHONG, ZHI_XIANG_XING, ZHI_XIANG_HAI,
    ZHI_SAN_HE, JIA_ZI_60, year_ganzhi, month_gan, MONTH_ZHI,
    get_nayin, GAN_HE,
)
from .wuxing import SHENG, KE, relation, count_wuxing


# 犯太岁类型
TAISUI_TYPES = {
    "值太岁": "本命年，运势波动大，宜谨慎行事",
    "冲太岁": "冲动变化，防意外破财、搬迁",
    "刑太岁": "刑伤是非，防官非口舌、健康受损",
    "害太岁": "暗害小人，防背后暗算、合作破裂",
    "破太岁": "破耗损失，防破财、感情破裂",
}

# 地支相破
ZHI_XIANG_PO = [("子", "酉"), ("丑", "辰"), ("寅", "亥"), ("卯", "午"), ("巳", "申"), ("未", "戌")]


def annual_fortune(bazi_result: dict, target_year: int | None = None) -> dict:
    """流年运势报告主函数。

    Args:
        bazi_result: BaZiEngine.calculate() 的完整输出
        target_year: 目标年份，默认当年

    Returns:
        完整流年运势报告
    """
    if target_year is None:
        target_year = date.today().year

    # 流年干支
    liunian_gz = year_ganzhi(target_year)
    liunian_gan = liunian_gz[0]
    liunian_zhi = liunian_gz[1]

    day_master = bazi_result["day_master"]
    day_master_element = bazi_result["day_master_element"]
    four_pillars = bazi_result["four_pillars"]
    day_zhi = four_pillars["day"][1]
    year_zhi = four_pillars["year"][1]

    # 1. 年度基调（流年干支与八字生克）
    base_tone, base_score = _calc_annual_base(
        day_master, day_master_element, liunian_gan, liunian_zhi
    )

    # 2. 犯太岁判定
    taisui_info = _check_taisui(year_zhi, day_zhi, liunian_zhi)

    # 3. 逐月评分
    monthly_scores = _calc_monthly_scores(
        bazi_result, target_year, liunian_gan, base_score
    )

    # 4. 大运修正
    dayun_info = _get_current_dayun_info(bazi_result, target_year)

    # 5. 综合年度评分
    year_score = _calc_year_score(base_score, taisui_info, dayun_info)

    # 6. 关键词
    keywords = _generate_keywords(year_score, base_tone, taisui_info)

    # 7. 预警列表
    warnings = _generate_warnings(taisui_info, monthly_scores, liunian_gz)

    # 8. 化解建议
    remedies = _generate_remedies(taisui_info, day_master_element, bazi_result)

    # 9. 十年大运走势
    decade_trend = _calc_decade_trend(bazi_result, target_year)

    return {
        "year": target_year,
        "liunian_ganzhi": liunian_gz,
        "year_score": year_score,
        "base_tone": base_tone,
        "keywords": keywords,
        "monthly_scores": monthly_scores,
        "taisui": taisui_info,
        "dayun_info": dayun_info,
        "warnings": warnings,
        "remedies": remedies,
        "decade_trend": decade_trend,
    }


def _calc_annual_base(
    day_master: str, day_master_element: str,
    liunian_gan: str, liunian_zhi: str
) -> tuple[str, int]:
    """流年干支与八字生克 → 年度基调。"""
    ln_gan_xing = GAN_WUXING.get(liunian_gan, "土")
    ln_zhi_xing = ZHI_WUXING.get(liunian_zhi, "土")

    # 天干关系
    gan_rel = relation(ln_gan_xing, day_master_element)
    # 地支关系
    zhi_rel = relation(ln_zhi_xing, day_master_element)

    # 基础分
    rel_scores = {"生": 75, "同": 70, "被生": 60, "被克": 65, "克": 40}
    gan_score = rel_scores.get(gan_rel, 55)
    zhi_score = rel_scores.get(zhi_rel, 55)

    base_score = int(gan_score * 0.6 + zhi_score * 0.4)

    # 年度基调描述
    if gan_rel == "生" and zhi_rel == "生":
        tone = "印星护身，贵人运旺"
    elif gan_rel == "克" or zhi_rel == "克":
        tone = "官杀临身，压力与机遇并存"
    elif gan_rel == "被克" or zhi_rel == "被克":
        tone = "财星当头，求财有道"
    elif gan_rel == "被生" or zhi_rel == "被生":
        tone = "食伤泄秀，才华施展"
    elif gan_rel == "同" or zhi_rel == "同":
        tone = "比劫帮身，合作共进"
    else:
        tone = "平稳过渡，守成为宜"

    return tone, base_score


def _check_taisui(year_zhi: str, day_zhi: str, liunian_zhi: str) -> dict:
    """犯太岁判定。"""
    result = {
        "is_fan": False,
        "types": [],
        "descriptions": [],
    }

    # 值太岁（本命年）：年支 = 流年支
    if year_zhi == liunian_zhi:
        result["types"].append("值太岁")
        result["descriptions"].append(TAISUI_TYPES["值太岁"])

    # 冲太岁：年支与流年支六冲
    if _pair_in(year_zhi, liunian_zhi, ZHI_LIU_CHONG):
        result["types"].append("冲太岁")
        result["descriptions"].append(TAISUI_TYPES["冲太岁"])

    # 刑太岁：年支与流年支相刑
    if _pair_in(year_zhi, liunian_zhi, ZHI_XIANG_XING):
        result["types"].append("刑太岁")
        result["descriptions"].append(TAISUI_TYPES["刑太岁"])

    # 害太岁：年支与流年支相害
    if _pair_in(year_zhi, liunian_zhi, ZHI_XIANG_HAI):
        result["types"].append("害太岁")
        result["descriptions"].append(TAISUI_TYPES["害太岁"])

    # 破太岁：年支与流年支相破
    if _pair_in(year_zhi, liunian_zhi, ZHI_XIANG_PO):
        result["types"].append("破太岁")
        result["descriptions"].append(TAISUI_TYPES["破太岁"])

    # 日支冲太岁（日柱天克地冲）
    if _pair_in(day_zhi, liunian_zhi, ZHI_LIU_CHONG):
        if "冲太岁" not in result["types"]:
            result["types"].append("冲太岁")
            result["descriptions"].append("日支冲太岁，感情婚姻需留意")

    result["is_fan"] = len(result["types"]) > 0
    return result


def _calc_monthly_scores(
    bazi_result: dict, year: int, liunian_gan: str, base_score: int
) -> list[dict]:
    """逐月干支与八字作用 → 月度评分。"""
    day_master = bazi_result["day_master"]
    dm_element = bazi_result["day_master_element"]
    four_pillars = bazi_result["four_pillars"]
    day_zhi = four_pillars["day"][1]

    monthly = []
    month_names = ["正月", "二月", "三月", "四月", "五月", "六月",
                   "七月", "八月", "九月", "十月", "冬月", "腊月"]

    for i, month_zhi in enumerate(MONTH_ZHI):
        # 月干 = 五虎遁
        m_gan = month_gan(liunian_gan, month_zhi)
        m_gz = m_gan + month_zhi

        # 月干与日主关系
        m_gan_xing = GAN_WUXING.get(m_gan, "土")
        gan_rel = relation(m_gan_xing, dm_element)
        rel_scores = {"生": 12, "同": 8, "被生": 0, "被克": 5, "克": -12}
        gan_mod = rel_scores.get(gan_rel, 0)

        # 月支与日支关系
        zhi_mod = 0
        if _pair_in(month_zhi, day_zhi, ZHI_LIU_HE):
            zhi_mod += 10
        elif _pair_in(month_zhi, day_zhi, ZHI_LIU_CHONG):
            zhi_mod -= 15
        elif _pair_in(month_zhi, day_zhi, ZHI_XIANG_HAI):
            zhi_mod -= 8
        elif _pair_in(month_zhi, day_zhi, ZHI_XIANG_XING):
            zhi_mod -= 6

        month_score = max(0, min(100, base_score + gan_mod + zhi_mod))

        # 月度关键词
        if month_score >= 75:
            keyword = "大吉"
        elif month_score >= 60:
            keyword = "中吉"
        elif month_score >= 45:
            keyword = "平稳"
        elif month_score >= 30:
            keyword = "小凶"
        else:
            keyword = "大凶"

        monthly.append({
            "month": i + 1,
            "month_name": month_names[i],
            "ganzhi": m_gz,
            "score": month_score,
            "keyword": keyword,
        })

    return monthly


def _get_current_dayun_info(bazi_result: dict, target_year: int) -> dict:
    """获取当前大运信息。"""
    dayun_list = bazi_result.get("dayun", [])
    solar_time = bazi_result.get("solar_time", "")

    if not dayun_list or not solar_time:
        return {"ganzhi": "", "age_range": "", "element": "", "relation": ""}

    try:
        birth_year = int(solar_time[:4])
        current_age = target_year - birth_year
    except (ValueError, IndexError):
        return {"ganzhi": "", "age_range": "", "element": "", "relation": ""}

    for dy in dayun_list:
        age_start = dy.get("age", 0)
        if age_start <= current_age < age_start + 10:
            dy_gz = dy.get("ganzhi", "")
            dy_gan_xing = GAN_WUXING.get(dy_gz[0], "") if dy_gz else ""
            dm_element = bazi_result.get("day_master_element", "")
            rel = relation(dy_gan_xing, dm_element) if dy_gan_xing and dm_element else ""
            return {
                "ganzhi": dy_gz,
                "age_range": dy.get("age_range", ""),
                "element": dy_gan_xing,
                "relation": rel,
            }

    return {"ganzhi": "", "age_range": "", "element": "", "relation": ""}


def _calc_year_score(base_score: int, taisui_info: dict, dayun_info: dict) -> int:
    """综合年度评分。"""
    score = base_score

    # 犯太岁减分
    if taisui_info["is_fan"]:
        taisui_count = len(taisui_info["types"])
        score -= taisui_count * 8

    # 大运修正
    dayun_rel = dayun_info.get("relation", "")
    dayun_mods = {"生": 10, "同": 5, "被生": -3, "被克": 5, "克": -10}
    score += dayun_mods.get(dayun_rel, 0)

    return max(0, min(100, score))


def _generate_keywords(year_score: int, base_tone: str, taisui_info: dict) -> list[str]:
    """生成年度关键词。"""
    keywords = []

    if year_score >= 75:
        keywords.extend(["机遇", "进取", "收获"])
    elif year_score >= 60:
        keywords.extend(["稳健", "发展", "积累"])
    elif year_score >= 45:
        keywords.extend(["守成", "谨慎", "调整"])
    else:
        keywords.extend(["蛰伏", "化解", "等待"])

    if taisui_info["is_fan"]:
        keywords.append("犯太岁")

    # 从基调中提取
    if "贵人" in base_tone:
        keywords.append("贵人")
    if "财" in base_tone:
        keywords.append("财运")
    if "压力" in base_tone:
        keywords.append("压力")

    return keywords[:5]


def _generate_warnings(taisui_info: dict, monthly_scores: list[dict], liunian_gz: str) -> list[dict]:
    """生成预警列表。"""
    warnings = []

    # 犯太岁预警
    if taisui_info["is_fan"]:
        for t, d in zip(taisui_info["types"], taisui_info["descriptions"]):
            warnings.append({
                "type": t,
                "level": "高" if t in ("冲太岁", "值太岁") else "中",
                "description": d,
            })

    # 月度低分预警
    for m in monthly_scores:
        if m["score"] < 35:
            warnings.append({
                "type": "月度预警",
                "level": "中",
                "description": f"{m['month_name']}({m['ganzhi']})运势低迷，宜谨慎",
                "month": m["month"],
            })

    return warnings


def _generate_remedies(taisui_info: dict, day_master_element: str, bazi_result: dict) -> list[str]:
    """生成化解建议。"""
    remedies = []

    # 犯太岁化解
    if taisui_info["is_fan"]:
        remedies.append("年初拜太岁，年末谢太岁")
        remedies.append("佩戴本命佛或相合生肖饰品")
        if "冲太岁" in taisui_info["types"]:
            remedies.append("冲太岁年份宜主动求变，以动化冲")

    # 五行化解
    favorable = bazi_result.get("favorable_elements", [])
    if favorable:
        favor_element = favorable[0]
        color_map = {"金": "白", "木": "绿", "水": "黑/蓝", "火": "红/紫", "土": "黄/棕"}
        direction_map = {"金": "西", "木": "东", "水": "北", "火": "南", "土": "中"}
        remedies.append(f"多使用{color_map.get(favor_element, '')}色系增强运势")
        remedies.append(f"吉方位：{direction_map.get(favor_element, '')}方")

    if not remedies:
        remedies.append("保持积极心态，顺势而为")

    return remedies


def _calc_decade_trend(bazi_result: dict, start_year: int) -> list[dict]:
    """十年大运走势。"""
    trend = []
    day_master_element = bazi_result.get("day_master_element", "")

    for i in range(10):
        year = start_year + i
        gz = year_ganzhi(year)
        gan_xing = GAN_WUXING.get(gz[0], "土")
        rel = relation(gan_xing, day_master_element)

        rel_scores = {"生": 80, "同": 72, "被生": 60, "被克": 68, "克": 45}
        score = rel_scores.get(rel, 55)

        trend.append({
            "year": year,
            "ganzhi": gz,
            "score": score,
            "element": gan_xing,
        })

    return trend


# === 辅助函数 ===

def _pair_in(a: str, b: str, pairs: list[tuple]) -> bool:
    """判断 (a,b) 或 (b,a) 是否在配对列表中。"""
    for x, y in pairs:
        if (a == x and b == y) or (a == y and b == x):
            return True
    return False
