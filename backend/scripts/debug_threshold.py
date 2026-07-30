"""实验不同的墙颜色阈值."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import cv2
import numpy as np

from fengshui.floor_plan.preprocess import preprocess_image
from fengshui.floor_plan.wall_detect import detect_walls, extract_outline
from fengshui.floor_plan.rooms import _components_with_min_area, _filter_room_components


def debug_threshold(image_path: str):
    processed = preprocess_image(image_path)
    walls = detect_walls(processed)
    outline = extract_outline(processed, walls)

    img = cv2.imread(image_path)
    h, w = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    s = hsv[:, :, 1].astype(np.int16)
    v = hsv[:, :, 2].astype(np.int16)

    outline_mask = np.zeros((h, w), np.uint8)
    if outline:
        pts = np.array(outline, dtype=np.int32).reshape(-1, 2)
        cv2.fillPoly(outline_mask, [pts], 255)
    if cv2.countNonZero(outline_mask) == 0:
        outline_mask = np.ones((h, w), np.uint8) * 255

    # 尝试不同阈值
    thresholds = [
        ("s<80 v>50 v<220", (s < 80) & (v > 50) & (v < 220)),
        ("s<100 v>30 v<240", (s < 100) & (v > 30) & (v < 240)),
        ("s<120 v>20 v<250", (s < 120) & (v > 20) & (v < 250)),
        ("s<60 v>40 v<230", (s < 60) & (v > 40) & (v < 230)),
        ("v>30 v<230", (v > 30) & (v < 230)),  # 只按亮度
    ]

    for name, mask in thresholds:
        wall_mask = mask.astype(np.uint8) * 255
        # 大核闭合
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (71, 71))
        closed = cv2.morphologyEx(wall_mask, cv2.MORPH_CLOSE, kernel)
        interior = cv2.bitwise_and(cv2.bitwise_not(closed), outline_mask)
        components = _components_with_min_area(interior, 1000)
        filtered = _filter_room_components(components, h * w, rel_threshold=0.0)
        print(f"{name}: 过滤后 {len(filtered)} 个")
        for c in filtered[:8]:
            print(f"    area={c[4]:7d} bbox=({c[0]},{c[1]},{c[2]},{c[3]})")
        cv2.imwrite(f"/Users/wangxinqi/zq/fengshui_master/backend/.test_plans/debug_thresh_{name.replace(' ', '_').replace('<', 'lt').replace('>', 'gt')}.png", wall_mask)


if __name__ == "__main__":
    debug_threshold(sys.argv[1] if len(sys.argv) > 1 else "/tmp/test_floor_plan.png")
