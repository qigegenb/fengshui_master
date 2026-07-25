"""历法转换与真太阳时修正。

对应知识库: bazi/06_节气与真太阳时.md
规则编号: BAZHI-CAL-001 ~ BAZHI-CAL-010
"""

from datetime import datetime, timedelta

# BAZHI-CAL-001: 二十四节气顺序
SOLAR_TERMS = [
    "立春", "雨水", "惊蛰", "春分", "清明", "谷雨",
    "立夏", "小满", "芒种", "夏至", "小暑", "大暑",
    "立秋", "处暑", "白露", "秋分", "寒露", "霜降",
    "立冬", "小雪", "大雪", "冬至", "小寒", "大寒",
]

# BAZHI-CAL-002: 节气交节时刻 (黄经度数法)
# 每个节气对应太阳黄经度数, 从立春(315°)开始
SOLAR_TERM_LONGITUDE = {
    "立春": 315, "雨水": 330, "惊蛰": 345, "春分": 0,
    "清明": 15, "谷雨": 30, "立夏": 45, "小满": 60,
    "芒种": 75, "夏至": 90, "小暑": 105, "大暑": 120,
    "立秋": 135, "处暑": 150, "白露": 165, "秋分": 180,
    "寒露": 195, "霜降": 210, "立冬": 225, "小雪": 240,
    "大雪": 255, "冬至": 270, "小寒": 285, "大寒": 300,
}

# 节气分界: 月柱以"节"为分界(非"气")
# 立春(寅月), 惊蛰(卯月), 清明(辰月), 立夏(巳月), 芒种(午月)
# 小暑(未月), 立秋(申月), 白露(酉月), 寒露(戌月), 立冬(亥月)
# 大雪(子月), 小寒(丑月)
JIE_QI = ["立春", "惊蛰", "清明", "立夏", "芒种", "小暑", "立秋", "白露", "寒露", "立冬", "大雪", "小寒"]

# 月支对照: 节气 -> 月支
JIE_TO_MONTH_ZHI = {
    "立春": "寅", "惊蛰": "卯", "清明": "辰", "立夏": "巳", "芒种": "午",
    "小暑": "未", "立秋": "申", "白露": "酉", "寒露": "戌", "立冬": "亥",
    "大雪": "子", "小寒": "丑",
}


# BAZHI-CAL-004~007: 真太阳时修正

# BAZHI-CAL-005: 经度时差修正
def longitude_correction(longitude: float) -> timedelta:
    """经度时差修正。

    以东经120°为基准(北京时间), 每1°差4分钟。
    正值(东偏)加时间, 负值(西偏)减时间。
    """
    diff_deg = longitude - 120.0
    diff_minutes = diff_deg * 4  # 每度4分钟
    return timedelta(minutes=diff_minutes)


# BAZHI-CAL-006: 均时差 (简化版)
# 均时差是地球轨道椭圆和自转轴倾斜导致的时间修正, 全年在-14~+16分钟间波动
# 使用近似公式: E = 9.87 * sin(2B) - 7.53 * cos(B) - 1.5 * sin(B)
# 其中 B = 2π * (N - 81) / 365, N = 年内日序号
def equation_of_time(date: datetime) -> timedelta:
    """计算均时差修正。

    使用近似公式, 精度约±0.5分钟。
    """
    # 年内日序号 (1月1日=1)
    n = date.timetuple().tm_yday
    b = 2 * 3.141592653589793 * (n - 81) / 365.0
    import math
    e_minutes = 9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)
    return timedelta(minutes=e_minutes)


# BAZHI-CAL-007: 真太阳时换算公式
def true_solar_time(solar_time: datetime, longitude: float = 116.4) -> datetime:
    """公历(钟表)时间 → 真太阳时。

    真太阳时 = 钟表时间 + 经度时差 + 均时差

    Args:
        solar_time: 钟表时间 (北京时间)
        longitude: 经度 (默认北京116.4°)
    Returns:
        真太阳时
    """
    corrected = solar_time + longitude_correction(longitude) + equation_of_time(solar_time)
    return corrected


# BAZHI-CAL-008: 子时定义
# 23:00-00:59 为子时
# BAZHI-PIL-007: 早子/晚子时争议
# 早子时: 00:00-00:59 属当日
# 晚子时: 23:00-23:59 属次日 (传统做法)
# 默认采用"早晚子时分": 23点后属次日日柱


def is_zi_hour(hour: int) -> bool:
    """判断是否为子时 (23:00-00:59)。"""
    return hour == 23 or hour == 0


# BAZHI-CAL-009: 真太阳时与排盘
# 真太阳时用于精确判断时辰和节气交节时刻

