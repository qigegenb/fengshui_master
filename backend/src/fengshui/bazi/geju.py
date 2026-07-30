"""八字格局判定。

判定八字格局类型：正官格、七杀格、食神格、伤官格、正财格、偏财格、正印格、偏印格等。

对应 PRD 2.8 年度详批报告
"""

from .ganzhi import GAN_WUXING, GAN_YIN_YANG
from .wuxing import SHENG, KE, relation, count_wuxing, ZHI_CANG_GAN
from .shishen import ten_god


# 八格名称
GE_NAMES = {
    "正官": "正官格",
    "七杀": "七杀格",
    "正财": "正财格",
    "偏财": "偏财格",
    "正印": "正印格",
    "偏印": "偏印格",
    "食神": "食神格",
    "伤官": "伤官格",
}

# 格局特征描述
GE_DESCRIPTIONS = {
    "正官格": {
        "nature": "为人正直，重视名誉，遵守规则，有领导才能",
        "career": "适合公职、管理、法律等需要权威和规范的行业",
        "wealth": "财运稳定，适合正当职业收入，不宜投机",
        "marriage": "男命主妻贤，女命主夫贵，婚姻较稳定",
        "health": "注意肝胆、神经系统，防压力过大",
    },
    "七杀格": {
        "nature": "性格刚强，有魄力，敢于冒险，有英雄气概",
        "career": "适合军警、外科医生、运动员等需要魄力的行业",
        "wealth": "财运起伏大，有暴富机会，也有破财风险",
        "marriage": "感情波折较多，需要修身养性",
        "health": "注意意外伤害，防肝胆疾病",
    },
    "正财格": {
        "nature": "为人勤俭，务实稳重，重视物质，有理财能力",
        "career": "适合金融、会计、商业等与钱财打交道的行业",
        "wealth": "财运较好，善于理财，但需防过于吝啬",
        "marriage": "男命主妻贤惠持家，女命主夫务实可靠",
        "health": "注意脾胃消化系统",
    },
    "偏财格": {
        "nature": "为人慷慨，善于交际，有商业头脑，喜欢冒险",
        "career": "适合投资、贸易、销售等需要人脉的行业",
        "wealth": "财运好，有意外之财，但花钱也大方",
        "marriage": "感情丰富，异性缘好，需防多情",
        "health": "注意肝胆、呼吸系统",
    },
    "正印格": {
        "nature": "为人仁慈，好学上进，有文化修养，重精神追求",
        "career": "适合教育、文化、学术、宗教等需要学识的行业",
        "wealth": "财运一般，不重钱财，重精神满足",
        "marriage": "婚姻较稳定，配偶有文化修养",
        "health": "注意脾胃，防思虑过度",
    },
    "偏印格": {
        "nature": "为人聪慧，思维独特，有艺术天赋，但性格孤僻",
        "career": "适合艺术、设计、玄学、技术研发等需要创意的行业",
        "wealth": "财运不稳定，有偏财运，但不宜守财",
        "marriage": "感情较淡薄，婚姻可能有波折",
        "health": "注意精神健康，防抑郁",
    },
    "食神格": {
        "nature": "为人温和，乐观豁达，有口福，有艺术才华",
        "career": "适合餐饮、娱乐、艺术、教育等需要表达的行业",
        "wealth": "财运不错，有口福，生活安逸",
        "marriage": "婚姻和谐，配偶温柔体贴",
        "health": "注意消化系统，防肥胖",
    },
    "伤官格": {
        "nature": "为人聪明，才华横溢，但性格叛逆，不服管束",
        "career": "适合自由职业、艺术创作、技术研发等需要创新的行业",
        "wealth": "财运起伏大，有才华变现能力，但不宜守旧",
        "marriage": "感情波折，女命尤甚，需要修身养性",
        "health": "注意肝胆、神经系统",
    },
}

# 特殊格局
SPECIAL_GE = {
    "从强格": "日主极旺，无克泄耗，顺其旺势",
    "从弱格": "日主极弱，无生扶，顺其弱势",
    "从财格": "日主弱，财星极旺，从财而论",
    "从官格": "日主弱，官杀极旺，从官而论",
    "从儿格": "日主弱，食伤极旺，从儿而论",
    "化气格": "日干与月干或时干相合，化气成功",
    "建禄格": "月令为日主之禄",
    "羊刃格": "月令为日主之刃",
}


def determine_geju(bazi_result: dict) -> dict:
    """判定八字格局。

    Args:
        bazi_result: BaZiEngine.calculate() 的完整输出

    Returns:
        格局分析结果
    """
    day_master = bazi_result["day_master"]
    day_master_element = bazi_result["day_master_element"]
    four_pillars = bazi_result["four_pillars"]
    strength = bazi_result.get("strength", "中和")
    wuxing_count = bazi_result.get("wuxing_count", {})

    # 月支藏干
    month_zhi = four_pillars["month"][1]
    month_cang = ZHI_CANG_GAN.get(month_zhi, [])

    # 取月令本气十神定格
    ge_name = ""
    ge_type = ""

    if month_cang:
        ben_qi = month_cang[0]  # 本气
        shishen = ten_god(day_master, ben_qi)

        # 比肩、劫财不入正格，看建禄/羊刃
        if shishen in ("比肩", "劫财"):
            ge_name, ge_type = _check_jianlu_yangren(day_master, month_zhi)
        else:
            ge_name = GE_NAMES.get(shishen, "")
            ge_type = shishen

    # 如果月令无法定格，看天干透出的十神
    if not ge_name:
        ge_name, ge_type = _check_tougan(day_master, four_pillars)

    # 检查特殊格局
    special = _check_special_geju(bazi_result)

    # 获取格局描述
    ge_desc = GE_DESCRIPTIONS.get(ge_name, {})

    # 用神分析
    yongshen = _analyze_yongshen(bazi_result, ge_type)

    # 格局高低
    ge_level = _assess_geju_level(bazi_result, ge_type, yongshen)

    return {
        "ge_name": ge_name if ge_name else "普通格局",
        "ge_type": ge_type,
        "description": ge_desc,
        "special_ge": special,
        "yongshen": yongshen,
        "ge_level": ge_level,
        "month_ling": month_zhi,
        "month_cang": month_cang,
    }


