"""OpenCV 预处理: 灰度、二值化、去噪、轮廓提取。"""

import numpy as np


def preprocess_image(image_path: str) -> dict:
    """预处理户型图图片。

    Returns: {
        "gray": ndarray,
        "binary": ndarray,
        "edges": ndarray,
        "contours": list,
        "width": int,
        "height": int,
    }
    """
    try:
        import cv2
    except ImportError:
        return {
            "gray": None,
            "binary": None,
            "edges": None,
            "contours": [],
            "width": 0,
            "height": 0,
            "error": "opencv not installed",
        }

    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Cannot read image: {image_path}")

    height, width = img.shape[:2]

    # 灰度化
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 去噪 (高斯模糊)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # 二值化 (自适应阈值)
    binary = cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV, 11, 2
    )

    # 边缘检测 (Canny)
    edges = cv2.Canny(blurred, 50, 150)

    # 轮廓提取
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    return {
        "gray": gray,
        "binary": binary,
        "edges": edges,
        "contours": contours,
        "width": width,
        "height": height,
        "bgr": img,  # 保留原图供颜色/纹理分割兜底
    }
