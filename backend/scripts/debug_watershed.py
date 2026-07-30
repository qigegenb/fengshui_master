"""基于墙掩膜的watershed房间分割实验."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import cv2
import numpy as np
from scipy import ndimage

from fengshui.floor_plan.preprocess import preprocess_image
from fengshui.floor_plan.wall_detect import detect_walls, extract_outline


def segment_by_watershed(image_path: str):
    processed = preprocess_image(image_path)
    walls = detect_walls(processed)
    outline = extract_outline(processed, walls)

    img = cv2.imread(image_path)
    h, w = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    s = hsv[:, :, 1].astype(np.int16)
    v = hsv[:, :, 2].astype(np.int16)

    # 墙掩膜：低饱和度灰
    wall_mask = (
        (s < 80) & (v > 50) & (v < 220)
    ).astype(np.uint8) * 255

    # 外轮廓限制
    outline_mask = np.zeros((h, w), np.uint8)
    if outline:
        pts = np.array(outline, dtype=np.int32).reshape(-1, 2)
        cv2.fillPoly(outline_mask, [pts], 255)
    if cv2.countNonZero(outline_mask) == 0:
        outline_mask = np.ones((h, w), np.uint8) * 255

    # 室内区域（外墙内部）
    interior = cv2.bitwise_and(cv2.bitwise_not(wall_mask), outline_mask)

    # 距离变换：找房间中心
    dist = cv2.distanceTransform(interior, cv2.DIST_L2, 5)
    dist_norm = cv2.normalize(dist, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    cv2.imwrite("/Users/wangxinqi/zq/fengshui_master/backend/.test_plans/debug_dist.png", dist_norm)

    # 用局部最大值找房间种子
    # 方法：对距离图做 dilation，与原始距离图比较
    dist_float = dist.astype(np.float32)
    local_max = ndimage.maximum_filter(dist_float, size=21, mode='constant')
    seeds = (dist_float == local_max) & (dist_float > 5)
    seeds = seeds.astype(np.uint8) * 255

    n, labels, stats, centroids = cv2.connectedComponentsWithStats(seeds)
    print(f"local max seeds: {n - 1}")

    # 用 watershed 分割
    # markers: 背景=1，种子从2开始
    markers = np.zeros((h, w), np.int32)
    markers[interior == 0] = 1  # 背景
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] < 50:
            continue
        cy, cx = int(centroids[i][1]), int(centroids[i][0])
        if 0 <= cy < h and 0 <= cx < w:
            markers[cy, cx] = i + 1

    # watershed 需要 3-channel 图像
    color_img = img.copy()
    cv2.watershed(color_img, markers)

    # 统计每个房间的连通域
    rooms = []
    unique_markers = np.unique(markers)
    print(f"unique markers: {len(unique_markers)}")
    for m in unique_markers:
        if m <= 1:
            continue
        mask = (markers == m).astype(np.uint8) * 255
        area = cv2.countNonZero(mask)
        if area < 1000:
            continue
        x, y, bw, bh = cv2.boundingRect(mask)
        rooms.append((x, y, bw, bh, area, m))
        print(f"  marker {m}: area={area} bbox=({x},{y},{bw},{bh})")

    # 可视化
    vis = img.copy()
    for x, y, bw, bh, area, m in rooms:
        cv2.rectangle(vis, (x, y), (x + bw, y + bh), (0, 255, 0), 2)
    cv2.imwrite("/Users/wangxinqi/zq/fengshui_master/backend/.test_plans/debug_watershed_result.png", vis)


if __name__ == "__main__":
    segment_by_watershed(sys.argv[1] if len(sys.argv) > 1 else "/tmp/test_floor_plan.png")
