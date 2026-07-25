"""五行生克关系。

对应知识库: bazi/02_五行生克.md
规则编号: BAZHI-WX-001 ~ BAZHI-WX-010
"""

# BAZHI-WX-001: 五行名称
WUXING = ["金", "木", "水", "火", "土"]

# BAZHI-WX-002: 五行相生
# 金生水, 水生木, 木生火, 火生土, 土生金
SHENG = {"金": "水", "水": "木", "木": "火", "火": "土", "土": "金"}

# BAZHI-WX-003: 五行相克
# 金克木, 木克土, 土克水, 水克火, 火克金
KE = {"金": "木", "木": "土", "土": "水", "水": "火", "火": "金"}


def sheng(a: str, b: str) -> bool:
    """a 生 b ?"""
    return SHENG.get(a) == b


def ke(a: str, b: str) -> bool:
    """a 克 b ?"""
    return KE.get(a) == b


# BAZHI-WX-004: 生克关系矩阵
# 给两个五行, 返回关系: "生"(a生b), "被生"(b生a), "克"(a克b), "被克"(b克a), "同"(同类)
def relation(a: str, b: str) -> str:
    """返回 a 对 b 的五行关系。"""
    if a == b:
        return "同"
    if SHENG.get(a) == b:
        return "生"
    if SHENG.get(b) == a:
        return "被生"
    if KE.get(a) == b:
        return "克"
    if KE.get(b) == a:
        return "被克"
    return "无关"


# BAZHI-WX-005: 旺相休囚死
# 以月令(月支五行)为基准, 判断五行旺衰
# 当令者旺, 生令者相, 令生者休, 克令者囚, 令克者死
WANG_XIANG = ["旺", "相", "休", "囚", "死"]


def wang_xiang(xing: str, month_zhi: str) -> str:
    """根据月令判断五行旺衰。

    Args:
        xing: 要判断的五行
        month_zhi: 月支地支
    Returns: 旺/相/休/囚/死
    """
    from .ganzhi import ZHI_WUXING

    month_xing = ZHI_WUXING.get(month_zhi, "土")
    if xing == month_xing:
        return "旺"  # 当令
    if SHENG.get(month_xing) == xing:
        return "相"  # 月令生我 → 相
    if SHENG.get(xing) == month_xing:
        return "休"  # 我生月令 → 休
    if KE.get(xing) == month_xing:
        return "囚"  # 我克月令 → 囚
    if KE.get(month_xing) == xing:
        return "死"  # 月令克我 → 死
    return "旺"


# BAZHI-WX-006: 十二长生
# 五行十二长生: 金生巳, 木生亥, 水生申, 火生寅, 土生寅
# 生 -> 沐 -> 冠 -> 临 -> 帝 -> 衰 -> 病 -> 死 -> 墓 -> 绝 -> 胎 -> 养
CHANG_SHENG = ["长生", "沐浴", "冠带", "临官", "帝旺", "衰", "病", "死", "墓", "绝", "胎", "养"]

# 各五行长生地支
SHENG_ZHI = {"金": "巳", "木": "亥", "水": "申", "火": "寅", "土": "寅"}


def chang_sheng(xing: str, zhi: str, forward: bool = True) -> str:
    """获取五行在某地支的十二长生状态。

    Args:
        xing: 五行
        zhi: 地支
        forward: 阳干顺行/阴干逆行
    """
    from .ganzhi import DI_ZHI

    start_zhi = SHENG_ZHI.get(xing, "寅")
    start_idx = DI_ZHI.index(start_zhi)
    target_idx = DI_ZHI.index(zhi)
    if forward:
        diff = (target_idx - start_idx) % 12
    else:
        diff = (start_idx - target_idx) % 12
    return CHANG_SHENG[diff]


