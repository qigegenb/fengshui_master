"""十神推导。

对应知识库: bazi/03_十神.md
规则编号: BAZHI-SS-001 ~ BAZHI-SS-014
"""

from .ganzhi import TIAN_GAN, GAN_YIN_YANG, GAN_WUXING
from .wuxing import SHENG, KE


# BAZHI-SS-001~002: 十神推导规则
# 以日干为主 (我), 其他天干为客
# 同我(同五行同阴阳) = 比肩
# 异我(同五行异阴阳) = 劫财
# 我生(同阴阳) = 食神
# 我生(异阴阳) = 伤官
# 我克(同阴阳) = 正财
# 我克(异阴阳) = 偏财
# 克我(同阴阳) = 七杀
# 克我(异阴阳) = 正官
# 生我(同阴阳) = 偏印
# 生我(异阴阳) = 正印


def ten_god(day_gan: str, other_gan: str) -> str:
    """BAZHI-SS-002: 推导十神。

    Args:
        day_gan: 日干 (天干)
        other_gan: 要推导的天干
    Returns: 十神名称
    """
    if day_gan == other_gan:
        return "比肩"

    day_xing = GAN_WUXING[day_gan]
    other_xing = GAN_WUXING[other_gan]
    day_yy = GAN_YIN_YANG[day_gan]  # 阳干/阴干
    other_yy = GAN_YIN_YANG[other_gan]
    same_yy = (day_yy == other_yy)

    if day_xing == other_xing:
        # 同五行
        return "比肩" if same_yy else "劫财"
    elif SHENG.get(day_xing) == other_xing:
        # 我生
        return "食神" if same_yy else "伤官"
    elif KE.get(day_xing) == other_xing:
        # 我克
        return "偏财" if same_yy else "正财"
    elif KE.get(other_xing) == day_xing:
        # 克我
        return "七杀" if same_yy else "正官"
    elif SHENG.get(other_xing) == day_xing:
        # 生我
        return "偏印" if same_yy else "正印"
    return ""


# BAZHI-SS-003: 十神速查表 (10日干 × 10天干)
TEN_GOD_TABLE: dict[str, dict[str, str]] = {}
for dg in TIAN_GAN:
    TEN_GOD_TABLE[dg] = {}
    for og in TIAN_GAN:
        TEN_GOD_TABLE[dg][og] = ten_god(dg, og)


def ten_gods_for_pillars(day_gan: str, pillars: dict[str, str]) -> dict[str, str]:
    """推导四柱各干对应的十神。

    Args:
        day_gan: 日干
        pillars: {"year": "庚午", "month": "辛巳", "day": "壬寅", "hour": "丁未"}
    Returns: {"year_gan": "偏印", "year_zhi_cang": [...], ...}
    """
    from .wuxing import ZHI_CANG_GAN

    result = {}
    for key, gz in pillars.items():
        if len(gz) < 2:
            continue
        gan, zhi = gz[0], gz[1]
        result[f"{key}_gan"] = ten_god(day_gan, gan)
        # 地支藏干十神
        cang_gans = ZHI_CANG_GAN.get(zhi, [])
        result[f"{key}_zhi_cang"] = [
            {"gan": cg, "ten_god": ten_god(day_gan, cg)} for cg in cang_gans
        ]
    return result


# BAZHI-SS-004~013: 各十神性情吉凶
TEN_GOD_NATURE = {
    "比肩": {"nature": "稳健、自我、独立", "auspicious": "助身、任财、分担", "inauspicious": "固执、争夺、克父"},
    "劫财": {"nature": "争斗、破耗、合作", "auspicious": "助身、制官", "inauspicious": "破财、克妻、口舌"},
    "食神": {"nature": "温和、福寿、才艺", "auspicious": "生财、制杀、长寿", "inauspicious": "懒散、泄身"},
    "伤官": {"nature": "聪明、叛逆、才华", "auspicious": "生财、聪明", "inauspicious": "克官、是非、傲慢"},
    "偏财": {"nature": "慷慨、投机、偏门", "auspicious": "意外之财、经商", "inauspicious": "不聚财、风流"},
    "正财": {"nature": "勤恳、务实、节俭", "auspicious": "稳定收入、贤妻", "inauspicious": "保守、缺乏魄力"},
    "七杀": {"nature": "权威、果决、压力", "auspicious": "掌权、威严", "inauspicious": "灾祸、压力、疾病"},
    "正官": {"nature": "正直、守规、贵气", "auspicious": "名誉、地位", "inauspicious": "保守、受制"},
    "偏印": {"nature": "孤僻、聪慧、偏门", "auspicious": "学术、玄学、技艺", "inauspicious": "孤僻、消极"},
    "正印": {"nature": "仁慈、学业、庇护", "auspicious": "学业、贵人", "inauspicious": "依赖、懒散"},
}


def get_shishen_info(tg_name: str) -> dict:
    """获取十神的性情吉凶信息。"""
    return TEN_GOD_NATURE.get(tg_name, {})


# BAZHI-SS-014: 十神坐支关系
# 天干坐地支, 看地支藏干与天干的生克关系
def shishen_sits_on(day_gan: str, gan: str, zhi: str) -> str:
    """十神坐支: 天干坐于地支之上, 判断关系。

    Returns: 描述如"食神坐长生"、"伤官坐禄" 等
    """
    from .wuxing import chang_sheng, ZHI_CANG_GAN
    from .ganzhi import GAN_WUXING

    gan_xing = GAN_WUXING[gan]
    # 看地支对天干的关系 (本气藏干)
    cang = ZHI_CANG_GAN.get(zhi, [])
    if not cang:
        return f"坐空"
    ben_qi = cang[0]
    rel = ""
    ben_xing = GAN_WUXING.get(ben_qi, "土")
    if ben_xing == gan_xing:
        rel = "坐禄"
    elif SHENG.get(ben_xing) == gan_xing:
        rel = "坐生"
    elif SHENG.get(gan_xing) == ben_xing:
        rel = "坐泄"
    elif KE.get(gan_xing) == ben_xing:
        rel = "坐克"
    elif KE.get(ben_xing) == gan_xing:
        rel = "坐杀"

    # 十二长生
    cs = chang_sheng(gan_xing, zhi, forward=(GAN_YIN_YANG[gan] == "阳"))
    tg = ten_god(day_gan, gan)
    return f"{tg}坐{zhi}({cs}{rel})"
