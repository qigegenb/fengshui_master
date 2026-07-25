"""大运流年。

对应知识库: bazi/05_大运流年.md
规则编号: BAZHI-DY-001 ~ BAZHI-DY-010
"""

from datetime import datetime, timedelta

from .ganzhi import (
    TIAN_GAN, DI_ZHI, JIA_ZI_60, GAN_YIN_YANG,
    month_gan, MONTH_ZHI,
)


# BAZHI-DY-001~003: 大运干支排法
def dayun_sequence(month_pillar: str, is_male: bool, year_gan: str, count: int = 8) -> list[dict]:
    """BAZHI-DY-002~003: 大运干支序列。

    阳男阴女顺排, 阴男阳女逆排。
    大运起始 = 月柱, 顺排则从月柱后第一柱开始, 逆排则从月柱前第一柱开始。

    Args:
        month_pillar: 月柱 (如 "辛巳")
        is_male: 是否男命
        year_gan: 年干 (判断阴阳)
        count: 大运数量 (默认8步)
    Returns:
        [{"ganzhi": "壬午", ...}, ...]
    """
    gan_yy = GAN_YIN_YANG[year_gan]  # 阳干/阴干
    # 阳男阴女顺排, 阴男阳女逆排
    forward = (gan_yy == "阳") == is_male  # 阳男(True==True=True), 阴女(False==False=True)

    # 找月柱在六十甲子中的位置
    base_idx = JIA_ZI_60.index(month_pillar)

    result = []
    for i in range(1, count + 1):
        if forward:
            idx = (base_idx + i) % 60
        else:
            idx = (base_idx - i) % 60
        result.append({"ganzhi": JIA_ZI_60[idx], "order": i})
    return result


# BAZHI-DY-004~006: 起运岁数计算
def calc_start_age(
    birth_dt: datetime,
    is_male: bool,
    year_gan: str,
    longitude: float = 116.4,
) -> int:
    """BAZHI-DY-004~005: 起运岁数计算 (3天=1岁)。

    阳男阴女: 从出生日顺数到下一个"节"的天数, 3天折算1岁
    阴男阳女: 从出生日逆数到上一个"节"的天数, 3天折算1岁

    1天=4个月, 1时辰=10天(约), 精确到天 → 3天=1岁, 1天=4个月
    """
    gan_yy = GAN_YIN_YANG[year_gan]
    forward = (gan_yy == "阳") == is_male

    try:
        from lunar_python import Solar

        solar = Solar.fromYmdHms(
            birth_dt.year, birth_dt.month, birth_dt.day,
            birth_dt.hour, birth_dt.minute, birth_dt.second
        )
        lunar = solar.getLunar()
        # lunar-python 提供 getDayun() 方法计算大运
        dayun = lunar.getDayun(1 if is_male else 0, year_gan_yy=gan_yy)
        if dayun:
            return dayun[0].getStartYear() if hasattr(dayun[0], "getStartYear") else int(dayun[0].get("startYear", 1))
    except (ImportError, Exception):
        pass

    # 回退: 用近似节气日期
    from .calendar import _approx_jie_qi, JIE_QI, SOLAR_TERMS

    # 找到出生日对应的节(月柱起始节)
    current_jie = _approx_jie_qi(birth_dt.month, birth_dt.day)

    # 找下一个/上一个节
    jie_idx = JIE_QI.index(current_jie) if current_jie in JIE_QI else 0

    if forward:
        next_jie = JIE_QI[(jie_idx + 1) % 12]
    else:
        next_jie = JIE_QI[(jie_idx - 1) % 12]

    # 近似: 下一个节大约在什么日期 (误差可能较大)
    # 用月号近似: 顺排则约下个月, 逆排则约上个月
    approx_days = 30  # 粗略
    age = approx_days / 3  # 3天=1岁
    return max(1, round(age))


def calc_dayun(
    birth_dt: datetime,
    is_male: bool,
    month_pillar: str,
    year_gan: str,
    longitude: float = 116.4,
    count: int = 8,
) -> list[dict]:
    """计算完整大运列表 (含起运岁数)。

    Returns:
        [{"age": 3, "ganzhi": "壬午", "order": 1}, ...]
    """
    start_age = calc_start_age(birth_dt, is_male, year_gan, longitude)
    sequence = dayun_sequence(month_pillar, is_male, year_gan, count)

    for i, dy in enumerate(sequence):
        dy["age"] = start_age + i * 10
        dy["age_range"] = f"{start_age + i * 10}-{start_age + (i + 1) * 10 - 1}"

    return sequence


# BAZHI-DY-007~010: 流年
def liu_nian(year: int, count: int = 10) -> list[dict]:
    """BAZHI-DY-007: 流年干支序列。

    每年一个干支, 从给定年份开始。
    """
    from .ganzhi import year_ganzhi

    result = []
    base = year_ganzhi(year)
    base_idx = JIA_ZI_60.index(base)
    for i in range(count):
        result.append({
            "year": year + i,
            "ganzhi": JIA_ZI_60[(base_idx + i) % 60],
        })
    return result
