"""查看二值化结果."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import cv2

from fengshui.floor_plan.preprocess import preprocess_image


def debug_binary(image_path: str):
    processed = preprocess_image(image_path)
    binary = processed["binary"]
    cv2.imwrite("/Users/wangxinqi/zq/fengshui_master/backend/.test_plans/debug_binary_raw.png", binary)
    print(f"binary shape: {binary.shape}")
    print(f"non-zero: {cv2.countNonZero(binary)}")


if __name__ == "__main__":
    debug_binary(sys.argv[1] if len(sys.argv) > 1 else "/tmp/test_floor_plan.png")
