"""八宫方位区域划分与缺角检测。"""

import math
from .center import calc_bounding_rect


# 八宫方位名称 (顺时针从正北开始)
EIGHT_PALACES = ["北", "东北", "东", "东南", "南", "西南", "西", "西北"]

# 方位角度 (以正北0°顺时针)
DIRECTION_ANGLES = {
    "北": 0, "东北": 45, "东": 90, "东南": 135,
    "南": 180, "西南": 225, "西": 270, "西北": 315,
}

# 方位对应九宫格位置 (行,列), 以北为上
PALACE_GRID = {
    "西北": (0, 0), "北": (0, 1), "东北": (0, 2),
    "西": (1, 0), "中": (1, 1), "东": (1, 2),
    "西南": (2, 0), "南": (2, 1), "东南": (2, 2),
}


def divide_eight_palaces(outline: list[list[int]], center: list[float], door_direction: str = "南") -> dict:
    """将户型按外接矩形九宫格划分为八宫。"""
    rect = calc_bounding_rect(outline)
    cell_w = rect["width"] / 3
    cell_h = rect["height"] / 3

    palaces = {}
    for name, (row, col) in PALACE_GRID.items():
        if name == "中":
            continue
        x1 = rect["x"] + col * cell_w
        y1 = rect["y"] + row * cell_h
        x2 = x1 + cell_w
        y2 = y1 + cell_h
        palaces[name] = {
            "polygon": [[x1, y1], [x2, y1], [x2, y2], [x1, y2]],
            "center": [(x1 + x2) / 2, (y1 + y2) / 2],
            "missing_ratio": 0,
            "missing_severity": "",
        }

    return palaces


def detect_missing_corners(outline: list[list[int]], center: list[float], eight_palaces: dict) -> list[dict]:
    """检测各方位缺角。

    FLOOR-QJ-001: 将外接矩形按九宫格划分, 某格缺失面积≥1/3即缺角。
    """
    rect = calc_bounding_rect(outline)
    cell_w = rect["width"] / 3
    cell_h = rect["height"] / 3
    cell_area = cell_w * cell_h

    missing_corners = []

    for palace_name, palace_data in eight_palaces.items():
        poly = palace_data["polygon"]
        if not poly:
            continue

        # 计算该九宫格与户型多边形的交集面积
        # 简化版: 检查该格中心是否在户型轮廓内
        # 更精确: 计算实际交集面积
        intersection_ratio = _calc_intersection_ratio(outline, poly, rect)

        missing_ratio = 1.0 - intersection_ratio

        if missing_ratio >= 1/3:
            # 判定程度
            if missing_ratio < 1/2:
                severity = "轻"
            elif missing_ratio < 2/3:
                severity = "中"
            else:
                severity = "重"

            missing_corners.append({
                "palace": palace_name,
                "severity": severity,
                "missing_ratio": round(missing_ratio, 2),
                "rule": "FLOOR-QJ-001",
            })

    return missing_corners


def _calc_intersection_ratio(outline: list[list[int]], cell_poly: list[list[float]], rect: dict) -> float:
    """计算九宫格与户型多边形的交集比例。

    简化版: 使用点包含测试估计覆盖率。
    """
    if not outline or not cell_poly:
        return 1.0

    # 在九宫格内采样多个点, 检查是否在户型多边形内
    x1, y1 = cell_poly[0]
    x2, y2 = cell_poly[2]
    samples = 10  # 10x10采样网格
    dx = (x2 - x1) / samples
    dy = (y2 - y1) / samples

    inside_count = 0
    total = samples * samples
    for i in range(samples):
        for j in range(samples):
            px = x1 + (i + 0.5) * dx
            py = y1 + (j + 0.5) * dy
            if _point_in_polygon(px, py, outline):
                inside_count += 1

    return inside_count / total if total > 0 else 1.0


def _point_in_polygon(x: float, y: float, polygon: list[list[int]]) -> bool:
    """射线法判断点是否在多边形内。"""
    n = len(polygon)
    if n < 3:
        return False

    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = polygon[i]
        xj, yj = polygon[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-10) + xi):
            inside = not inside
        j = i

    return inside
