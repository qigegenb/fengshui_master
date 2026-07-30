"""合婚配对算法。

基于双方八字，从五行互补、属相合冲、日柱匹配等维度分析婚姻契合度。

对应 PRD 2.3 合婚配对
"""

from .ganzhi import (
    GAN_WUXING, ZHI_WUXING, GAN_HE,
    ZHI_LIU_HE, ZHI_LIU_CHONG, ZHI_SAN_HE, ZHI_XIANG_HAI, ZHI_XIANG_XING,
    ZHI_SHENGXIAO, get_nayin, NAYIN_LOOKUP,
)
from .wuxing import SHENG, KE, relation, count_wuxing, NAYIN_WUXING


# 五维度权重
WEIGHTS = {
    "rizhu_he": 0.30,      # 日柱干支合化
    "wuxing_hubu": 0.25,   # 五行互补度
    "shuxiang": 0.20,      # 属相合冲
    "nayin": 0.15,         # 年命纳音
    "yongshen": 0.10,      # 用神互补
}


def compatibility(male_bazi: dict, female_bazi: dict) -> dict:
    """合婚配对主函数。

    Args:
        male_bazi: 男方 BaZiEngine.calculate() 输出
        female_bazi: 女方 BaZiEngine.calculate() 输出

    Returns:
        合婚配对报告
    """
    dimensions = []

    # 1. 日柱干支合化 (30%)
    rizhu_score, rizhu_detail = _calc_rizhu_he(
        male_bazi["four_pillars"]["day"],
        female_bazi["four_pillars"]["day"],
    )
    dimensions.append({
        "name": "日柱合化",
        "weight": WEIGHTS["rizhu_he"],
        "score": rizhu_score,
        "detail": rizhu_detail,
    })

    # 2. 五行互补度 (25%)
    wuxing_score, wuxing_detail = _calc_wuxing_hubu(
        male_bazi["wuxing_count"],
        female_bazi["wuxing_count"],
    )
    dimensions.append({
        "name": "五行互补",
        "weight": WEIGHTS["wuxing_hubu"],
        "score": wuxing_score,
        "detail": wuxing_detail,
    })

    # 3. 属相合冲 (20%)
    shuxiang_score, shuxiang_detail = _calc_shuxiang(
        male_bazi["four_pillars"]["year"][1],
        female_bazi["four_pillars"]["year"][1],
    )
    dimensions.append({
        "name": "属相合冲",
        "weight": WEIGHTS["shuxiang"],
        "score": shuxiang_score,
        "detail": shuxiang_detail,
    })

    # 4. 年命纳音 (15%)
    nayin_score, nayin_detail = _calc_nayin(
        male_bazi["four_pillars"]["year"],
        female_bazi["four_pillars"]["year"],
    )
    dimensions.append({
        "name": "年命纳音",
        "weight": WEIGHTS["nayin"],
        "score": nayin_score,
        "detail": nayin_detail,
    })

    # 5. 用神互补 (10%)
    yongshen_score, yongshen_detail = _calc_yongshen(
        male_bazi.get("favorable_elements", []),
        female_bazi.get("favorable_elements", []),
        male_bazi.get("day_master_element", ""),
        female_bazi.get("day_master_element", ""),
    )
    dimensions.append({
        "name": "用神互补",
        "weight": WEIGHTS["yongshen"],
        "score": yongshen_score,
        "detail": yongshen_detail,
    })

    # 综合评分
    total_score = sum(d["score"] * d["weight"] for d in dimensions)
    total_score = max(0, min(100, int(round(total_score))))

    # 生成总结和建议
    summary = _generate_summary(total_score, dimensions)
    advice = _generate_advice(total_score, dimensions)

    return {
        "total_score": total_score,
        "dimensions": dimensions,
        "summary": summary,
        "advice": advice,
        "male_info": {
            "day_master": male_bazi.get("day_master", ""),
            "day_master_element": male_bazi.get("day_master_element", ""),
            "shengxiao": ZHI_SHENGXIAO.get(male_bazi["four_pillars"]["year"][1], ""),
            "nayin": get_nayin(male_bazi["four_pillars"]["year"]),
        },
        "female_info": {
            "day_master": female_bazi.get("day_master", ""),
            "day_master_element": female_bazi.get("day_master_element", ""),
            "shengxiao": ZHI_SHENGXIAO.get(female_bazi["four_pillars"]["year"][1], ""),
            "nayin": get_nayin(female_bazi["four_pillars"]["year"]),
        },
    }


