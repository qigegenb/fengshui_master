"""每日运势算法。

基于用户八字命盘与当日干支，生成个性化每日运势报告。
涵盖事业、财运、感情、健康四个维度。

对应 PRD 2.1 每日运势推送
"""

from datetime import date, datetime

from .ganzhi import (
    TIAN_GAN, DI_ZHI, GAN_WUXING, ZHI_WUXING,
    ZHI_LIU_HE, ZHI_LIU_CHONG, ZHI_XIANG_XING, ZHI_XIANG_HAI,
    ZHI_SAN_HE, day_ganzhi, GAN_HE,
)
from .wuxing import SHENG, KE, relation, count_wuxing


# 宜忌事项库
YI_ITEMS = [
    "签约", "出行", "求职", "会友", "学习", "谈判", "开业",
    "搬家", "装修", "祈福", "嫁娶", "纳财", "安床", "赴任",
]
JI_ITEMS = [
    "动土", "争吵", "远行", "投资", "借贷", "诉讼", "破土",
    "安葬", "开仓", "入宅", "上梁", "造桥", "筑堤", "行丧",
]

# 幸运色对应五行
LUCKY_COLORS = {
    "金": "白色", "木": "绿色", "水": "黑色",
    "火": "红色", "土": "黄色",
}

# 贵人方位对应五行
NOBLEMAN_DIRECTIONS = {
    "金": "西方", "木": "东方", "水": "北方",
    "火": "南方", "土": "中宫",
}


def daily_fortune(bazi_result: dict, target_date: date | None = None) -> dict:
    """计算每日运势。

    Args:
        bazi_result: BaZiEngine.calculate() 的完整输出
        target_date: 目标日期，默认今天

    Returns:
        完整每日运势报告
    """
    if target_date is None:
        target_date = date.today()

    # 获取当日干支
    day_gz = day_ganzhi(target_date.year, target_date.month, target_date.day)
    day_gan = day_gz[0]
    day_zhi = day_gz[1]

    # 用户日主
    day_master = bazi_result["day_master"]
    day_master_element = bazi_result["day_master_element"]
    four_pillars = bazi_result["four_pillars"]

    # 1. 基础吉凶分 (日干与日主生克关系)
    base = _base_score(day_master, day_gan)

    # 2. 地支刑冲合害加减分
    zhi_mod = _zhi_modifiers(day_zhi, four_pillars)

    # 3. 大运/流年修正系数
    dayun_mod = _dayun_modifier(bazi_result, target_date)

    # 4. 综合评分
    raw_score = (base + zhi_mod) * dayun_mod
    score = max(0, min(100, int(raw_score)))

    # 5. 四维评分
    dimensions = _four_dimensions(score, day_gan, day_zhi, day_master_element)

    # 6. 宜忌列表
    yi, ji = _yi_ji_list(score, day_gz)

    # 7. 幸运色、数字、贵人方位
    lucky_element = _get_lucky_element(day_master_element, bazi_result.get("favorable_elements", []))
    lucky_color = LUCKY_COLORS.get(lucky_element, "白色")
    lucky_number = _get_lucky_number(lucky_element)
    nobleman_dir = NOBLEMAN_DIRECTIONS.get(lucky_element, "东方")

    return {
        "date": target_date.strftime("%Y-%m-%d"),
        "day_ganzhi": day_gz,
        "score": score,
        "dimensions": dimensions,
        "yi": yi,
        "ji": ji,
        "lucky_color": lucky_color,
        "lucky_number": lucky_number,
        "nobleman_direction": nobleman_dir,
        "summary": _generate_summary(score, dimensions),
    }


