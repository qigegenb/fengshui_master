"""优化OCR识别房间标注."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import cv2
import numpy as np

from fengshui.floor_plan.preprocess import preprocess_image
from fengshui.floor_plan.rooms import _ocr_full_image, _run_tesseract


def preprocess_for_ocr(gray):
    """预处理灰度图以提高OCR识别率."""
    # 放大
    scale = 2.0
    img = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    # 高斯模糊去噪
    img = cv2.GaussianBlur(img, (3, 3), 0)
    # 二值化
    _, img = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return img, scale


def debug_ocr2(image_path: str):
    processed = preprocess_image(image_path)
    gray = processed["gray"]

    # 方法1：全图 OCR
    print("=== Method 1: Full image OCR ===")
    blocks = _ocr_full_image(gray)
    for b in blocks:
        print(f"  text='{b['text']}' cx={b['cx']:.0f} cy={b['cy']:.0f}")

    # 方法2：预处理后 OCR
    print("\n=== Method 2: Preprocessed full image OCR ===")
    img, scale = preprocess_for_ocr(gray)
    cv2.imwrite("/Users/wangxinqi/zq/fengshui_master/backend/.test_plans/debug_ocr_preprocessed.png", img)
    text = _run_tesseract(img, psm=11, tsv=True)
    print(text[:1000])

    # 方法3：裁剪每个房间区域单独 OCR
    print("\n=== Method 3: Crop room regions OCR ===")
    # 根据原始图的大致房间位置裁剪
    h, w = gray.shape
    room_regions = [
        ("客餐厅", (700, 300, 400, 350)),
        ("次卧1", (450, 450, 350, 250)),
        ("主卧", (450, 700, 350, 350)),
        ("次卧2", (900, 700, 300, 250)),
        ("厨房", (1100, 300, 250, 250)),
        ("卫生间1", (900, 500, 200, 200)),
        ("卫生间2", (1050, 500, 250, 200)),
        ("卫生间3", (900, 900, 300, 200)),
    ]
    for name, (x, y, bw, bh) in room_regions:
        crop = gray[y:y+bh, x:x+bw]
        if crop.size == 0:
            continue
        img, scale = preprocess_for_ocr(crop)
        text = _run_tesseract(img, psm=6, tsv=False)
        print(f"{name}: '{text.strip()}'")


if __name__ == "__main__":
    debug_ocr2(sys.argv[1] if len(sys.argv) > 1 else "/tmp/test_floor_plan.png")
