"""实验用形态学闭合门洞."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import cv2
import numpy as np

from fengshui.floor_plan.preprocess import preprocess_image
from fengshui.floor_plan.wall_detect import detect_walls, extract_outline
from fengshui.floor_plan.rooms import _components_with_min_area, _filter_room_components, MAX_ROOMS


def debug_close_doors(image_path: str):
    processed = preprocess_image(image_path)
    walls = detect_walls(processed)
    outline = extract_outline(processed, walls)

    img = cv2.imread(image_path)
    h, w = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    s = hsv[:, :, 1].astype(np.int16)
    v = hsv[:, :, 2].astype(np.int16)
    wall_mask = ((s < 80) & (v > 50) & (v < 220)).astype(np.uint8) * 255

    # 外轮廓限制
    outline_mask = np.zeros((h, w), np.uint8)
    if outline:
        pts = np.array(outline, dtype=np.int32).reshape(-1, 2)
        cv2.fillPoly(outline_mask, [pts], 255)
    if cv2.countNonZero(outline_mask) == 0:
        outline_mask = np.ones((h, w), np.uint8) * 255

    # 对墙掩膜尝试多种闭合核
    for k in [3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 25]:
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        closed_wall = cv2.morphologyEx(wall_mask, cv2.MORPH_CLOSE, kernel)
        interior = cv2.bitwise_and(cv2.bitwise_not(closed_wall), outline_mask)
        components = _components_with_min_area(interior, 1000)
        filtered = _filter_room_components(components, h * w, rel_threshold=0.0)
        print(f"kernel {k:2d}: 原始 {len(components):3d} 过滤后 {len(filtered):3d} 个")
        for c in filtered[:8]:
            print(f"    area={c[4]:7d} bbox=({c[0]},{c[1]},{c[2]},{c[3]})")

        # 保存 interior 可视化
        vis = img.copy()
        for x, y, bw, bh, area, center in filtered:
            cv2.rectangle(vis, (x, y), (x + bw, y + bh), (0, 255, 0), 2)
            cv2.circle(vis, (int(center[0]), int(center[1])), 5, (0, 0, 255), -1)
        cv2.imwrite(f"/Users/wangxinqi/zq/fengshui_master/backend/.test_plans/debug_close_k{k}.png", vis)


if __name__ == "__main__":
    debug_close_doors(sys.argv[1] if len(sys.argv) > 1 else "/tmp/test_floor_plan.png")
