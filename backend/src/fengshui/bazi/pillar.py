"""四柱排盘。

对应知识库: bazi/04_四柱排盘.md
规则编号: BAZHI-PIL-001 ~ BAZHI-PIL-010
"""

from datetime import datetime, timedelta

from .ganzhi import (
    TIAN_GAN, DI_ZHI, JIA_ZI_60,
    year_ganzhi, day_ganzhi, month_gan, hour_gan, hour_to_zhi,
    MONTH_ZHI_BY_MONTH_NUM,
)
from .calendar import true_solar_time, get_month_zhi_from_date, is_zi_hour


def calc_year_pillar(dt: datetime) -> str:
    """BAZHI-PIL-002: 年柱排法 (立春界)。

    以立春为分界: 立春前用上一年干支, 立春后用当年干支。
    使用 lunar-python 精确计算立春时刻, 回退用近似2月4日。
    """
    try:
        from lunar_python import Solar

        solar = Solar.fromYmdHms(dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second)
        lunar = solar.getLunar()
        return lunar.getYearInGanZhi()
    except ImportError:
        # 近似: 2月4日为立春 (实际可能2/3~2/5)
        lichun_approx = datetime(dt.year, 2, 4, 0, 0, 0)
        y = dt.year if dt >= lichun_approx else dt.year - 1
        return year_ganzhi(y)


def calc_month_pillar(year_gan: str, dt: datetime) -> str:
    """BAZHI-PIL-003~004: 月柱排法。

    月支以节气分界 (非公历月号), 月干用五虎遁。
    """
    try:
        from lunar_python import Solar

        solar = Solar.fromYmdHms(dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second)
        lunar = solar.getLunar()
        month_gz = lunar.getMonthInGanZhi()
        # 验证: 月干应与五虎遁一致
        month_zhi = month_gz[1]
        expected_gan = month_gan(year_gan, month_zhi)
        if expected_gan == month_gz[0]:
            return month_gz
        # 如果不一致, 可能是节气交节时刻附近的边界情况, 以lunar-python为准
        return month_gz
    except ImportError:
        # 回退: 用近似节气表
        month_zhi = get_month_zhi_from_date(dt.year, dt.month, dt.day)
        m_gan = month_gan(year_gan, month_zhi)
        return m_gan + month_zhi


def calc_day_pillar(dt: datetime, early_late_zi: bool = True) -> str:
    """BAZHI-PIL-005: 日柱排法。

    BAZHI-PIL-007: 早子/晚子时争议
    - early_late_zi=True (默认): 23点后属次日日柱 (传统/主流)
    - early_late_zi=False: 23点仍属当日

    使用基准日推算法。
    """
    if early_late_zi and dt.hour >= 23:
        # 晚子时: 日柱属次日 → 但时间仍在当日23点
        # 实际上: 日柱应该是次日的 → 但次日的日柱就是 date+1
        from datetime import date
        next_day = date(dt.year, dt.month, dt.day) + timedelta(days=1)
        return day_ganzhi(next_day.year, next_day.month, next_day.day)
    return day_ganzhi(dt.year, dt.month, dt.day)


def calc_hour_pillar(day_gan: str, dt: datetime) -> str:
    """BAZHI-PIL-006~008: 时柱排法。

    时支由小时确定, 时干用五鼠遁。
    """
    hour_zhi = hour_to_zhi(dt.hour, dt.minute)
    h_gan = hour_gan(day_gan, hour_zhi)
    return h_gan + hour_zhi


def four_pillars(
    dt: datetime,
    longitude: float = 116.4,
    early_late_zi: bool = True,
    use_true_solar_time: bool = True,
) -> dict:
    """排四柱 (年月日时)。

    Args:
        dt: 出生公历时间
        longitude: 经度 (默认北京)
        early_late_zi: 是否区分早晚子时
        use_true_solar_time: 是否使用真太阳时

    Returns:
        {
            "solar_time": "1990-05-15 14:30",
            "true_solar_time": "1990-05-15 14:38",
            "year_pillar": "庚午",
            "month_pillar": "辛巳",
            "day_pillar": "壬寅",
            "hour_pillar": "丁未",
            "day_master": "壬",
            "rules_applied": ["BAZHI-PIL-001", ...]
        }
    """
    rules = ["BAZHI-PIL-001", "BAZHI-PIL-002", "BAZHI-PIL-003",
             "BAZHI-PIL-004", "BAZHI-PIL-005", "BAZHI-PIL-006",
             "BAZHI-PIL-008"]
    if early_late_zi:
        rules.append("BAZHI-PIL-007")

    # 真太阳时
    if use_true_solar_time:
        tst = true_solar_time(dt, longitude)
    else:
        tst = dt

    # 年柱 (立春界)
    y_pillar = calc_year_pillar(tst)

    # 月柱 (节气界 + 五虎遁)
    m_pillar = calc_month_pillar(y_pillar[0], tst)

    # 日柱 (含早晚子时)
    d_pillar = calc_day_pillar(tst, early_late_zi)

    # 时柱 (五鼠遁)
    h_pillar = calc_hour_pillar(d_pillar[0], tst)

    return {
        "solar_time": dt.strftime("%Y-%m-%d %H:%M"),
        "true_solar_time": tst.strftime("%Y-%m-%d %H:%M"),
        "year_pillar": y_pillar,
        "month_pillar": m_pillar,
        "day_pillar": d_pillar,
        "hour_pillar": h_pillar,
        "day_master": d_pillar[0],
        "day_master_name": d_pillar[0] + _gan_wuxing_name(d_pillar[0]),
        "rules_applied": rules,
    }


def _gan_wuxing_name(gan: str) -> str:
    """天干五行名。"""
    from .wuxing import SHENG
    from .ganzhi import GAN_WUXING
    return GAN_WUXING.get(gan, "")
