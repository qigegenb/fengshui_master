"""户型图识别顶层类。

OpenCV 预处理 + 墙体检测 + 中心点 + 缺角检测 + 房间分割。
"""

import math
from typing import Optional


def _to_native(obj):
    """递归将 numpy 类型转为 Python 原生类型，确保响应可被 JSON 序列化。

    OpenCV/numpy 计算产生的 int32/float32 等无法被 Pydantic 直接序列化，
    在识别结果出口统一转换，避免遗漏。
    """
    import numpy as np

    if isinstance(obj, dict):
        return {k: _to_native(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_to_native(v) for v in obj]
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        return float(obj)
    if isinstance(obj, np.bool_):
        return bool(obj)
    if isinstance(obj, np.ndarray):
        return _to_native(obj.tolist())
    return obj


class FloorPlanRecognizer:
    """户型图识别引擎。

    输入: 户型图图片 + 大门朝向
    输出: 结构化户型 JSON
    """

    def recognize(
        self,
        image_path: str,
        door_direction: str = "南",
        rooms_annotation: list[dict] | None = None,
    ) -> dict:
        """识别户型图。

        Args:
            image_path: 图片路径
            door_direction: 大门朝向 (如 "南", "东南")
            rooms_annotation: 用户标注的房间功能 (可选, 用于补充AI识别)
        Returns:
            {
                "outline_polygon": [[x,y],...],
                "center": [x,y],
                "main_door": {"position": [x,y], "direction": "南"},
                "eight_palaces": {"北方": {...}, ...},
                "missing_corners": [...],
                "rooms": [...]
            }
        """
        from .preprocess import preprocess_image
        from .wall_detect import detect_walls, extract_outline
        from .center import calc_center
        from .missing_corner import detect_missing_corners, divide_eight_palaces
        from .direction import determine_direction
        from .rooms import segment_rooms

        # 预处理
        processed = preprocess_image(image_path)

        # 墙体检测 + 外轮廓
        walls = detect_walls(processed)
        outline = extract_outline(processed, walls)

        # 中心点
        center = calc_center(outline)

        # 八宫划分
        eight_palaces = divide_eight_palaces(outline, center, door_direction)

        # 缺角检测
        missing_corners = detect_missing_corners(outline, center, eight_palaces)

        # 更新八宫的缺角信息
        for mc in missing_corners:
            palace = mc.get("palace", "")
            if palace in eight_palaces:
                eight_palaces[palace]["missing_ratio"] = mc.get("missing_ratio", 0)
                eight_palaces[palace]["missing_severity"] = mc.get("severity", "")

        # 房间分割
        rooms = segment_rooms(processed, outline, rooms_annotation, image_path)

        # 大门位置 (近似: 外轮廓上最接近朝向的点)
        main_door = {
            "position": self._find_door_position(outline, door_direction, center),
            "direction": door_direction,
        }

        return _to_native({
            "outline_polygon": outline,
            "center": center,
            "main_door": main_door,
            "eight_palaces": eight_palaces,
            "missing_corners": missing_corners,
            "rooms": rooms,
            "walls": walls,
            "image_size": {"width": processed.get("width", 0), "height": processed.get("height", 0)},
        })

    def _find_door_position(self, outline: list, direction: str, center: list) -> list:
        """根据大门朝向, 在外轮廓上找最接近的点。"""
        direction_angles = {
            "南": (0, 1), "北": (0, -1), "东": (1, 0), "西": (-1, 0),
            "东南": (1, 1), "西北": (-1, -1), "西南": (-1, 1), "东北": (1, -1),
        }
        dx, dy = direction_angles.get(direction, (0, 1))
        # 归一化方向向量
        norm = math.sqrt(dx * dx + dy * dy) or 1
        dx, dy = dx / norm, dy / norm

        # 找外轮廓上沿此方向最远的点
        best_point = outline[0] if outline else [0, 0]
        best_score = -1
        for point in outline:
            vx = point[0] - center[0]
            vy = point[1] - center[1]
            score = vx * dx + vy * dy  # 投影
            if score > best_score:
                best_score = score
                best_point = point
        return best_point
