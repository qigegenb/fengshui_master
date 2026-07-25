"""玄空飞星规则引擎。

对应知识库: xuankong/01~02
规则编号: XUANKONG-001~010, XUANKONG-PN-001~010
"""

# XUANKONG-001: 九星名称
NINE_STARS = ["一白", "二黑", "三碧", "四绿", "五黄", "六白", "七赤", "八白", "九紫"]
STAR_BY_NUMBER = {i + 1: NINE_STARS[i] for i in range(9)}

# XUANKONG-002: 九星吉凶当令失令
STAR_NATURE = {
    "一白": {"当令": "吉(官贵、文昌)", "失令": "凶(桃花、破财)"},
    "二黑": {"当令": "吉(病符、寡妇)", "失令": "凶(病、死)"},
    "三碧": {"当令": "吉(进取、官贵)", "失令": "凶(是非、官非)"},
    "四绿": {"当令": "吉(文昌、学业)", "失令": "凶(桃花、破财)"},
    "五黄": {"当令": "凶(大凶)", "失令": "极凶(灾、病、死)"},
    "六白": {"当令": "吉(权威、官贵)", "失令": "凶(官非、压力)"},
    "七赤": {"当令": "吉(口才、偏财)", "失令": "凶(口舌、刑伤)"},
    "八白": {"当令": "吉(旺财、置业)", "失令": "凶(病、破财)"},
    "九紫": {"当令": "吉(喜庆、姻缘)", "失令": "凶(火灾、吐血)"},
}

# XUANKONG-005: 三元九运划分
SAN_YUAN_JIU_YUN = [
    ("上元", 1, 1864, 1883),  # 一运
    ("上元", 2, 1884, 1903),  # 二运
    ("上元", 3, 1904, 1923),  # 三运
    ("中元", 4, 1924, 1943),  # 四运
    ("中元", 5, 1944, 1963),  # 五运
    ("中元", 6, 1964, 1983),  # 六运
    ("下元", 7, 1984, 2003),  # 七运
    ("下元", 8, 2004, 2023),  # 八运
    ("下元", 9, 2024, 2043),  # 九运
]


def get_current_yun(year: int) -> dict:
    """XUANKONG-006: 元运判定算法。"""
    for yuan, yun, start, end in SAN_YUAN_JIU_YUN:
        if start <= year <= end:
            return {
                "yuan": yuan,
                "yun": yun,
                "period_star": yun,
                "range": f"{start}-{end}",
            }
    # 默认九运
    return {"yuan": "下元", "yun": 9, "period_star": 9, "range": "2024-2043"}


# XUANKONG-003: 洛书九宫与飞星轨迹
# 洛书: 中5→乾6→兑7→艮8→离9→坎1→坤2→震3→巽4 → 回中5
# 顺飞宫位洛书数序
PALACE_ORDER = [5, 6, 7, 8, 9, 1, 2, 3, 4]

# XUANKONG-008: 二十四山 (简化版: 只列8卦方位, 每卦3山)
# 每卦管3山, 共24山
MOUNTAINS_24 = {
    "坎": ["壬", "子", "癸"],
    "艮": ["丑", "艮", "寅"],
    "震": ["甲", "卯", "乙"],
    "巽": ["辰", "巽", "巳"],
    "离": ["丙", "午", "丁"],
    "坤": ["未", "坤", "申"],
    "兑": ["庚", "酉", "辛"],
    "乾": ["戌", "乾", "亥"],
}

# 山→卦反查
MOUNTAIN_TO_GUA = {}
for gua, mountains in MOUNTAINS_24.items():
    for m in mountains:
        MOUNTAIN_TO_GUA[m] = gua

# XUANKONG-009: 三元龙阴阳 (天元龙/人元龙/地元龙)
# 每卦三山: 第一山为地元龙, 第二山为天元龙(卦之正中), 第三山为人元龙
# 地元龙: 辰戌丑未(阴) + 甲庚丙壬(阳)
# 天元龙: 乾坤艮巽(阳) + 子午卯酉(阴)
# 人元龙: 寅申巳亥(阳) + 乙辛丁癸(阴)
YUAN_LONG_YIN_YANG = {
    # 天元龙 (乾巽艮坤=阳, 子午卯酉=阴)
    "乾": "阳", "巽": "阳", "艮": "阳", "坤": "阳",
    "子": "阴", "午": "阴", "卯": "阴", "酉": "阴",
    # 地元龙 (甲庚丙壬=阳, 辰戌丑未=阴)
    "甲": "阳", "庚": "阳", "丙": "阳", "壬": "阳",
    "辰": "阴", "戌": "阴", "丑": "阴", "未": "阴",
    # 人元龙 (寅申巳亥=阳, 乙辛丁癸=阴)
    "寅": "阳", "申": "阳", "巳": "阳", "亥": "阳",
    "乙": "阴", "辛": "阴", "丁": "阴", "癸": "阴",
}


# XUANKONG-PN-003: 顺逆飞算法

