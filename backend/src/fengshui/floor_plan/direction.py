"""大门位置识别与朝向判定。"""

import math


def determine_direction(door_pos: list, center: list) -> str:
    """根据大门位置与户型中心的相对方向, 判定大门朝向。

    Args:
        door_pos: 大门坐标 [x, y]
        center: 户型中心 [x, y]
    Returns: 方位名 (南/北/东/西/东南/...)
    """
    dx = door_pos[0] - center[0]
    dy = door_pos[1] - center[1]

    # 角度 (以正东0°, 逆时针)
    angle = math.degrees(math.atan2(-dy, dx))
    if angle < 0:
        angle += 360

    # 转为八方 (每45°一方, 以正东为0°)
    # 0°=东, 45°=东北, 90°=北, 135°=西北, 180°=西, 225°=西南, 270°=南, 315°=东南
    # 调整: 0°=东, 顺时针
    # 在图像坐标系中y向下, 所以正方向调整
    directions = [
        (0, "东"), (45, "东南"), (90, "南"), (135, "西南"),
        (180, "西"), (225, "西北"), (270, "北"), (315, "东北"),
    ]

    best_dir = "东"
    best_diff = 360
    for base_angle, dir_name in directions:
        diff = abs(angle - base_angle)
        if diff > 180:
            diff = 360 - diff
        if diff < best_diff:
            best_diff = diff
            best_dir = dir_name

    return best_dir


def angle_to_direction(angle: float) -> str:
    """角度(0-360, 正北0°顺时针) → 方位名。"""
    directions = [
        (0, "北"), (45, "东北"), (90, "东"), (135, "东南"),
        (180, "南"), (225, "西南"), (270, "西"), (315, "西北"),
    ]
    best_dir = "北"
    best_diff = 360
    for base_angle, dir_name in directions:
        diff = abs(angle - base_angle)
        if diff > 180:
            diff = 360 - diff
        if diff < best_diff:
            best_diff = diff
            best_dir = dir_name
    return best_dir


def direction_to_angle(direction: str) -> float:
    """方位名 → 角度(0-360, 正北0°顺时针)。"""
    return {
        "北": 0, "东北": 45, "东": 90, "东南": 135,
        "南": 180, "西南": 225, "西": 270, "西北": 315,
    }.get(direction, 0)