def _check_jianlu_yangren(day_master: str, month_zhi: str) -> tuple[str, str]:
    """检查建禄格/羊刃格。"""
    from .wuxing import chang_sheng

    dm_xing = GAN_WUXING.get(day_master, "土")
    dm_yy = GAN_YIN_YANG.get(day_master, "阳")

    # 十二长生状态
    cs = chang_sheng(dm_xing, month_zhi, forward=(dm_yy == "阳"))

    if cs == "临官":
        return "建禄格", "比肩"
    elif cs == "帝旺":
        return "羊刃格", "劫财"
    else:
        return "", ""


def _check_tougan(day_master: str, four_pillars: dict) -> tuple[str, str]:
    """检查天干透出的十神。"""
    # 检查年干、月干、时干
    for key in ["year", "month", "hour"]:
        pillar = four_pillars.get(key, "")
        if len(pillar) >= 1:
            gan = pillar[0]
            shishen = ten_god(day_master, gan)
            if shishen not in ("比肩", "劫财"):
                ge_name = GE_NAMES.get(shishen, "")
                if ge_name:
                    return ge_name, shishen

    return "", ""


def _check_special_geju(bazi_result: dict) -> dict | None:
    """检查特殊格局。"""
    strength = bazi_result.get("strength", "中和")
    wuxing_count = bazi_result.get("wuxing_count", {})
    day_master_element = bazi_result.get("day_master_element", "")
    favorable = bazi_result.get("favorable_elements", [])

    # 从强格：日主极旺
    if strength == "偏旺":
        dm_count = wuxing_count.get(day_master_element, 0)
        total = sum(wuxing_count.values())
        if total > 0 and dm_count / total > 0.5:
            return {
                "name": "从强格",
                "description": SPECIAL_GE["从强格"],
            }

    # 从弱格：日主极弱
    if strength == "偏弱":
        dm_count = wuxing_count.get(day_master_element, 0)
        total = sum(wuxing_count.values())
        if total > 0 and dm_count / total < 0.15:
            # 判断从什么
            max_wx = max(wuxing_count.items(), key=lambda x: x[1])
            if max_wx[0] == KE.get(day_master_element, ""):
                return {"name": "从官格", "description": SPECIAL_GE["从官格"]}
            elif max_wx[0] == SHENG.get(day_master_element, ""):
                return {"name": "从财格", "description": SPECIAL_GE["从财格"]}
            else:
                return {"name": "从弱格", "description": SPECIAL_GE["从弱格"]}

    return None


def _analyze_yongshen(bazi_result: dict, ge_type: str) -> dict:
    """分析用神/忌神。"""
    day_master_element = bazi_result.get("day_master_element", "")
    strength = bazi_result.get("strength", "中和")
    favorable = bazi_result.get("favorable_elements", [])

    # 用神
    yongshen = favorable[0] if favorable else day_master_element

    # 忌神
    if strength == "偏旺":
        # 旺则忌同类和生我
        jishen = day_master_element
    elif strength == "偏弱":
        # 弱则忌克我
        jishen = next((k for k, v in KE.items() if v == day_master_element), "")
    else:
        jishen = ""

    # 喜神（生用神的五行）
    xishen = next((k for k, v in SHENG.items() if v == yongshen), "")

    # 仇神（克用神的五行）
    choushen = next((k for k, v in KE.items() if v == yongshen), "")

    # 闲神
    all_wx = ["金", "木", "水", "火", "土"]
    used = {yongshen, jishen, xishen, choushen}
    xianshen = [wx for wx in all_wx if wx not in used]

    return {
        "yongshen": yongshen,
        "jishen": jishen,
        "xishen": xishen,
        "choushen": choushen,
        "xianshen": xianshen[0] if xianshen else "",
        "analysis": _yongshen_analysis(yongshen, jishen, strength),
    }


def _yongshen_analysis(yongshen: str, jishen: str, strength: str) -> str:
    """用神分析说明。"""
    if strength == "偏旺":
        return f"日主偏旺，喜{yongshen}来平衡，忌{jishen}再助身"
    elif strength == "偏弱":
        return f"日主偏弱，喜{yongshen}来生扶，忌{jishen}来克伐"
    else:
        return f"日主中和，喜{yongshen}来调候"


def _assess_geju_level(bazi_result: dict, ge_type: str, yongshen: dict) -> dict:
    """评估格局高低。"""
    score = 60  # 基础分

    # 用神有力加分
    if yongshen.get("yongshen"):
        score += 10

    # 忌神受制加分
    if yongshen.get("jishen"):
        score += 5

    # 日主旺衰适中加分
    strength = bazi_result.get("strength", "中和")
    if strength == "中和":
        score += 10

    # 特殊格局加分
    # （简化处理）

    if score >= 80:
        level = "上等格局"
        desc = "格局清纯，用神有力，一生顺遂"
    elif score >= 65:
        level = "中上格局"
        desc = "格局较好，用神得用，可有成就"
    elif score >= 50:
        level = "中等格局"
        desc = "格局一般，需努力经营，可有收获"
    else:
        level = "中下格局"
        desc = "格局欠佳，需多积德行善，改善运势"

    return {
        "score": score,
        "level": level,
        "description": desc,
    }