def _base_score(day_master: str, day_gan: str) -> int:
    """日干与用户日主生克关系 → 基础吉凶分。

    生我(印) → 吉, 同我(比劫) → 中吉, 我生(食伤) → 中平,
    我克(财) → 中吉, 克我(官杀) → 凶
    """
    dm_xing = GAN_WUXING.get(day_master, "土")
    dg_xing = GAN_WUXING.get(day_gan, "土")

    rel = relation(dg_xing, dm_xing)  # 日干对日主的关系

    score_map = {
        "生": 75,    # 日干生日主 → 印星护身，大吉
        "同": 70,    # 同类 → 比劫助力，中吉
        "被生": 60,  # 日主生日干 → 食伤泄秀，中平
        "克": 40,    # 日干克日主 → 官杀压身，偏凶
        "被克": 65,  # 日主克日干 → 财星可得，中吉
    }
    return score_map.get(rel, 55)


def _zhi_modifiers(day_zhi: str, four_pillars: dict) -> int:
    """日支与用户四柱地支刑冲合害 → 加减分。"""
    modifier = 0
    user_zhis = []
    for key in ("year", "month", "day", "hour"):
        pillar = four_pillars.get(key, "")
        if len(pillar) >= 2:
            user_zhis.append(pillar[1])

    for uz in user_zhis:
        # 六合 +8
        if _pair_in(day_zhi, uz, ZHI_LIU_HE):
            modifier += 8
        # 三合 +5 (需要三字齐全，这里简化为两字在三合局中)
        if _in_san_he(day_zhi, uz):
            modifier += 5
        # 六冲 -12
        if _pair_in(day_zhi, uz, ZHI_LIU_CHONG):
            modifier -= 12
        # 相刑 -8
        if _pair_in_directed(day_zhi, uz, ZHI_XIANG_XING):
            modifier -= 8
        # 相害 -6
        if _pair_in(day_zhi, uz, ZHI_XIANG_HAI):
            modifier -= 6

    return max(-30, min(30, modifier))


def _dayun_modifier(bazi_result: dict, target_date: date) -> float:
    """当日是否在用户大运/流年吉运区间 → 修正系数。"""
    dayun_list = bazi_result.get("dayun", [])
    if not dayun_list:
        return 1.0

    # 计算用户当前年龄（简化：用当前年 - 出生年）
    # 从 bazi_result 中推断出生年
    solar_time = bazi_result.get("solar_time", "")
    if solar_time:
        try:
            birth_year = int(solar_time[:4])
            current_age = target_date.year - birth_year
        except (ValueError, IndexError):
            return 1.0
    else:
        return 1.0

    # 找当前大运
    current_dayun = None
    for dy in dayun_list:
        age_start = dy.get("age", 0)
        if age_start <= current_age < age_start + 10:
            current_dayun = dy
            break

    if not current_dayun:
        return 1.0

    # 大运干支与日主的关系
    dy_gz = current_dayun.get("ganzhi", "")
    if len(dy_gz) < 2:
        return 1.0

    day_master = bazi_result.get("day_master", "")
    dm_xing = GAN_WUXING.get(day_master, "土")
    dy_gan_xing = GAN_WUXING.get(dy_gz[0], "土")

    rel = relation(dy_gan_xing, dm_xing)

    # 大运生扶日主 → 加成; 克泄 → 减成
    modifier_map = {
        "生": 1.15,   # 大运生日主
        "同": 1.10,   # 大运同日主
        "被生": 0.95, # 日主生大运（泄）
        "克": 0.85,   # 大运克日主
        "被克": 1.05, # 日主克大运（财）
    }
    return modifier_map.get(rel, 1.0)


def _four_dimensions(base_score: int, day_gan: str, day_zhi: str, day_master_element: str) -> dict:
    """四维评分：事业、财运、感情、健康。"""
    dg_xing = GAN_WUXING.get(day_gan, "土")
    dz_xing = ZHI_WUXING.get(day_zhi, "土")

    # 事业：看官杀（克我者）力量
    career_rel = relation(dg_xing, day_master_element)
    career = _adjust_dimension(base_score, career_rel, "career")

    # 财运：看我克者（财星）
    wealth_rel = relation(day_master_element, dg_xing)
    wealth = _adjust_dimension(base_score, wealth_rel, "wealth")

    # 感情：看日支关系
    love_rel = relation(dz_xing, day_master_element)
    love = _adjust_dimension(base_score, love_rel, "love")

    # 健康：看整体平衡
    health = _adjust_dimension(base_score, "同", "health")

    return {
        "career": max(0, min(100, career)),
        "wealth": max(0, min(100, wealth)),
        "love": max(0, min(100, love)),
        "health": max(0, min(100, health)),
    }


