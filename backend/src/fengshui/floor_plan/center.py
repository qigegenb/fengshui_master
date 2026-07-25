"""户型几何中心/重心计算。"""

import math


def calc_center(outline: list[list[int]]) -> list[float]:
    """计算户型几何中心 (多边形重心)。

    使用面积加权平均坐标法, 适用于不规则多边形。
    """
    if not outline:
        return [0.0, 0.0]

    n = len(outline)
    if n < 3:
        # 退化为矩形中心
        return [
            sum(p[0] for p in outline) / n,
            sum(p[1] for p in outline) / n,
        ]

    # 多边形重心公式
    cx = 0.0
    cy = 0.0
    area = 0.0

    for i in range(n):
        j = (i + 1) % n
        xi, yi = outline[i]
        xj, yj = outline[j]
        cross = xi * yj - xj * yi
        area += cross
        cx += (xi + xj) * cross
        cy += (yi + yj) * cross

    area = area / 2.0
    if abs(area) < 1e-10:
        # 退化: 用顶点平均
        return [
            sum(p[0] for p in outline) / n,
            sum(p[1] for p in outline) / n,
        ]

    cx = cx / (6.0 * area)
    cy = cy / (6.0 * area)

    return [round(cx, 2), round(cy, 2)]


def calc_bounding_rect(outline: list[list[int]]) -> dict:
    """计算外接矩形。"""
    if not outline:
        return {"x": 0, "y": 0, "width": 0, "height": 0}

    xs = [p[0] for p in outline]
    ys = [p[1] for p in outline]
    x_min, x_max = min(xs), max(xs)
    y_min, y_max = min(ys), max(ys)

    return {
        "x": x_min,
        "y": y_min,
        "width": x_max - x_min,
        "height": y_max - y_min,
    }
