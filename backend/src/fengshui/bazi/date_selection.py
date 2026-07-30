"""择日选吉算法。

根据用户命卦和事项类型，推荐未来 30 天内的吉日，并标注每日宜忌。

对应 PRD 2.5 择日选吉
"""

from datetime import date, timedelta

from .ganzhi import (
    TIAN_GAN, DI_ZHI, GAN_WUXING, ZHI_WUXING,
    ZHI_LIU_CHONG, ZHI_SHENGXIAO, day_ganzhi, JIA_ZI_60,
)
from .wuxing import SHENG, KE, relation


# 十二建星（建除满平定执破危成收开闭）
JIAN_XING_12 = ["建", "除", "满", "平", "定", "执", "破", "危", "成", "收", "开", "闭"]

# 建星吉凶
JIAN_XING_NATURE = {
    "建": {"auspicious": False, "desc": "建日，诸事不宜"},
    "除": {"auspicious": True, "desc": "除日，除旧布新，宜就医、扫除"},
    "满": {"auspicious": True, "desc": "满日，丰收圆满，宜祈福、嫁娶"},
    "平": {"auspicious": False, "desc": "平日，平平淡淡，诸事一般"},
    "定": {"auspicious": True, "desc": "定日，安定稳固，宜签约、入宅"},
    "执": {"auspicious": False, "desc": "执日，执持万物，宜建造，忌远行"},
    "破": {"auspicious": False, "desc": "破日，诸事不宜，尤忌动土"},
    "危": {"auspicious": False, "desc": "危日，危险之日，诸事谨慎"},
    "成": {"auspicious": True, "desc": "成日，万事可成，大吉之日"},
    "收": {"auspicious": True, "desc": "收日，收获之日，宜纳财、入宅"},
    "开": {"auspicious": True, "desc": "开日，开张之日，宜开业、出行"},
    "闭": {"auspicious": False, "desc": "闭日，关闭之日，诸事不宜"},
}

# 事项类型及其宜忌
EVENT_TYPES = {
    "搬家": {
        "yi_jianxing": ["成", "开", "满", "定", "收"],
        "ji_jianxing": ["破", "闭", "建", "危"],
        "yi_extra": "宜选择成日、开日，利乔迁新居",
    },
    "开业": {
        "yi_jianxing": ["成", "开", "满", "收"],
        "ji_jianxing": ["破", "闭", "建", "执"],
        "yi_extra": "宜选择开日、成日，利生意兴隆",
    },
    "婚嫁": {
        "yi_jianxing": ["成", "满", "定", "开"],
        "ji_jianxing": ["破", "闭", "建", "危", "执"],
        "yi_extra": "宜选择成日、满日，利婚姻美满",
    },
    "动土": {
        "yi_jianxing": ["成", "开", "定"],
        "ji_jianxing": ["破", "闭", "建", "危", "执", "除"],
        "yi_extra": "宜选择成日、定日，忌破日",
    },
    "出行": {
        "yi_jianxing": ["成", "开", "除", "定"],
        "ji_jianxing": ["破", "闭", "建", "危"],
        "yi_extra": "宜选择开日、除日，利出行平安",
    },
    "祈福": {
        "yi_jianxing": ["成", "满", "开", "除"],
        "ji_jianxing": ["破", "闭", "建"],
        "yi_extra": "宜选择满日、成日，利祈福纳祥",
    },
    "纳财": {
        "yi_jianxing": ["成", "满", "收", "开"],
        "ji_jianxing": ["破", "闭", "建", "危"],
        "yi_extra": "宜选择收日、满日，利财运亨通",
    },
    "安床": {
        "yi_jianxing": ["成", "定", "满", "开"],
        "ji_jianxing": ["破", "闭", "建", "危", "执"],
        "yi_extra": "宜选择定日、成日，利安床稳睡",
    },
}

