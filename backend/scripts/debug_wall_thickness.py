"""检测墙的厚度，帮助选择闭合核."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import cv2
import numpy as np

from fengshui.floor_plan.preprocess import preprocess_image
from fengshui.floor_plan.wall_detect import detect_walls, extract_outline


def analyze_wall_thickness(image_path: str):
    processed = preprocess_image(image_path)
    h, w = processed["gray"].shape
    hsv = cv2.cvtColor(cv2.imread(image_path), cv2.COLOR_BGR2HSV)
    s = hsv[:, :, 1].astype(np.int16)
    v = hsv[:, :, 2].astype(np.int16)
    wall_mask = ((s < 80) & (v > 50) & (v < 220)).astype(np.uint8) * 255

    # 距离变换
    dist = cv2.distanceTransform(wall_mask, cv2.DIST_L2, 5)
    # 墙内的最大距离 ≈ 厚度/2
    max_dist = dist.max()
    print(f"wall max distance transform: {max_dist:.1f} (thickness  {max_dist * 2:.1f})")

    # 骨架
    from skimage.morphology import skeletonize
    skeleton = skeletonize(wall_mask > 0).astype(np.uint8) * 255
    skel_dist = cv2.distanceTransform(skeleton, cv2.DIST_L2, 5)
    print(f"skeleton max distance: {skel_dist.max():.1f}")

    # 保存骨架图
    cv2.imwrite("/Users/wangxinqi/zq/fengshui_master/backend/.test_plans/debug_skeleton.png", skeleton)


if __name__ == "__main__":
    analyze_wall_thickness(sys.argv[1] if len(sys.argv) > 1 else "/tmp/test_floor_plan.png")