def _calc_rizhu_he(male_day: str, female_day: str) -> tuple[int, str]:
    """日柱干支合化分析。

    天干五合: 甲己合、乙庚合、丙辛合、丁壬合、戊癸合
    地支六合: 子丑合、寅亥合、卯戌合、辰酉合、巳申合、午未合
    """
    score = 50  # 基础分
    details = []

    male_gan, male_zhi = male_day[0], male_day[1]
    female_gan, female_zhi = female_day[0], female_day[1]

    # 天干五合
    he_result = GAN_HE.get((male_gan, female_gan))
    if he_result:
        score += 30
        details.append(f"天干{male_gan}{female_gan}相合({he_result})，主夫妻恩爱")
    else:
        # 检查天干是否相克
        male_gan_xing = GAN_WUXING.get(male_gan, "土")
        female_gan_xing = GAN_WUXING.get(female_gan, "土")
        rel = relation(male_gan_xing, female_gan_xing)
        if rel == "克":
            score -= 10
            details.append(f"天干{male_gan}克{female_gan}，需多包容")
        elif rel == "被克":
            score -= 10
            details.append(f"天干{female_gan}克{male_gan}，需多沟通")
        elif rel == "生":
            score += 10
            details.append(f"天干{male_gan}生{female_gan}，男方体贴")
        elif rel == "被生":
            score += 10
            details.append(f"天干{female_gan}生{male_gan}，女方贤惠")
        else:
            details.append("天干关系平和")

    # 地支六合
    if _pair_in(male_zhi, female_zhi, ZHI_LIU_HE):
        score += 20
        details.append(f"地支{male_zhi}{female_zhi}六合，主感情融洽")
    # 地支三合
    elif _in_san_he(male_zhi, female_zhi):
        score += 12
        details.append(f"地支{male_zhi}{female_zhi}三合局，主志趣相投")
    # 地支六冲
    elif _pair_in(male_zhi, female_zhi, ZHI_LIU_CHONG):
        score -= 20
        details.append(f"地支{male_zhi}{female_zhi}相冲，需防口角争执")
    # 地支相害
    elif _pair_in(male_zhi, female_zhi, ZHI_XIANG_HAI):
        score -= 12
        details.append(f"地支{male_zhi}{female_zhi}相害，需防暗中矛盾")
    # 地支相刑
    elif _pair_in(male_zhi, female_zhi, ZHI_XIANG_XING):
        score -= 8
        details.append(f"地支{male_zhi}{female_zhi}相刑，需防刑伤")

    return max(0, min(100, score)), "；".join(details) if details else "日柱关系平和"


def _calc_wuxing_hubu(male_wx: dict, female_wx: dict) -> tuple[int, str]:
    """五行互补度分析。

    一方所缺是否为另一方所旺。
    """
    score = 50
    details = []

    # 找出双方最弱和最强的五行
    male_sorted = sorted(male_wx.items(), key=lambda x: x[1])
    female_sorted = sorted(female_wx.items(), key=lambda x: x[1])

    male_weak = male_sorted[0][0] if male_sorted else ""
    male_strong = male_sorted[-1][0] if male_sorted else ""
    female_weak = female_sorted[0][0] if female_sorted else ""
    female_strong = female_sorted[-1][0] if female_sorted else ""

    # 互补判断：男方弱的五行恰好是女方强的
    if male_weak == female_strong:
        score += 20
        details.append(f"男方缺{male_weak}，女方{female_strong}旺，完美互补")
    if female_weak == male_strong:
        score += 20
        details.append(f"女方缺{female_weak}，男方{male_strong}旺，完美互补")

    # 如果双方缺同一五行，则不互补
    if male_weak == female_weak:
        score -= 10
        details.append(f"双方同缺{male_weak}，需后天补充")

    # 双方旺同一五行，可能竞争
    if male_strong == female_strong:
        score -= 5
        details.append(f"双方同旺{male_strong}，性格可能相近")

    if not details:
        details.append("五行分布较为均衡")

    return max(0, min(100, score)), "；".join(details)


def _calc_shuxiang(male_zhi: str, female_zhi: str) -> tuple[int, str]:
    """属相合冲分析。"""
    score = 50
    male_sx = ZHI_SHENGXIAO.get(male_zhi, "")
    female_sx = ZHI_SHENGXIAO.get(female_zhi, "")

    # 六合 +30
    if _pair_in(male_zhi, female_zhi, ZHI_LIU_HE):
        score += 30
        detail = f"属{male_sx}与属{female_sx}六合，上等婚配"
    # 三合 +20
    elif _in_san_he(male_zhi, female_zhi):
        score += 20
        detail = f"属{male_sx}与属{female_sx}三合，中上等婚配"
    # 六冲 -30
    elif _pair_in(male_zhi, female_zhi, ZHI_LIU_CHONG):
        score -= 30
        detail = f"属{male_sx}与属{female_sx}相冲，需化解"
    # 相害 -20
    elif _pair_in(male_zhi, female_zhi, ZHI_XIANG_HAI):
        score -= 20
        detail = f"属{male_sx}与属{female_sx}相害，需注意沟通"
    # 相刑 -15
    elif _pair_in(male_zhi, female_zhi, ZHI_XIANG_XING):
        score -= 15
        detail = f"属{male_sx}与属{female_sx}相刑，需多忍让"
    else:
        detail = f"属{male_sx}与属{female_sx}关系平和"

    return max(0, min(100, score)), detail


