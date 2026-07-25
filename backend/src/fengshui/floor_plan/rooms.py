"""房间分割与功能识别。"""

import numpy as np
from .center import calc_bounding_rect
from .missing_corner import _point_in_polygon, PALACE_GRID


def segment_rooms(processed: dict, outline: list[list[int]], annotations: list[dict] | None = None) -> list[dict]:
    """房间分割 (连通域/watershed) + 功能标注。

    Args:
        processed: 预处理结果
        outline: 外轮廓
        annotations: 用户标注的房间功能
    Returns: [{"name": "主卧", "polygon": [...], "palace": "东方"}, ...]
    """
    # 如果有用户标注, 优先使用
    if annotations:
        return _apply_annotations(annotations, outline, processed)

    # 自动分割: 使用连通域
    return _auto_segment_rooms(processed, outline)


def _apply_annotations(annotations: list[dict], outline: list[list[int]], processed: dict) -> list[dict]:
    """应用用户标注的房间功能。"""
    rect = calc_bounding_rect(outline)
    cell_w = rect["width"] / 3
    cell_h = rect["height"] / 3

    rooms = []
    for ann in annotations:
        name = ann.get("name", "")
        polygon = ann.get("polygon", [])

        # 计算房间中心
        if polygon:
            cx = sum(p[0] for p in polygon) / len(polygon)
            cy = sum(p[1] for p in polygon) / len(polygon)
        else:
            cx, cy = ann.get("center", [rect["x"] + rect["width"] / 2, rect["y"] + rect["height"] / 2])

        # 确定方位
        col = int((cx - rect["x"]) / cell_w)
        row = int((cy - rect["y"]) / cell_h)
        col = max(0, min(2, col))
        row = max(0, min(2, row))

        palace = ""
        for pname, (prow, pcol) in PALACE_GRID.items():
            if prow == row and pcol == col and pname != "中":
                palace = pname
                break

        rooms.append({
            "name": name,
            "polygon": polygon,
            "center": [round(cx, 2), round(cy, 2)],
            "palace": palace,
        })

    return rooms


def _auto_segment_rooms(processed: dict, outline: list[list[int]]) -> list[dict]:
    """自动房间分割 (连通域法)。"""
    binary = processed.get("binary")
    if binary is None:
        # 无OpenCV, 返回空
        return []

    try:
        import cv2

        # 形态学操作: 闭运算连接断裂墙体
        kernel = np.ones((5, 5), np.uint8)
        closed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)

        # 连通域分析
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(closed)

        rect = calc_bounding_rect(outline)
        cell_w = rect["width"] / 3
        cell_h = rect["height"] / 3

        rooms = []
        for i in range(1, num_labels):  # 跳过背景(0)
            x, y, w, h, area = stats[i]
            if area < 500:  # 过滤小区域
                continue

            cx, cy = centroids[i]

            # 方位判定
            col = int((cx - rect["x"]) / cell_w)
            row = int((cy - rect["y"]) / cell_h)
            col = max(0, min(2, col))
            row = max(0, min(2, row))

            palace = ""
            for pname, (prow, pcol) in PALACE_GRID.items():
                if prow == row and pcol == col and pname != "中":
                    palace = pname
                    break

            # 功能标注 (简化: 按面积大小粗判)
            room_area = w * h
            if room_area > 50000:
                name = "客厅"
            elif room_area > 30000:
                name = "主卧"
            elif room_area > 15000:
                name = "卧室"
            else:
                name = "功能间"

            rooms.append({
                "name": name,
                "polygon": [[x, y], [x + w, y], [x + w, y + h], [x, y + h]],
                "center": [round(float(cx), 2), round(float(cy), 2)],
                "palace": palace,
                "area": int(room_area),
            })

        return rooms
    except (ImportError, Exception):
        return []