def fly_stars(center_star: int, forward: bool = True) -> dict[int, int]:
    """玄空飞星: 从中宫起, 按 PALACE_ORDER 顺飞或逆飞。

    Args:
        center_star: 入中宫的星数 (1-9)
        forward: True=顺飞, False=逆飞
    Returns: {宫位数: 星数}
    """
    result = {}
    for i, palace in enumerate(PALACE_ORDER):
        if forward:
            star = ((center_star - 1 + i) % 9) + 1
        else:
            star = ((center_star - 1 - i) % 9) + 1
        result[palace] = star
    return result


# XUANKONG-PN-004: 运盘排法

def period_chart(yun: int) -> dict[int, int]:
    """XUANKONG-PN-004: 运盘排法。

    运盘 = 当令星入中宫顺飞。
    """
    return fly_stars(yun, forward=True)


# XUANKONG-PN-006~007: 山盘/向盘排法

def mountain_chart(mountain: str, yun: int) -> dict[int, int]:
    """XUANKONG-PN-006: 山盘排法。

    1. 运盘中, 山星所在宫位的星数入中宫
    2. 山星对应三元龙阴阳决定顺逆:
       阳顺飞, 阴逆飞
    """
    # 1. 找到山星在运盘中的星数
    period = period_chart(yun)
    # 山→卦→洛书宫位
    gua = MOUNTAIN_TO_GUA.get(mountain, "坎")
    from .bazhai import BAGUA_TO_LUOSHU
    palace = BAGUA_TO_LUOSHU.get(gua, 1)
    mountain_star = period.get(palace, yun)

    # 2. 三元龙阴阳
    yy = YUAN_LONG_YIN_YANG.get(mountain, "阳")
    forward = (yy == "阳")

    return fly_stars(mountain_star, forward)


def facing_chart(facing: str, yun: int) -> dict[int, int]:
    """XUANKONG-PN-007: 向盘排法。

    与山盘同理, 但用向星(对宫山)。
    """
    # 向星所在宫位的星数入中宫
    period = period_chart(yun)
    gua = MOUNTAIN_TO_GUA.get(facing, "离")
    from .bazhai import BAGUA_TO_LUOSHU
    palace = BAGUA_TO_LUOSHU.get(gua, 9)
    facing_star = period.get(palace, yun)

    yy = YUAN_LONG_YIN_YANG.get(facing, "阳")
    forward = (yy == "阳")

    return fly_stars(facing_star, forward)


# XUANKONG-PN-009: 完整排盘

def full_chart(year: int, mountain: str = "子", facing: str = "午") -> dict:
    """玄空飞星完整排盘 (运盘+山盘+向盘三层叠加)。

    Args:
        year: 年份 (确定元运)
        mountain: 坐山 (二十四山, 如 "子")
        facing: 朝向 (二十四山, 如 "午")
    Returns:
        {
            "period": 9,
            "yuan": "下元",
            "period_chart": {宫: 星},
            "mountain_chart": {宫: 星},
            "facing_chart": {宫: 星},
            "grid": [[运/山/向, ...], ...]  # 九宫格3×3
        }
    """
    yun_info = get_current_yun(year)
    yun = yun_info["yun"]

    p_chart = period_chart(yun)
    m_chart = mountain_chart(mountain, yun)
    f_chart = facing_chart(facing, yun)

    # 九宫格排列 (洛书数)
    # 4 9 2
    # 3 5 7
    # 8 1 6
    grid_order = [[4, 9, 2], [3, 5, 7], [8, 1, 6]]
    grid = []
    for row in grid_order:
        grid_row = []
        for palace in row:
            grid_row.append({
                "palace": palace,
                "period_star": p_chart.get(palace, 0),
                "mountain_star": m_chart.get(palace, 0),
                "facing_star": f_chart.get(palace, 0),
            })
        grid.append(grid_row)

    return {
        "period": yun,
        "yuan": yun_info["yuan"],
        "range": yun_info["range"],
        "mountain": mountain,
        "facing": facing,
        "period_chart": p_chart,
        "mountain_chart": m_chart,
        "facing_chart": f_chart,
        "grid": grid,
        "rules_applied": [
            "XUANKONG-001", "XUANKONG-002", "XUANKONG-003", "XUANKONG-004",
            "XUANKONG-005", "XUANKONG-006", "XUANKONG-008", "XUANKONG-009",
            "XUANKONG-PN-001", "XUANKONG-PN-003", "XUANKONG-PN-004",
            "XUANKONG-PN-006", "XUANKONG-PN-007", "XUANKONG-PN-009",
        ],
    }


# XUANKONG-PN-010: 流年飞星

def annual_flying_star(year: int) -> dict[int, int]:
    """XUANKONG-PN-010: 流年飞星排法。

    流年入中星数 = (11 - (year - 1864) % 9) % 9
    或用公式: 入中星 = (year - 2000) % 9 → 反推
    简化公式: 入中星 = (9 - ((year - 2000) % 9)) % 9, 若为0则取9
    """
    # 精确公式: 2000年为九紫入中
    # 2001年八白入中 (逆推)
    # 2024年三碧入中
    diff = (year - 2000) % 9
    center = (9 - diff) % 9
    if center == 0:
        center = 9
    return fly_stars(center, forward=True)