def _calc_nayin(male_year: str, female_year: str) -> tuple[int, str]:
    """年命纳音匹配。"""
    score = 50

    male_nayin = get_nayin(male_year)
    female_nayin = get_nayin(female_year)

    if not male_nayin or not female_nayin:
        return score, "纳音信息不完整"

    male_nx = NAYIN_WUXING.get(male_nayin, "")
    female_nx = NAYIN_WUXING.get(female_nayin, "")

    if not male_nx or not female_nx:
        return score, "纳音五行解析失败"

    rel = relation(male_nx, female_nx)

    if rel == "生":
        score += 25
        detail = f"男{male_nayin}生女{female_nayin}，男方助益女方"
    elif rel == "被生":
        score += 25
        detail = f"女{female_nayin}生男{male_nayin}，女方助益男方"
    elif rel == "同":
        score += 15
        detail = f"同为{male_nx}命，比和相助"
    elif rel == "克":
        score -= 20
        detail = f"男{male_nayin}克女{female_nayin}，需注意相处"
    elif rel == "被克":
        score -= 20
        detail = f"女{female_nayin}克男{male_nayin}，需注意相处"
    else:
        detail = "纳音关系平和"

    return max(0, min(100, score)), detail


def _calc_yongshen(
    male_favor: list[str],
    female_favor: list[str],
    male_element: str,
    female_element: str,
) -> tuple[int, str]:
    """用神互补分析。"""
    score = 50
    details = []

    if not male_favor or not female_favor:
        return score, "用神信息不完整"

    # 男方喜用神是否为女方日主五行（或反之）
    if female_element in male_favor:
        score += 20
        details.append(f"女方{female_element}为男方喜用，女方旺夫")
    if male_element in female_favor:
        score += 20
        details.append(f"男方{male_element}为女方喜用，男方旺妻")

    # 双方喜用神是否互补
    male_set = set(male_favor)
    female_set = set(female_favor)
    if male_set & female_set:
        score += 10
        details.append("喜用神有交集，价值观相近")
    elif male_set.isdisjoint(female_set):
        score += 5
        details.append("喜用神互补，各有所长")

    if not details:
        details.append("用神关系一般")

    return max(0, min(100, score)), "；".join(details)


def _generate_summary(total_score: int, dimensions: list[dict]) -> str:
    """生成合婚总结。"""
    if total_score >= 85:
        level = "天作之合"
        desc = "双方八字高度契合，五行互补，属相相合，乃上等婚配"
    elif total_score >= 70:
        level = "良缘佳配"
        desc = "双方八字较为契合，虽有小的冲克，但整体和谐"
    elif total_score >= 55:
        level = "中等婚配"
        desc = "双方八字中等匹配，需要用心经营，互相包容"
    elif total_score >= 40:
        level = "需多磨合"
        desc = "双方八字存在较多冲克，需要更多理解和忍让"
    else:
        level = "冲克较多"
        desc = "双方八字冲克较重，建议请专业人士化解"

    # 找最佳和最差维度
    best = max(dimensions, key=lambda d: d["score"])
    worst = min(dimensions, key=lambda d: d["score"])

    return f"【{level}】综合匹配度{total_score}分。{desc}。{best['name']}最佳，{worst['name']}需注意。"


def _generate_advice(total_score: int, dimensions: list[dict]) -> list[str]:
    """生成建议列表。"""
    advice = []

    if total_score >= 70:
        advice.append("双方缘分深厚，宜珍惜相守")
    else:
        advice.append("缘分需要经营，宜多沟通理解")

    for dim in dimensions:
        if dim["score"] < 40:
            if dim["name"] == "属相合冲":
                advice.append("属相相冲，可佩戴相合生肖饰品化解")
            elif dim["name"] == "日柱合化":
                advice.append("日柱有冲，宜选择吉日成婚以化解")
            elif dim["name"] == "五行互补":
                advice.append("五行不够互补，可通过居室颜色、方位调整")
            elif dim["name"] == "年命纳音":
                advice.append("纳音相克，宜选择相生方位居住")
            elif dim["name"] == "用神互补":
                advice.append("用神不互补，宜互相尊重对方习惯")

    if not advice:
        advice.append("双方八字和谐，宜共同进取")

    return advice


# === 辅助函数 ===

def _pair_in(a: str, b: str, pairs: list[tuple]) -> bool:
    """判断 (a,b) 或 (b,a) 是否在配对列表中。"""
    for x, y in pairs:
        if (a == x and b == y) or (a == y and b == x):
            return True
    return False


def _in_san_he(a: str, b: str) -> bool:
    """判断两个地支是否在同一三合局中。"""
    for group in ZHI_SAN_HE:
        if a in group and b in group:
            return True
    return False
