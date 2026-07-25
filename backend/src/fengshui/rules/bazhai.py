"""八宅风水规则引擎。

对应知识库: bazhai/01~04
规则编号: BAZHAI-001~010, BAZHAI-MG-001~010, BAZHAI-YN-001~010, BAZHAI-PM-001~010
"""

# BAZHAI-001~010: 八宅基础数据

# 八卦名称
BAGUA = ["乾", "兑", "离", "震", "巽", "坎", "艮", "坤"]

# 后天八卦方位
BAGUA_DIRECTION = {
    "离": "南", "坎": "北", "震": "东", "兑": "西",
    "巽": "东南", "乾": "西北", "坤": "西南", "艮": "东北",
}

# 洛书数 → 卦
LUOSHU_TO_BAGUA = {1: "坎", 2: "坤", 3: "震", 4: "巽", 6: "乾", 7: "兑", 8: "艮", 9: "离"}
BAGUA_TO_LUOSHU = {v: k for k, v in LUOSHU_TO_BAGUA.items()}

# 东西四命分类
EAST_LIFE = ["坎", "离", "震", "巽"]  # 东四命
WEST_LIFE = ["乾", "坤", "艮", "兑"]  # 西四命

# 东西四宅
EAST_HOUSE = ["坎", "离", "震", "巽"]  # 东四宅
WEST_HOUSE = ["乾", "坤", "艮", "兑"]  # 西四宅

# 八星名称
JI_XING = ["生气", "天医", "延年", "伏位"]  # 四吉星
XIONG_XING = ["绝命", "五鬼", "祸害", "六煞"]  # 四凶星

# BAZHAI-008: 八星吉凶含义
STAR_NATURE = {
    "生气": {"吉凶": "大吉", "主事": "生机、财禄、子息、健康", "五行": "木"},
    "天医": {"吉凶": "吉", "主事": "治病、健康、贵人、聪慧", "五行": "土"},
    "延年": {"吉凶": "吉", "主事": "姻缘、和谐、长寿、官贵", "五行": "金"},
    "伏位": {"吉凶": "小吉", "主事": "安定、平稳、温和、延续", "五行": "木"},
    "绝命": {"吉凶": "大凶", "主事": "破财、绝嗣、疾病、官非", "五行": "金"},
    "五鬼": {"吉凶": "大凶", "主事": "火灾、盗贼、口舌、是非", "五行": "火"},
    "祸害": {"吉凶": "凶", "主事": "病灾、是非、破财、孤寡", "五行": "土"},
    "六煞": {"吉凶": "凶", "主事": "桃花、是非、漂泊、破财", "五行": "水"},
}


# BAZHAI-MG-004~010: 命卦计算

def calc_life_gua(year: int, is_male: bool) -> int:
    """BAZHAI-MG-004~005: 命卦计算公式。

    2000年前: 男(100-yy)%9, 女(yy+5)%9
    2000年后: 男(99-yy)%9, 女(yy+6)%9

    余数0→9(离), 5→男寄坤(2)/女寄艮(8)
    """
    yy = year % 100
    if year >= 2000:
        base = (99 - yy) if is_male else (yy + 6)
    else:
        base = (100 - yy) if is_male else (yy + 5)

    rem = base % 9
    gua = 9 if rem == 0 else rem

    if gua == 5:
        gua = 2 if is_male else 8  # 男寄坤, 女寄艮

    return gua


def life_gua_to_name(gua: int) -> str:
    """BAZHAI-MG-010: 数到卦名映射。"""
    return LUOSHU_TO_BAGUA.get(gua, "坤")


def is_east_life(gua: int) -> bool:
    """BAZHAI-MG-003: 东西四命归类。"""
    name = life_gua_to_name(gua)
    return name in EAST_LIFE


def calc_life_gua_info(year: int, is_male: bool) -> dict:
    """完整命卦信息。"""
    gua = calc_life_gua(year, is_male)
    name = life_gua_to_name(gua)
    east = is_east_life(gua)
    return {
        "gua_number": gua,
        "gua_name": name,
        "group": "东四命" if east else "西四命",
        "direction": BAGUA_DIRECTION.get(name, ""),
        "rules_applied": ["BAZHAI-MG-001", "BAZHAI-MG-002", "BAZHAI-MG-003",
                          "BAZHAI-MG-004" if year < 2000 else "BAZHAI-MG-005",
                          "BAZHAI-MG-008", "BAZHAI-MG-010"],
    }


# BAZHAI-YN-005~008: 游年星 (爻变法)

