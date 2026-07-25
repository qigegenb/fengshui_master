"""煞气检测引擎。

对应知识库: floor_plan/02~03
规则编号: FLOOR-QJ-001~011, FLOOR-SS-001~018
"""

from typing import Optional

# FLOOR-QJ-003: 缺角应事应人
QJ_IMPACT = {
    "西北": {"gua": "乾", "member": "父/男主人", "body": "头、肺、骨、颈椎", "remedy": "铜葫芦、金属狗/猪"},
    "西南": {"gua": "坤", "member": "母/女主人", "body": "脾、胃、腹、子宫", "remedy": "陶瓷羊/猴、泰山石"},
    "正东": {"gua": "震", "member": "长男", "body": "肝、胆、腿脚", "remedy": "绿植、木质龙"},
    "东南": {"gua": "巽", "member": "长女", "body": "肝胆、腰胯、股", "remedy": "绿植、龙画"},
    "正北": {"gua": "坎", "member": "中男", "body": "肾、耳、泌尿", "remedy": "鱼缸、黑色物品"},
    "正南": {"gua": "离", "member": "中女", "body": "心、眼、血", "remedy": "红色灯具、紫色物品"},
    "正西": {"gua": "兑", "member": "少女", "body": "肺、口、喉", "remedy": "铜铃、白色物品"},
    "东北": {"gua": "艮", "member": "少男", "body": "胃、脾、手", "remedy": "陶瓷器、黄/紫方形物"},
}

# FLOOR-QJ-001: 缺角判定标准
SEVERITY_THRESHOLDS = {"轻": 1/3, "中": 1/2, "重": 2/3}


def check_missing_corner(palace: str, missing_ratio: float) -> dict | None:
    """FLOOR-QJ-001~010: 缺角检测。

    Args:
        palace: 方位名 (如 "西北")
        missing_ratio: 缺失比例 (0~1)
    Returns: 缺角信息或None
    """
    if missing_ratio < 1/3:
        return None

    # 判定程度
    if missing_ratio < 1/2:
        severity = "轻"
    elif missing_ratio < 2/3:
        severity = "中"
    else:
        severity = "重"

    impact = QJ_IMPACT.get(palace, {})
    return {
        "category": "缺角",
        "palace": palace,
        "gua": impact.get("gua", ""),
        "severity": severity,
        "missing_ratio": round(missing_ratio, 2),
        "impact_member": impact.get("member", ""),
        "impact_body": impact.get("body", ""),
        "remedy": impact.get("remedy", ""),
        "rule": f"FLOOR-QJ-{list(QJ_IMPACT.keys()).index(palace) + 4:03d}" if palace in list(QJ_IMPACT.keys())[:7] else "FLOOR-QJ-010",
    }


# FLOOR-SS-003~010: 内煞检测

def check_chuan_tang(door_pos: list, window_pos: list | None, has_wall_block: bool = False) -> dict | None:
    """FLOOR-SS-003: 穿堂煞检测。"""
    if not window_pos or has_wall_block:
        return None
    # 计算门与窗连线是否直通
    dx = abs(door_pos[0] - window_pos[0])
    dy = abs(door_pos[1] - window_pos[1])
    # 如果大致在一条直线上(水平或垂直)
    if dx < 50 or dy < 50:
        return {
            "category": "煞气",
            "name": "穿堂煞",
            "severity": "重",
            "impact": "财来财去、不聚财、家运不稳",
            "remedy": "设玄关、屏风、珠帘遮挡",
            "rule": "FLOOR-SS-003",
        }
    return None


def check_toilet_center(toilet_polygon: list, house_center: list, house_size: list) -> dict | None:
    """FLOOR-SS-004: 厕居中宫检测。"""
    # 计算厕所中心
    if not toilet_polygon:
        return None
    tx = sum(p[0] for p in toilet_polygon) / len(toilet_polygon)
    ty = sum(p[1] for p in toilet_polygon) / len(toilet_polygon)

    # 距户型中心的距离
    dist = ((tx - house_center[0]) ** 2 + (ty - house_center[1]) ** 2) ** 0.5
    threshold = min(house_size) * 0.1  # 10%户型尺寸

    if dist < threshold:
        return {
            "category": "煞气",
            "name": "厕居中宫",
            "severity": "重",
            "impact": "污秽居宅心，主病灾、家运衰败",
            "remedy": "移位最佳；常闭门、放绿植/粗盐、保持干燥",
            "rule": "FLOOR-SS-004",
        }
    return None


def check_door_clash(doors: list[dict]) -> list[dict]:
    """FLOOR-SS-005: 门冲煞检测。"""
    findings = []
    for i in range(len(doors)):
        for j in range(i + 1, len(doors)):
            d1, d2 = doors[i], doors[j]
            if "position" not in d1 or "position" not in d2:
                continue
            dx = abs(d1["position"][0] - d2["position"][0])
            dy = abs(d1["position"][1] - d2["position"][1])
            dist = (dx ** 2 + dy ** 2) ** 0.5
            if dist < 300:  # 3米 ≈ 300像素(假设1m=100px)
                # 判断是否相对
                if dx < 50 or dy < 50:  # 大致在一条直线上
                    severity = "中"
                    name_detail = ""
                    if "toilet" in d1.get("name", "").lower() or "toilet" in d2.get("name", "").lower():
                        name_detail = "(厕所对门)"
                    elif "kitchen" in d1.get("name", "").lower() or "kitchen" in d2.get("name", "").lower():
                        name_detail = "(厨房对门)"
                    findings.append({
                        "category": "煞气",
                        "name": f"门冲{name_detail}",
                        "severity": severity,
                        "impact": "口舌、健康、秽气",
                        "remedy": "挂门帘(过门一半)、改门向、五帝钱挂门楣",
                        "rule": "FLOOR-SS-005",
                    })
    return findings