# 四离四绝日（节气前一日）
# 四离：春分、秋分、夏至、冬至前一日
# 四绝：立春、立夏、立秋、立冬前一日
# 简化处理：使用近似日期
SI_LI_APPROX = [
    (3, 19), (3, 20), (3, 21),   # 春分前
    (6, 20), (6, 21), (6, 22),   # 夏至前
    (9, 22), (9, 23), (9, 24),   # 秋分前
    (12, 21), (12, 22), (12, 23), # 冬至前
]
SI_JUE_APPROX = [
    (2, 3), (2, 4), (2, 5),     # 立春前
    (5, 5), (5, 6), (5, 7),     # 立夏前
    (8, 7), (8, 8), (8, 9),     # 立秋前
    (11, 6), (11, 7), (11, 8),  # 立冬前
]

# 时辰吉凶（简化版：黄道时辰）
# 子丑寅卯辰巳午未申酉戌亥
# 青龙、明堂、天刑、朱雀、金匮、天德、白虎、玉堂、天牢、玄武、司命、勾陈
SHICHEN_NATURE = [
    ("子", "青龙", True), ("丑", "明堂", True), ("寅", "天刑", False),
    ("卯", "朱雀", False), ("辰", "金匮", True), ("巳", "天德", True),
    ("午", "白虎", False), ("未", "玉堂", True), ("申", "天牢", False),
    ("酉", "玄武", False), ("戌", "司命", True), ("亥", "勾陈", False),
]


def date_selection(
    bazi_result: dict,
    event_type: str,
    start_date: date | None = None,
    days: int = 30,
) -> dict:
    """择日选吉主函数。

    Args:
        bazi_result: BaZiEngine.calculate() 的完整输出
        event_type: 事项类型（搬家/开业/婚嫁/动土/出行/祈福/纳财/安床）
        start_date: 起始日期，默认今天
        days: 查询天数，默认30天

    Returns:
        推荐吉日列表
    """
    if start_date is None:
        start_date = date.today()

    # 获取用户属相（年支）
    year_zhi = bazi_result["four_pillars"]["year"][1]
    user_shengxiao = ZHI_SHENGXIAO.get(year_zhi, "")

    # 获取事项配置
    event_config = EVENT_TYPES.get(event_type, EVENT_TYPES["出行"])

    # 遍历日期范围
    candidates = []
    for i in range(days):
        target = start_date + timedelta(days=i)
        day_info = _evaluate_day(
            target, year_zhi, event_type, event_config, bazi_result
        )
        if day_info["is_auspicious"]:
            candidates.append(day_info)

    # 按评分排序
    candidates.sort(key=lambda x: x["score"], reverse=True)

    # 取前10个
    recommended = candidates[:10]

    return {
        "event_type": event_type,
        "user_shengxiao": user_shengxiao,
        "date_range": {
            "start": start_date.strftime("%Y-%m-%d"),
            "end": (start_date + timedelta(days=days - 1)).strftime("%Y-%m-%d"),
        },
        "recommended_dates": recommended,
        "total_auspicious": len(candidates),
        "event_advice": event_config["yi_extra"],
    }


