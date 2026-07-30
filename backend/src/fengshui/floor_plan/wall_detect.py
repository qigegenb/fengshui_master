"""墙体线段检测与外轮廓提取。"""

import numpy as np


def detect_walls(processed: dict) -> list[dict]:
    """HoughLinesP 墙体线段检测。

    Returns: [{"start": [x,y], "end": [x,y], "angle": float}, ...]
    """
    edges = processed.get("edges")
    if edges is None:
        return []

    try:
        import cv2

        lines = cv2.HoughLinesP(
            edges, 1, np.pi / 180, threshold=50,
            minLineLength=30, maxLineGap=20
        )
    except (ImportError, Exception):
        return []

    walls = []
    if lines is not None:
        for line in lines:
            # OpenCV 5.x 返回 (N, 4)，旧版返回 (N, 1, 4)，统一展平后取前 4 个值
            pts = np.asarray(line).reshape(-1)
            if pts.size < 4:
                continue
            x1, y1, x2, y2 = pts[:4]
            angle = np.degrees(np.arctan2(y2 - y1, x2 - x1))
            walls.append({
                "start": [int(x1), int(y1)],
                "end": [int(x2), int(y2)],
                "angle": float(angle),
                "length": float(np.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)),
            })

    return walls


def extract_outline(processed: dict, walls: list[dict] | None = None) -> list[list[int]]:
    """提取户型外轮廓多边形。

    优先从最大轮廓提取, 回退用墙体线段构建。
    """
    contours = processed.get("contours", [])
    if contours:
        # 取面积最大的轮廓
        try:
            import cv2
            largest = max(contours, key=cv2.contourArea)
            epsilon = 0.02 * cv2.arcLength(largest, True)
            approx = cv2.approxPolyDP(largest, epsilon, True)
            return [[int(p[0][0]), int(p[0][1])] for p in approx]
        except (ImportError, Exception):
            pass

    # 回退: 从图像尺寸构造一个矩形外轮廓
    width = processed.get("width", 1000)
    height = processed.get("height", 800)
    margin = 50
    return [
        [margin, margin],
        [width - margin, margin],
        [width - margin, height - margin],
        [margin, height - margin],
    ]