def check_kitchen_toilet_same_palace(kitchen_palace: str | None, toilet_palace: str | None) -> dict | None:
    """FLOOR-SS-006: 厨厕同宫检测。"""
    if not kitchen_palace or not toilet_palace:
        return None
    if kitchen_palace == toilet_palace:
        return {
            "category": "煞气",
            "name": "厨厕同宫",
            "severity": "中",
            "impact": "水火相冲、家口不安、肠胃病、口舌",
            "remedy": "隔离、各自常闭门、厕所放绿植",
            "rule": "FLOOR-SS-006",
        }
    return None


def check_door_sees_kitchen(door_pos: list, stove_pos: list | None, has_block: bool = False) -> dict | None:
    """FLOOR-SS-008: 开门见灶检测。"""
    if not stove_pos or has_block:
        return None
    dx = abs(door_pos[0] - stove_pos[0])
    dy = abs(door_pos[1] - stove_pos[1])
    if dx < 50 or dy < 50:
        return {
            "category": "煞气",
            "name": "开门见灶",
            "severity": "中",
            "impact": "耗财、火气大、口舌、女主人健康差",
            "remedy": "设屏风/玄关遮挡、灶位移位",
            "rule": "FLOOR-SS-008",
        }
    return None


def check_door_sees_toilet(door_pos: list, toilet_door_pos: list | None, has_block: bool = False) -> dict | None:
    """FLOOR-SS-009: 开门见厕检测。"""
    if not toilet_door_pos or has_block:
        return None
    dx = abs(door_pos[0] - toilet_door_pos[0])
    dy = abs(door_pos[1] - toilet_door_pos[1])
    if dx < 50 or dy < 50:
        return {
            "category": "煞气",
            "name": "开门见厕",
            "severity": "中",
            "impact": "秽气迎门、破财、病灾",
            "remedy": "设屏风/玄关、厕所门常闭、门帘、五帝钱",
            "rule": "FLOOR-SS-009",
        }
    return None


def detect_all_shengsha(floor_plan_data: dict) -> list[dict]:
    """FLOOR-SS-016: 内煞检测流程。

    输入户型图识别结果, 输出煞气清单。
    """
    findings = []

    rooms = floor_plan_data.get("rooms", [])
    main_door = floor_plan_data.get("main_door", {})
    center = floor_plan_data.get("center", [0, 0])
    outline = floor_plan_data.get("outline_polygon", [])

    if outline:
        house_size = [
            max(p[0] for p in outline) - min(p[0] for p in outline),
            max(p[1] for p in outline) - min(p[1] for p in outline),
        ]
    else:
        house_size = [1000, 1000]

    # 穿堂煞
    windows = floor_plan_data.get("windows", [])
    main_door_pos = main_door.get("position")
    if main_door_pos and windows:
        for win in windows:
            result = check_chuan_tang(main_door_pos, win.get("position"), win.get("blocked", False))
            if result:
                findings.append(result)
                break

    # 厕居中宫
    for room in rooms:
        if "厕" in room.get("name", "") or "卫" in room.get("name", ""):
            result = check_toilet_center(room.get("polygon", [[0, 0]]), center, house_size)
            if result:
                findings.append(result)
            break

    # 门冲
    all_doors = []
    if main_door_pos:
        all_doors.append({"name": "大门", "position": main_door_pos})
    for room in rooms:
        if room.get("door_position"):
            all_doors.append({"name": room.get("name", ""), "position": room["door_position"]})
    findings.extend(check_door_clash(all_doors))

    # 厨厕同宫
    kitchen_palace = None
    toilet_palace = None
    for room in rooms:
        name = room.get("name", "")
        palace = room.get("palace", "")
        if "厨" in name:
            kitchen_palace = palace
        if "厕" in name or "卫" in name:
            toilet_palace = palace
    result = check_kitchen_toilet_same_palace(kitchen_palace, toilet_palace)
    if result:
        findings.append(result)

    # 开门见灶
    stove_pos = None
    for room in rooms:
        if "厨" in room.get("name", ""):
            poly = room.get("polygon", [])
            if poly:
                stove_pos = [sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)]
            break
    if main_door_pos and stove_pos:
        result = check_door_sees_kitchen(main_door_pos, stove_pos)
        if result:
            findings.append(result)

    # 开门见厕
    toilet_door = None
    for room in rooms:
        if "厕" in room.get("name", "") or "卫" in room.get("name", ""):
            toilet_door = room.get("door_position")
            break
    if main_door_pos and toilet_door:
        result = check_door_sees_toilet(main_door_pos, toilet_door)
        if result:
            findings.append(result)

    # 外煞 (用户勾选)
    external_sha = floor_plan_data.get("external_sha", [])
    ext_names = {"路冲": "FLOOR-SS-011", "角冲": "FLOOR-SS-012", "天斩": "FLOOR-SS-013", "反弓": "FLOOR-SS-014"}
    for es in external_sha:
        if es in ext_names:
            findings.append({
                "category": "煞气",
                "name": es,
                "severity": "重",
                "impact": "意外、破财、健康",
                "remedy": "八卦镜、泰山石、绿化遮挡",
                "rule": ext_names[es],
            })

    return findings
