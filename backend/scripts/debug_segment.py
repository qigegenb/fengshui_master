"""调试户型图房间分割的中间结果。

用法：python backend/scripts/debug_segment.py <图片路径>
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import cv2
import numpy as np

from fengshui.floor_plan.preprocess import preprocess_image
from fengshui.floor_plan.rooms import _find_interior_rooms, _filter_room_components, _components_with_min_area


def debug_segment(image_path: str, out_dir: Path | None = None):
    out_dir = out_dir or Path(__file__).resolve().parents[1] / ".test_plans"
    out_dir.mkdir(parents=True, exist_ok=True)

    processed = preprocess_image(image_path)
    binary = processed["binary"]
    gray = processed["gray"]
    h, w = binary.shape

    cv2.imwrite(str(out_dir / "debug_binary.png"), binary)

    # 测试不同 kernel 的 closing
    for k in [5, 11, 15, 21, 31]:
        kernel = np.ones((k, k), np.uint8)
        closed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        cv2.imwrite(str(out_dir / f"debug_closed_k{k}.png"), closed)

        # 简单 flood fill 计数
        flood = closed.copy()
        mask = np.zeros((h + 2, w + 2), np.uint8)
        for sx in range(w):
            for sy in [0, h - 1]:
                if flood[sy, sx] == 0:
                    cv2.floodFill(flood, mask, (sx, sy), 128)
        for sy in range(h):
            for sx in [0, w - 1]:
                if flood[sy, sx] == 0:
                    cv2.floodFill(flood, mask, (sx, sy), 128)
        interior = ((flood == 0).astype(np.uint8)) * 255
        components = _components_with_min_area(interior)
        filtered = _filter_room_components(components, h * w)
        print(f"kernel {k:2d}: 原始连通域 {len(components)} 个，过滤后 {len(filtered)} 个")
        for x, y, bw, bh, area, c in filtered[:10]:
            print(f"  area={area} bbox=({x},{y},{bw},{bh})")

        interior_color = cv2.cvtColor(interior, cv2.COLOR_GRAY2BGR)
        for x, y, bw, bh, area, c in filtered:
            cx, cy = int(c[0]), int(c[1])
            cv2.circle(interior_color, (cx, cy), 5, (0, 0, 255), -1)
            cv2.rectangle(interior_color, (x, y), (x + bw, y + bh), (0, 255, 0), 2)
        cv2.imwrite(str(out_dir / f"debug_interior_k{k}.png"), interior_color)

    # 用 21x21 的 closed 跑原逻辑
    components = _find_interior_rooms(cv2.morphologyEx(binary, cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8)))
    print(f"\n_find_interior_rooms (k=21) 返回 {len(components)} 个")


if __name__ == "__main__":
    debug_segment(sys.argv[1] if len(sys.argv) > 1 else "/tmp/test_floor_plan.png")
