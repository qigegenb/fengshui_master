"""测试真实户型图识别."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from fengshui.floor_plan.recognizer import FloorPlanRecognizer


def test_real(image_path: str):
    recognizer = FloorPlanRecognizer()
    result = recognizer.recognize(image_path, door_direction="南")
    rooms = result.get("rooms", [])
    print(f"识别房间数: {len(rooms)}")
    for r in rooms:
        print(f"  {r['name']}: area={r.get('area', 0)} palace={r.get('palace', '')}")


if __name__ == "__main__":
    test_real(sys.argv[1] if len(sys.argv) > 1 else "/tmp/test_floor_plan.png")