def _adjust_dimension(base: int, rel: str, dim_type: str) -> int:
    """根据关系调整维度分数。"""
    adjustments = {
        "career": {"生": 10, "同": 5, "克": -10, "被克": 8, "被生": -5},
        "wealth": {"生": -5, "同": 5, "克": 10, "被克": -8, "被生": 8},
        "love": {"生": 10, "同": 8, "克": -8, "被克": -5, "被生": 5},
        "health": {"生": 8, "同": 10, "克": -10, "被克": -8, "被生": 5},
    }
    adj = adjustments.get(dim_type, {}).get(rel, 0)
    return base + adj


def _yi_ji_list(score: int, day_ganzhi: str) -> tuple[list[str], list[str]]:
    """根据评分和日干支生成宜忌列表。"""
    import hashlib

    # 用日干支做种子确保同一天结果一致
    seed = int(hashlib.md5(day_ganzhi.encode()).hexdigest()[:8], 16)

    if score >= 75:
        yi_count = 4
        ji_count = 1
    elif score >= 60:
        yi_count = 3
        ji_count = 2
    elif score >= 45:
        yi_count = 2
        ji_count = 3
    else:
        yi_count = 1
        ji_count = 4

    yi = [YI_ITEMS[(seed + i) % len(YI_ITEMS)] for i in range(yi_count)]
    ji = [JI_ITEMS[(seed + i + 5) % len(JI_ITEMS)] for i in range(ji_count)]

    # 去重
    yi = list(dict.fromkeys(yi))
    ji = list(dict.fromkeys(ji))

    return yi, ji


def _get_lucky_element(day_master_element: str, favorable_elements: list[str]) -> str:
    """获取幸运五行。"""
    if favorable_elements:
        return favorable_elements[0]
    # 默认用生日主的五行
    return SHENG.get(day_master_element, day_master_element)


def _get_lucky_number(element: str) -> int:
    """五行对应幸运数字。"""
    number_map = {"金": 4, "木": 3, "水": 1, "火": 2, "土": 5}
    return number_map.get(element, 5)


def _generate_summary(score: int, dimensions: dict) -> str:
    """生成运势简述。"""
    if score >= 80:
        level = "大吉"
        desc = "今日运势极佳，诸事顺遂，宜积极进取"
    elif score >= 65:
        level = "中吉"
        desc = "今日运势不错，适合处理重要事务"
    elif score >= 50:
        level = "小吉"
        desc = "今日运势平稳，按部就班为宜"
    elif score >= 35:
        level = "小凶"
        desc = "今日运势欠佳，宜谨慎行事"
    else:
        level = "大凶"
        desc = "今日运势低迷，宜静不宜动"

    # 找最强维度
    best_dim = max(dimensions, key=dimensions.get)
    dim_names = {"career": "事业", "wealth": "财运", "love": "感情", "health": "健康"}
    best_name = dim_names.get(best_dim, "综合")

    return f"【{level}】{desc}。{best_name}运最旺，可重点把握。"


# === 辅助函数 ===

def _pair_in(a: str, b: str, pairs: list[tuple]) -> bool:
    """判断 (a,b) 或 (b,a) 是否在配对列表中。"""
    for x, y in pairs:
        if (a == x and b == y) or (a == y and b == x):
            return True
    return False


def _pair_in_directed(a: str, b: str, pairs: list[tuple]) -> bool:
    """判断 (a,b) 是否在有序配对列表中（相刑有方向）。"""
    for x, y in pairs:
        if a == x and b == y:
            return True
    return False


def _in_san_he(a: str, b: str) -> bool:
    """判断两个地支是否在同一三合局中。"""
    for group in ZHI_SAN_HE:
        if a in group and b in group:
            return True
    return False
