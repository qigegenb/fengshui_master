"""用LSD检测墙线段."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import cv2
import numpy as np

from fengshui.floor_plan.preprocess import preprocess_image
from fengshui.floor_plan.wall_detect import detect_walls, extract_outline
from fengshui.floor_plan.rooms import _components_with_min_area, _filter_room_components


def debug_lsd(image_path: str):
    processed = preprocess_image(image_path)
    walls = detect_walls(processed)
    outline = extract_outline(processed, walls)

    img = cv2.imread(image_path)
    h, w = img.shape[:2]
    binary = processed["binary"]

    # 去除小噪点
    kernel = np.ones((3, 3), np.uint8)
    binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)

    # LSD 检测线段
    lsd = cv2.createLineSegmentDetector(0)
    lines = lsd.detect(binary)[0]
    print(f"LSD lines: {len(lines) if lines is not None else 0}")

    # 画线
    wall_lines = np.zeros((h, w), np.uint8)
    if lines is not None:
        # 只画较长的线
        for line in lines:
            x1, y1, x2, y2 = line[0]
            length = np.hypot(x2 - x1, y2 - y1)
            if length > 20:
                cv2.line(wall_lines, (int(x1), int(y1)), (int(x2), int(y2)), 255, 2)

    # 外轮廓
    outline_mask = np.zeros((h, w), np.uint8)
    if outline:
        pts = np.array(outline, dtype=np.int32).reshape(-1, 2)
        cv2.fillPoly(outline_mask, [pts], 255)
    if cv2.countNonZero(outline_mask) == 0:
        outline_mask = np.ones((h, w), np.uint8) * 255

    # 闭合
    for k in [15, 31, 51, 71, 91]:
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        closed = cv2.morphologyEx(wall_lines, cv2.MORPH_CLOSE, kernel)
        interior = cv2.bitwise_and(cv2.bitwise_not(closed), outline_mask)
        components = _components_with_min_area(interior, 1000)
        filtered = _filter_room_components(components, h * w, rel_threshold=0.0)
        print(f"kernel {k}: 过滤后 {len(filtered)} 个")
        for c in filtered[:8]:
            print(f"    area={c[4]:7d} bbox=({c[0]},{c[1]},{c[2]},{c[3]})")

    # 保存
    cv2.imwrite("/Users/wangxinqi/zq/fengshui_master/backend/.test_plans/debug_lsd_lines.png", wall_lines)


if __name__ == "__main__":
    debug_lsd(sys.argv[1] if len(sys.argv) > 1 else "/tmp/test_floor_plan.png")
