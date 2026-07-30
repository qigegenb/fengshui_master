"""检查墙和房间内部的HSV值."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import cv2
import numpy as np


def check_hsv(image_path: str):
    img = cv2.imread(image_path)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # 几个点的坐标 (x, y)
    points = {
        "客厅": (820, 450),
        "次卧": (520, 480),
        "主卧": (520, 760),
        "客厅-次卧墙": (620, 520),
        "次卧-主卧墙": (620, 690),
        "右侧卫生间墙": (900, 650),
    }

    for name, (x, y) in points.items():
        h, s, v = hsv[y, x]
        print(f"{name}: H={h}, S={s}, V={v}")


if __name__ == "__main__":
    check_hsv(sys.argv[1] if len(sys.argv) > 1 else "/tmp/test_floor_plan.png")