# 八卦爻编码 (上爻, 中爻, 下爻) 1=阳 0=阴
YAO = {
    '乾': (1, 1, 1), '兑': (1, 1, 0), '离': (1, 0, 1), '震': (1, 0, 0),
    '巽': (0, 1, 1), '坎': (0, 1, 0), '艮': (0, 0, 1), '坤': (0, 0, 0),
}


def younian_star(fu_gua: str, target_gua: str) -> str:
    """BAZHAI-YN-005~008: 爻变法推导游年星。

    Args:
        fu_gua: 伏位卦 (本宫/命卦或宅卦)
        target_gua: 目标方位卦
    Returns: 游年星名称 (生气/天医/延年/伏位/绝命/五鬼/祸害/六煞)
    """
    f = YAO[fu_gua]
    t = YAO[target_gua]
    changed = [i for i in range(3) if f[i] != t[i]]
    n = len(changed)

    if n == 0:
        return '伏位'
    if n == 3:
        return '延年'
    if n == 1:
        if changed[0] == 2:  # 下爻变
            return '生气'
        if changed[0] == 1:  # 中爻变
            return '绝命'
        if changed[0] == 0:  # 上爻变
            return '祸害'
    if n == 2:
        if 2 not in changed:  # 上中变
            return '天医'
        if 1 not in changed:  # 上下变
            return '六煞'
        if 0 not in changed:  # 中下变
            return '五鬼'
    return '伏位'


# 游年星完整对照表 (8×8)
YOUNIAN_TABLE: dict[str, dict[str, str]] = {}
for fg in BAGUA:
    YOUNIAN_TABLE[fg] = {}
    for tg in BAGUA:
        YOUNIAN_TABLE[fg][tg] = younian_star(fg, tg)


def get_younian_for_gua(fu_gua: str) -> dict[str, str]:
    """获取某伏位卦的八方游年星。

    Returns: {"南": "生气", "北": "延年", ...}
    """
    result = {}
    for target_gua, direction in BAGUA_DIRECTION.items():
        star = YOUNIAN_TABLE[fu_gua][target_gua]
        result[direction] = star
    return result


# BAZHAI-PM-001~010: 宅命相配

def house_gua_from_door(door_direction: str) -> str:
    """BAZHAI-PM-002: 由大门朝向定宅卦。

    大门朝向 → 坐山卦 (对宫):
    朝南→坐北→坎宅, 朝北→坐南→离宅, 等
    """
    direction_to_gua = {
        "南": "离", "北": "坎", "东": "震", "西": "兑",
        "东南": "巽", "西北": "乾", "西南": "坤", "东北": "艮",
    }
    # 朝向 → 坐山(对宫)
    opposite = {
        "南": "坎", "北": "离", "东": "兑", "西": "震",
        "东南": "乾", "西北": "巽", "西南": "艮", "东北": "坤",
    }
    return opposite.get(door_direction, "坎")


def check_house_life_match(life_gua: int, door_direction: str) -> dict:
    """BAZHAI-PM-001~010: 宅命相配吉凶。"""
    life_name = life_gua_to_name(life_gua)
    life_east = is_east_life(life_gua)
    house_name = house_gua_from_door(door_direction)
    house_east = house_name in EAST_HOUSE

    matched = (life_east == house_east)

    # 游年星
    younian = get_younian_for_gua(life_name)

    # 四吉方/四凶方
    auspicious = [d for d, s in younian.items() if s in JI_XING]
    inauspicious = [d for d, s in younian.items() if s in XIONG_XING]

    return {
        "life_gua": life_name,
        "life_gua_number": life_gua,
        "life_group": "东四命" if life_east else "西四命",
        "house_gua": house_name,
        "house_group": "东四宅" if house_east else "西四宅",
        "compatibility": "吉" if matched else "凶",
        "compatibility_detail": "宅命相配" if matched else "宅命不符",
        "younian_stars": younian,
        "auspicious_directions": auspicious,
        "inauspicious_directions": inauspicious,
        "rules_applied": [
            "BAZHAI-001", "BAZHAI-002", "BAZHAI-007", "BAZHAI-008",
            "BAZHAI-MG-003", "BAZHAI-MG-010",
            "BAZHAI-YN-005", "BAZHAI-YN-007", "BAZHAI-YN-008",
            "BAZHAI-PM-001", "BAZHAI-PM-002", "BAZHAI-PM-003",
            "BAZHAI-PM-005", "BAZHAI-PM-006",
        ],
    }


def calculate(year: int, is_male: bool, door_direction: str) -> dict:
    """八宅风水完整计算。"""
    life_info = calc_life_gua_info(year, is_male)
    match_info = check_house_life_match(life_info["gua_number"], door_direction)
    return {
        "life_gua_info": life_info,
        "house_life_match": match_info,
    }
