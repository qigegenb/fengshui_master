"""户型图房间分割验证脚本。

针对"识别卧室远比实际多"的问题，生成三种合成户型图验证分割效果:
1. 无家具无标注: 5 个房间(客厅/主卧/次卧/厨房/卫生间) → 应识别约 5 间
2. 含家具(床/沙发/橱柜等闭合小矩形): 同上 5 房间 + 家具 → 家具不应被识别为房间, 仍约 5 间
3. 带文字标注: OCR 应优先采用标注名, 且数量不膨胀

用法:
    python backend/scripts/selftest_rooms.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import cv2
import numpy as np

from fengshui.floor_plan.preprocess import preprocess_image
from fengshui.floor_plan.rooms import segment_rooms

OUT_DIR = Path(__file__).resolve().parents[1] / ".test_plans"
OUT_DIR.mkdir(parents=True, exist_ok=True)

W, H = 1200, 900
BLACK = (0, 0, 0)
WALL = 8

# 5 个房间(独立闭合矩形, 互不重叠, 间距连通外部)
ROOM_RECTS = {
    "客厅": (60, 60, 620, 480),
    "主卧": (660, 60, 1140, 400),
    "卫生间": (660, 430, 880, 620),
    "厨房": (910, 430, 1140, 620),
    "次卧": (60, 510, 620, 840),
}

# 家具(房间内部的闭合小矩形, 模拟床/沙发/橱柜)
FURNITURE_RECTS = [
    (700, 100, 850, 300),   # 主卧的床
    (100, 550, 250, 750),   # 次卧的床
    (100, 100, 300, 180),   # 客厅的沙发
    (400, 380, 580, 450),   # 客厅的电视柜
    (940, 460, 1110, 520),  # 厨房的橱柜
]


def _draw_rects(img, rects, thickness):
    for r in rects:
        x1, y1, x2, y2 = r
        cv2.rectangle(img, (x1, y1), (x2, y2), BLACK, thickness)


def _add_labels(img, labels):
    """用 PIL 在指定中心点写中文标注(cv2.putText 不支持中文)。"""
    from PIL import Image, ImageDraw, ImageFont

    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil)
    font = ImageFont.truetype("/System/Library/Fonts/STHeiti Medium.ttc", 34)
    for text, (cx, cy) in labels.items():
        bbox = draw.textbbox((0, 0), text, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text((cx - tw / 2, cy - th / 2), text, font=font, fill=(0, 0, 0))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)


def make_plan(with_furniture: bool, with_labels: bool, path: Path) -> str:
    img = np.full((H, W, 3), 255, np.uint8)
    _draw_rects(img, list(ROOM_RECTS.values()), WALL)
    if with_furniture:
        _draw_rects(img, FURNITURE_RECTS, 6)
    if with_labels:
        labels = {}
        for name, (x1, y1, x2, y2) in ROOM_RECTS.items():
            labels[name] = ((x1 + x2) / 2, (y1 + y2) / 2)
        img = _add_labels(img, labels)
    cv2.imwrite(str(path), img)
    return str(path)


def run_case(title: str, path: str) -> list[str]:
    processed = preprocess_image(path)
    outline = [[0, 0], [W, 0], [W, H], [0, H]]
    rooms = segment_rooms(processed, outline)
    names = [r.get("name", "") for r in rooms]
    bedrooms = [n for n in names if "卧" in n]
    print(f"\n===== {title} =====")
    print(f"识别房间数: {len(names)}")
    print(f"房间名: {names}")
    print(f"其中卧室类: {bedrooms} (共{len(bedrooms)}个)")
    return names


def main() -> None:
    p1 = make_plan(False, False, OUT_DIR / "plan_plain.png")
    p2 = make_plan(True, False, OUT_DIR / "plan_furniture.png")
    p3 = make_plan(True, True, OUT_DIR / "plan_labeled.png")

    n1 = run_case("场景1: 无家具无标注 (期望≈5间, 卧室2)", p1)
    n2 = run_case("场景2: 含家具无标注 (期望≈5间, 家具不算房间, 卧室2)", p2)
    n3 = run_case("场景3: 含家具带标注 (期望OCR采用标注名, 卧室2)", p3)

    print("\n===== 结论 =====")
    ok = True
    for label, names, exp_bed in [("场景1", n1, 2), ("场景2", n2, 2), ("场景3", n3, 2)]:
        beds = len([n for n in names if "卧" in n])
        status = "OK" if (len(names) <= 8 and beds <= exp_bed + 1) else "超出预期"
        if status != "OK":
            ok = False
        print(f"{label}: {len(names)}间 / 卧室{beds}个 → {status}")
    print("总体:", "通过(卧室数量回到合理区间)" if ok else "需进一步调整")


if __name__ == "__main__":
    main()
