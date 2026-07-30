"""保存wall_mask和interior图."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import cv2
import numpy as np

from fengshui.floor_plan.preprocess import preprocess_image
from fengshui.floor_plan.wall_detect import detect_walls, extract_outline


def save_masks(image_path: str):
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

    interior = cv2.bitwise_and(cv2.bitwise_not(wall_mask), outline_mask)

    cv2.imwrite("/Users/wangxinqi/zq/fengshui_master/backend/.test_plans/debug_wall_mask_raw.png", wall_mask)
    cv2.imwrite("/Users/wangxinqi/zq/fengshui_master/backend/.test_plans/debug_outline_mask.png", outline_mask)
    cv2.imwrite("/Users/wangxinqi/zq/fengshui_master/backend/.test_plans/debug_interior_raw.png", interior)

    # 尝试大核闭合
    for k in [15, 21, 31, 41, 51, 61, 71, 81, 91]:
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        closed = cv2.morphologyEx(wall_mask, cv2.MORPH_CLOSE, kernel)
        cv2.imwrite(f"/Users/wangxinqi/zq/fengshui_master/backend/.test_plans/debug_wall_closed_k{k}.png", closed)
        interior2 = cv2.bitwise_and(cv2.bitwise_not(closed), outline_mask)
        cv2.imwrite(f"/Users/wangxinqi/zq/fengshui_master/backend/.test_plans/debug_interior_closed_k{k}.png", interior2)


if __name__ == "__main__":
    save_masks(sys.argv[1] if len(sys.argv) > 1 else "/tmp/test_floor_plan.png")