def _evaluate_day(
    target: date,
    year_zhi: str,
    event_type: str,
    event_config: dict,
    bazi_result: dict,
) -> dict:
    """评估某一天的吉凶。"""
    # 日干支
    day_gz = day_ganzhi(target.year, target.month, target.day)
    day_gan = day_gz[0]
    day_zhi = day_gz[1]

    score = 50  # 基础分
    yi_list = []
    ji_list = []
    reasons = []

    # 1. 十二建星
    jianxing = _get_jian_xing(target, day_zhi)
    jx_info = JIAN_XING_NATURE.get(jianxing, {})

    if jianxing in event_config["yi_jianxing"]:
        score += 20
        yi_list.append(f"{jianxing}日利{event_type}")
        reasons.append(jx_info.get("desc", ""))
    elif jianxing in event_config["ji_jianxing"]:
        score -= 25
        ji_list.append(f"{jianxing}日不利{event_type}")
        reasons.append(jx_info.get("desc", ""))

    # 2. 排除与用户属相相冲日
    if _pair_in(day_zhi, year_zhi, ZHI_LIU_CHONG):
        score -= 30
        ji_list.append(f"冲{ZHI_SHENGXIAO.get(year_zhi, '')}，不宜")
        reasons.append("日支冲用户属相")

    # 3. 排除四离四绝日
    if _is_si_li_si_jue(target):
        score -= 40
        ji_list.append("四离四绝日，诸事不宜")
        reasons.append("四离四绝日")

    # 4. 日干与用户日主关系
    day_master = bazi_result.get("day_master", "")
    if day_master:
        dm_xing = GAN_WUXING.get(day_master, "土")
        dg_xing = GAN_WUXING.get(day_gan, "土")
        rel = relation(dg_xing, dm_xing)
        if rel == "生":
            score += 10
            reasons.append("日干生日主，有贵人助")
        elif rel == "克":
            score -= 10
            reasons.append("日干克日主，有压力")

    # 5. 吉时计算
    lucky_hours = _get_lucky_hours(day_gan)

    # 判定是否吉日
    is_auspicious = score >= 55 and not _is_si_li_si_jue(target)

    # 星期
    weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    weekday = weekdays[target.weekday()]

    return {
        "date": target.strftime("%Y-%m-%d"),
        "weekday": weekday,
        "ganzhi": day_gz,
        "jianxing": jianxing,
        "score": max(0, min(100, score)),
        "is_auspicious": is_auspicious,
        "yi": yi_list if yi_list else [f"宜{event_type}"],
        "ji": ji_list if ji_list else [],
        "reasons": reasons,
        "lucky_hours": lucky_hours,
    }


def _get_jian_xing(target: date, day_zhi: str) -> str:
    """计算十二建星。

    十二建星以月支和日支推算：
    建星 = (日支序号 - 月支序号) % 12 对应建除满平定执破危成收开闭
    简化版：使用日干支序号推算
    """
    # 简化算法：使用日干支在六十甲子中的序号
    try:
        gz_idx = JIA_ZI_60.index(day_zhi if len(day_zhi) == 2 else day_zhi)
    except ValueError:
        gz_idx = 0

    # 使用日支序号与月支序号的差值
    day_zhi_only = day_zhi[1] if len(day_zhi) >= 2 else day_zhi
    day_zhi_idx = DI_ZHI.index(day_zhi_only) if day_zhi_only in DI_ZHI else 0

    # 月支（简化：用公历月份近似）
    month_zhi_map = {1: "丑", 2: "寅", 3: "卯", 4: "辰", 5: "巳", 6: "午",
                     7: "未", 8: "申", 9: "酉", 10: "戌", 11: "亥", 12: "子"}
    month_zhi = month_zhi_map.get(target.month, "寅")
    month_zhi_idx = DI_ZHI.index(month_zhi)

    # 建星序号 = (日支 - 月支) % 12
    jx_idx = (day_zhi_idx - month_zhi_idx) % 12
    return JIAN_XING_12[jx_idx]


def _is_si_li_si_jue(target: date) -> bool:
    """判断是否为四离四绝日（近似）。"""
    md = (target.month, target.day)
    if md in SI_LI_APPROX or md in SI_JUE_APPROX:
        return True
    return False


def _get_lucky_hours(day_gan: str) -> list[dict]:
    """获取当日吉时。"""
    lucky = []
    for zhi, name, is_lucky in SHICHEN_NATURE:
        if is_lucky:
            # 时辰对应时间
            hour_map = {
                "子": "23:00-01:00", "丑": "01:00-03:00", "寅": "03:00-05:00",
                "卯": "05:00-07:00", "辰": "07:00-09:00", "巳": "09:00-11:00",
                "午": "11:00-13:00", "未": "13:00-15:00", "申": "15:00-17:00",
                "酉": "17:00-19:00", "戌": "19:00-21:00", "亥": "21:00-23:00",
            }
            lucky.append({
                "zhi": zhi,
                "name": name,
                "time_range": hour_map.get(zhi, ""),
            })
    return lucky


# === 辅助函数 ===

def _pair_in(a: str, b: str, pairs: list[tuple]) -> bool:
    """判断 (a,b) 或 (b,a) 是否在配对列表中。"""
    for x, y in pairs:
        if (a == x and b == y) or (a == y and b == x):
            return True
    return False
