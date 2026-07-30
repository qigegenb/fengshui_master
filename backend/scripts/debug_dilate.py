"""实验膨胀墙掩膜."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import cv2
import numpy as np

from fengshui.floor_plan.preprocess import preprocess_image
from fengshui.floor_plan.wall_detect import detect_walls, extract_outline
from fengshui.floor_plan.rooms import _components_with_min_area, _filter_room_components


def debug_dilate(image_path: str):
    processed = preprocess_image(image_path)
    walls = detect_walls(processed)
    outline = extract_outline(processed, walls)

    img = cv2.imread(image_path)
    h, w = img.shape[:2]
    binary = processed["binary"]

    # 连通域分析：保留大面积（墙线），去除小噪点（纹理）
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(binary)
    wall_mask = np.zeros((h, w), np.uint8)
    for i in range(1, num_labels):
        area = stats[i, cv2.CC_STAT_AREA]
        if area > 500:  # 保留较大连通域
            wall_mask[labels == i] = 255

    # 外轮廓
    outline_mask = np.zeros((h, w), np.uint8)
    if outline:
        pts = np.array(outline, dtype=np.int32).reshape(-1, 2)
        cv2.fillPoly(outline_mask, [pts], 255)
    if cv2.countNonZero(outline_mask) == 0:
        outline_mask = np.ones((h, w), np.uint8) * 255

    # 膨胀
    for k in [21, 51, 91, 121]:
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        dilated = cv2.dilate(wall_mask, kernel)
        interior = cv2.bitwise_and(cv2.bitwise_not(dilated), outline_mask)
        components = _components_with_min_area(interior, 1000)
        filtered = _filter_room_components(components, h * w, rel_threshold=0.0)
        print(f"dilate {k}: 过滤后 {len(filtered)} 个")
        for c in filtered[:8]:
            print(f"    area={c[4]:7d} bbox=({c[0]},{c[1]},{c[2]},{c[3]})")
        # 保存可视化
        vis = img.copy()
        for x, y, bw, bh, area, center in filtered:
            cv2.rectangle(vis, (x, y), (x + bw, y + bh), (0, 255, 0), 2)
            cv2.circle(vis, (int(center[0]), int(center[1])), 5, (0, 0, 255), -1)
        cv2.imwrite(f"/Users/wangxinqi/zq/fengshui_master/backend/.test_plans/debug_dilate_k{k}.png", vis)


if __name__ == "__main__":
    debug_dilate(sys.argv[1] if len(sys.argv) > 1 else "/tmp/test_floor_plan.png")