# BAZHI-WX-007: 纳音五行归大五行
# 纳音有自己的五行, 但在大五行分析中归入正五行
# 纳音五行 -> 正五行映射
NAYIN_WUXING = {
    "海中金": "金", "剑锋金": "金", "白蜡金": "金", "沙中金": "金", "金箔金": "金", "钗钏金": "金",
    "炉中火": "火", "山头火": "火", "霹雳火": "火", "覆灯火": "火", "天上火": "火", "山下火": "火",
    "大林木": "木", "杨柳木": "木", "松柏木": "木", "平地木": "木", "桑柘木": "木", "石榴木": "木",
    "涧下水": "水", "天河水": "水", "泉中水": "水", "长流水": "水", "大溪水": "水", "大海水": "水",
    "路旁土": "土", "城头土": "土", "屋上土": "土", "壁上土": "土", "沙中土": "土", "大驿土": "土",
}


# BAZHI-WX-008: 地支藏干
ZHI_CANG_GAN = {
    "子": ["癸"],
    "丑": ["己", "癸", "辛"],
    "寅": ["甲", "丙", "戊"],
    "卯": ["乙"],
    "辰": ["戊", "乙", "癸"],
    "巳": ["丙", "庚", "戊"],
    "午": ["丁", "己"],
    "未": ["己", "丁", "乙"],
    "申": ["庚", "壬", "戊"],
    "酉": ["辛"],
    "戌": ["戊", "辛", "丁"],
    "亥": ["壬", "甲"],
}

# 藏干本气/中气/余气 (对应权重)
ZHI_CANG_GAN_WEIGHT = {
    "子": [("癸", 1.0)],
    "丑": [("己", 0.6), ("癸", 0.2), ("辛", 0.2)],
    "寅": [("甲", 0.6), ("丙", 0.2), ("戊", 0.2)],
    "卯": [("乙", 1.0)],
    "辰": [("戊", 0.6), ("乙", 0.2), ("癸", 0.2)],
    "巳": [("丙", 0.6), ("庚", 0.2), ("戊", 0.2)],
    "午": [("丁", 0.7), ("己", 0.3)],
    "未": [("己", 0.6), ("丁", 0.2), ("乙", 0.2)],
    "申": [("庚", 0.6), ("壬", 0.2), ("戊", 0.2)],
    "酉": [("辛", 1.0)],
    "戌": [("戊", 0.6), ("辛", 0.2), ("丁", 0.2)],
    "亥": [("壬", 0.7), ("甲", 0.3)],
}


# BAZHI-WX-009/010: 天干相生相克 (同五行生克)
# 已在 SHENG/KE 中定义


def count_wuxing(ganzhi_list: list[str]) -> dict[str, float]:
    """统计一组干支(如四柱)的五行分布。

    天干取天干五行, 地支取藏干五行(按权重)。
    """
    from .ganzhi import GAN_WUXING

    counts: dict[str, float] = {"金": 0, "木": 0, "水": 0, "火": 0, "土": 0}
    for gz in ganzhi_list:
        if len(gz) < 2:
            continue
        gan, zhi = gz[0], gz[1]
        # 天干五行
        gx = GAN_WUXING.get(gan, "土")
        counts[gx] = counts.get(gx, 0) + 1.0
        # 地支藏干五行
        for cg, w in ZHI_CANG_GAN_WEIGHT.get(zhi, []):
            cx = GAN_WUXING.get(cg, "土")
            counts[cx] = counts.get(cx, 0) + w
    return counts


def day_master_strength(day_gan: str, month_zhi: str, ganzhi_list: list[str]) -> str:
    """判断日主旺衰 (简化版)。

    Returns: "偏旺" / "中和" / "偏弱"
    """
    from .ganzhi import GAN_WUXING

    day_xing = GAN_WUXING.get(day_gan, "土")
    wang = wang_xiang(day_xing, month_zhi)

    counts = count_wuxing(ganzhi_list)
    # 同党: 与日主同类或生日主的五行
    same_team = counts.get(day_xing, 0) + counts.get(SHENG.get(day_xing, ""), 0)
    # 异党: 克日主或日主生的或日主克的
    other = sum(v for k, v in counts.items() if k != day_xing and k != SHENG.get(day_xing, ""))

    if wang in ("旺", "相") and same_team >= other:
        return "偏旺"
    if wang in ("死", "囚") and same_team < other:
        return "偏弱"
    if same_team > other * 1.2:
        return "偏旺"
    if other > same_team * 1.2:
        return "偏弱"
    return "中和"
