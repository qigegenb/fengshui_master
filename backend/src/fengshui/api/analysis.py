"""确定性户型逐宫吉凶分析。

不依赖 LLM, 直接由规则引擎结果 + 化解知识库计算:
- 每个方位(宫)的游年星吉凶
- 落在该宫的房间
- 具体问题(凶星/缺角/外煞)与可执行化解措施
- 综合评分
"""

from ..rules.remedy import (
    AUSPICIOUS_STARS,
    INAUSPICIOUS_STARS,
    STAR_REMEDIES,
    STAR_HIGHLIGHTS,
    MISSING_CORNER_REMEDIES,
    EXTERNAL_SHA_REMEDIES,
    DEFAULT_SHA_REMEDY,
)

# 八方顺序 (对应九宫格, 北在上)
DIRECTIONS = ["北", "东北", "东", "东南", "南", "西南", "西", "西北"]

SEVERITY_WEIGHT = {"重": 10, "中": 6, "轻": 3}


def build_floor_analysis(feng_result: dict, floor_plan_data: dict) -> dict | None:
    """构建逐宫吉凶分析。

    Args:
        feng_result: FengshuiEngine.calculate() 的结果
        floor_plan_data: 户型识别数据 (rooms/missing_corners/main_door)

    Returns:
        {palaces, highlights, external_issues, score, house_gua, life_gua} 或 None
    """
    structured = feng_result.get("structured_data", {})
    bazhai = structured.get("bazhai", {})
    match = bazhai.get("house_life_match", {})
    younian_stars = match.get("younian_stars", {})

    if not younian_stars:
        return None

    rooms = floor_plan_data.get("rooms", []) or []
    missing_corners = floor_plan_data.get("missing_corners", []) or []
    missing_by_palace: dict[str, dict] = {}
    for mc in missing_corners:
        p = mc.get("palace", "")
        if p:
            missing_by_palace[p] = mc

    # 房间按宫位分组
    rooms_by_palace: dict[str, list[str]] = {}
    for room in rooms:
        p = room.get("palace", "")
        if p:
            rooms_by_palace.setdefault(p, []).append(room.get("name", ""))

    palaces = []
    highlights = []
    score = 80

    for direction in DIRECTIONS:
        star = younian_stars.get(direction, "")
        auspicious = star in AUSPICIOUS_STARS
        room_names = rooms_by_palace.get(direction, [])
        issues = []

        # 凶星问题
        if star in INAUSPICIOUS_STARS:
            info = STAR_REMEDIES.get(star, DEFAULT_SHA_REMEDY)
            severity = info.get("severity", "中")
            issues.append({
                "type": f"{star}位",
                "star": star,
                "severity": severity,
                "impact": info.get("impact", ""),
                "remedies": info.get("remedies", []),
                "rooms": room_names,
            })
            # 有房间落在凶位才重扣分
            weight = SEVERITY_WEIGHT.get(severity, 6)
            score -= weight if room_names else weight // 2

        # 缺角问题
        if direction in missing_by_palace:
            mc = missing_by_palace[direction]
            mc_sev = mc.get("severity", "中")
            mc_info = MISSING_CORNER_REMEDIES.get(direction, {})
            issues.append({
                "type": f"{direction}缺角",
                "star": "",
                "severity": mc_sev,
                "impact": mc_info.get("impact", f"{direction}方缺角，气场不完整"),
                "remedies": mc_info.get("remedies", []),
                "rooms": room_names,
            })
            score -= SEVERITY_WEIGHT.get(mc_sev, 6) // 2

        palace_entry = {
            "direction": direction,
            "star": star,
            "auspicious": auspicious,
            "rooms": room_names,
            "issues": issues,
        }
        palaces.append(palace_entry)

        # 优点: 吉星且有房间
        if auspicious and star in STAR_HIGHLIGHTS:
            h = STAR_HIGHLIGHTS[star]
            highlights.append({
                "direction": direction,
                "star": star,
                "rooms": room_names,
                "impact": h.get("impact", ""),
                "brief": h.get("brief", ""),
            })
            if room_names:
                score += 3

    # 外煞问题 (独立于宫位)
    external_issues = []
    findings = feng_result.get("findings", [])
    for f in findings:
        if f.get("category") == "煞气":
            name = f.get("name", "")
            info = EXTERNAL_SHA_REMEDIES.get(name, DEFAULT_SHA_REMEDY)
            external_issues.append({
                "type": name,
                "severity": info.get("severity", "中"),
                "impact": info.get("impact", f.get("impact", "")),
                "remedies": info.get("remedies", []),
                "brief": info.get("brief", ""),
            })
            score -= SEVERITY_WEIGHT.get(info.get("severity", "中"), 6)

    # 宅命相配加减分
    compatibility = match.get("compatibility", "")
    if "吉" in compatibility:
        score += 5
    elif "凶" in compatibility:
        score -= 5

    score = max(30, min(95, score))

    return {
        "palaces": palaces,
        "highlights": highlights,
        "external_issues": external_issues,
        "score": score,
        "house_gua": match.get("house_gua", ""),
        "life_gua": match.get("life_gua", ""),
        "compatibility": compatibility,
    }
