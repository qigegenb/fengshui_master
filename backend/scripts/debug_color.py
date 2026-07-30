"""调试颜色墙兜底分割的中间结果."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import cv2
import numpy as np

from fengshui.floor_plan.preprocess import preprocess_image
from fengshui.floor_plan.rooms import _find_rooms_by_color
from fengshui.floor_plan.wall_detect import detect_walls, extract_outline


def debug_color(image_path: str):
    processed = preprocess_image(image_path)
    walls = detect_walls(processed)
    outline = extract_outline(processed, walls)
    print("outline points:", len(outline))
    components = _find_rooms_by_color(processed, outline, image_path)
    print(f"color components: {len(components)}")
    for c in components:
        print(f"  area={c[4]} bbox=({c[0]},{c[1]},{c[2]},{c[3]})")

    # 保存可视化
    img = cv2.imread(image_path)
    h, w = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    s = hsv[:, :, 1].astype(np.int16)
    v = hsv[:, :, 2].astype(np.int16)
    color_wall = ((s < 80) & (v > 50) & (v < 220)).astype(np.uint8) * 255
    cv2.imwrite("/Users/wangxinqi/zq/fengshui_master/backend/.test_plans/debug_color_wall.png", color_wall)

    # 可视化结果
    vis = img.copy()
    for i, (x, y, bw, bh, area, c) in enumerate(components):
        cx, cy = int(c[0]), int(c[1])
        cv2.rectangle(vis, (x, y), (x + bw, y + bh), (0, 255, 0), 2)
        cv2.circle(vis, (cx, cy), 5, (0, 0, 255), -1)
        cv2.putText(vis, str(i), (x + 5, y + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
    cv2.imwrite("/Users/wangxinqi/zq/fengshui_master/backend/.test_plans/debug_color_result.png", vis)


if __name__ == "__main__":
    debug_color(sys.argv[1] if len(sys.argv) > 1 else "/tmp/test_floor_plan.png")
