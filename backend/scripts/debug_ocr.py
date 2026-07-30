"""调试OCR识别房间标注."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from fengshui.floor_plan.preprocess import preprocess_image
from fengshui.floor_plan.rooms import _ocr_full_image, _ocr_room_labels


def debug_ocr(image_path: str):
    processed = preprocess_image(image_path)
    gray = processed["gray"]
    blocks = _ocr_full_image(gray)
    print(f"OCR blocks: {len(blocks)}")
    for b in blocks:
        print(f"  text='{b['text']}' cx={b['cx']:.0f} cy={b['cy']:.0f}")


if __name__ == "__main__":
    debug_ocr(sys.argv[1] if len(sys.argv) > 1 else "/tmp/test_floor_plan.png")