# BAZHI-CAL-010: 历法换算总流程
def solar_to_lunar(solar_time: datetime, longitude: float = 116.4) -> dict:
    """公历时间 → 历法信息 (简化版)。

    使用 lunar-python 库进行精确转换, 若不可用则回退到近似计算。
    """
    try:
        from lunar_python import Solar as LunarSolar

        solar = LunarSolar.fromYmdHms(
            solar_time.year, solar_time.month, solar_time.day,
            solar_time.hour, solar_time.minute, solar_time.second
        )
        lunar = solar.getLunar()
        return {
            "solar_time": solar_time.strftime("%Y-%m-%d %H:%M"),
            "lunar_year": lunar.getYear(),
            "lunar_month": lunar.getMonth(),
            "lunar_day": lunar.getDay(),
            "lunar_month_name": lunar.getMonthInChinese(),
            "lunar_day_name": lunar.getDayInChinese(),
            "ganzhi_year": lunar.getYearInGanZhi(),
            "ganzhi_month": lunar.getMonthInGanZhi(),
            "ganzhi_day": lunar.getDayInGanZhi(),
            "animal": lunar.getYearShengXiao(),
            "jie_qi": lunar.getJieQi() if hasattr(lunar, "getJieQi") else None,
        }
    except ImportError:
        # 回退: 使用自研干支计算
        from .ganzhi import year_ganzhi, day_ganzhi, MONTH_ZHI_BY_MONTH_NUM, hour_to_zhi
        return {
            "solar_time": solar_time.strftime("%Y-%m-%d %H:%M"),
            "ganzhi_year": year_ganzhi(solar_time.year),
            "ganzhi_month": None,
            "ganzhi_day": day_ganzhi(solar_time.year, solar_time.month, solar_time.day),
            "lunar_info": "lunar-python not installed",
        }


def get_jie_qi_for_date(year: int, month: int, day: int) -> str | None:
    """获取某日所属的节 (月柱分界)。

    使用 lunar-python 精确计算, 回退则用近似表。
    """
    try:
        from lunar_python import Solar

        solar = Solar.fromYmd(year, month, day)
        lunar = solar.getLunar()
        # 获取当前节气
        jie_qi = lunar.getJieQi()
        if jie_qi:
            return jie_qi
        # 如果当天不是交节日, 找到最近的已过的节
        # 月柱的节: 立春/惊蛰/清明/立夏/芒种/小暑/立秋/白露/寒露/立冬/大雪/小寒
        # lunar-python 有 getJieQiTable() 可以获取全年节气
        try:
            table = lunar.getJieQiTable()
            best_jie = None
            best_date = None
            for name, jq_date in table.items():
                if name in JIE_QI:
                    if jq_date.year == year or jq_date.year == year - 1 or jq_date.year == year + 1:
                        target = datetime(year, month, day)
                        if jq_date <= target:
                            if best_date is None or jq_date > best_date:
                                best_date = jq_date
                                best_jie = name
            return best_jie
        except Exception:
            pass
        return None
    except ImportError:
        # 回退: 使用近似节气日期表
        return _approx_jie_qi(month, day)


def _approx_jie_qi(month: int, day: int) -> str | None:
    """近似节气日期表 (粗算, 不精确, 仅回退用)。"""
    # 每月节气大约日期 (近似, 可能差1-2天)
    approx = {
        (2, 4): "立春", (3, 6): "惊蛰", (4, 5): "清明", (5, 6): "立夏",
        (6, 6): "芒种", (7, 7): "小暑", (8, 8): "立秋", (9, 8): "白露",
        (10, 8): "寒露", (11, 7): "立冬", (12, 7): "大雪", (1, 6): "小寒",
    }
    # 找到当前日期所属的节
    month_day_key = (month, day)
    sorted_terms = sorted(approx.items(), key=lambda x: (x[0][0], x[0][1]))
    result = None
    for (m, d), term in sorted_terms:
        if (month > m) or (month == m and day >= d) or (month == 1 and m == 12):
            result = term
    return result


def get_month_zhi_from_date(year: int, month: int, day: int) -> str:
    """根据公历日期确定月支 (节气界)。

    使用 lunar-python 精确计算节气分界, 回退则用近似表。
    """
    jie = get_jie_qi_for_date(year, month, day)
    if jie and jie in JIE_TO_MONTH_ZHI:
        return JIE_TO_MONTH_ZHI[jie]
    # 回退: 用月号近似
    from .ganzhi import MONTH_ZHI_BY_MONTH_NUM
    return MONTH_ZHI_BY_MONTH_NUM.get(month, "寅")
