"""房间分割与功能识别。"""

import numpy as np
from .center import calc_bounding_rect
from .missing_corner import _point_in_polygon, PALACE_GRID

# 常见房间名池（按面积从大到小的典型顺序）。
# 连通域分割无法真正识别房间功能，按面积排名给出最可能的名称，
# 用户可在户型校正页自行修改。
ROOM_NAME_POOL = ["客厅", "主卧", "次卧", "厨房", "卫生间", "阳台", "书房", "餐厅"]

# OCR 识别户型图上的房间标注文字 → 规范房间名。
# 优先以用户上传户型图上标明的名称为准，未标明才用面积排名命名。
ROOM_KEYWORDS = {
    "客厅": ["客厅", "起居室", "大厅"],
    "主卧": ["主卧"],
    "次卧": ["次卧"],
    "卧室": ["卧室", "睡房", "房间"],
    "厨房": ["厨房"],
    "卫生间": ["卫生间", "洗手间", "浴室", "厕所", "wc"],
    "阳台": ["阳台"],
    "书房": ["书房"],
    "餐厅": ["餐厅", "饭厅"],
    "储物": ["储物", "储藏", "杂物"],
}

# 单字提示：OCR 把词拆散或漏字时，按无歧义单字兜底匹配（如只识别到"阳台"的"阳"）。
# 不收"房""间"这类歧义字（厨房/书房/卧房、卫生间/房间 都会用到）。
ROOM_CHAR_HINTS = {
    "厨": "厨房",
    "卫": "卫生间",
    "阳": "阳台",
    "卧": "卧室",
    "厅": "客厅",
}


def _match_room_keyword(text: str) -> str | None:
    """将 OCR 文本匹配为规范房间名：先整词关键词，后单字提示。"""
    for name, kws in ROOM_KEYWORDS.items():
        for kw in kws:
            if kw in text:
                return name
    for ch, name in ROOM_CHAR_HINTS.items():
        if ch in text:
            return name
    return None


_OCR_AVAILABLE: bool | None = None


def _ocr_available() -> bool:
    """检测 tesseract + 中文语言包 chi_sim 是否可用（缓存结果，避免重复探测）。"""
    global _OCR_AVAILABLE
    if _OCR_AVAILABLE is None:
        try:
            import subprocess
            r = subprocess.run(["tesseract", "--list-langs"], capture_output=True, timeout=10)
            # 不同版本 tesseract 把语言列表输出到 stdout 或 stderr，两者都查
            langs = (r.stdout + r.stderr).decode("utf-8", errors="ignore")
            _OCR_AVAILABLE = "chi_sim" in langs
        except Exception:
            _OCR_AVAILABLE = False
    return _OCR_AVAILABLE


def _run_tesseract(img, psm: int, tsv: bool = False) -> str:
    """直接通过 subprocess 调用 tesseract（比 pytesseract 的临时文件转发更稳定）。

    在 uvicorn 服务进程中 pytesseract 传 numpy 数组会触发其内部临时文件转发异常，
    改为自己写临时 PNG + 传文件路径给 tesseract，输出直接从 stdout 读取。

    Args:
        img: 灰度图 (numpy 数组)
        psm: 页面分割模式 (11=稀疏文本, 6=单一文本块)
        tsv: True 返回 TSV(含坐标), False 返回纯文本
    Returns: TSV 或纯文本字符串；失败返回 ""。
    """
    import cv2
    import subprocess
    import tempfile
    import os
    from pathlib import Path
    # 沙箱进程中 /tmp 对 exec 出的子进程(tesseract)不可见，
    # 临时 PNG 改放工作区内（backend/.ocr_tmp），保证 tesseract 能读到。
    ocr_tmp_dir = Path(__file__).resolve().parents[3] / ".ocr_tmp"
    ocr_tmp_dir.mkdir(parents=True, exist_ok=True)
    fd, tmp_png = tempfile.mkstemp(suffix=".png", dir=str(ocr_tmp_dir))
    try:
        # 用 imencode + Python 文件 I/O 写入（比 cv2.imwrite 在沙箱进程中更可靠）
        ok, buf = cv2.imencode(".png", img)
        if not ok:
            os.close(fd)
            return ""
        with os.fdopen(fd, "wb") as f:
            f.write(buf.tobytes())
        cmd = ["tesseract", tmp_png, "stdout", "-l", "chi_sim", "--psm", str(psm)]
        if tsv:
            cmd.append("tsv")
        result = subprocess.run(cmd, capture_output=True, timeout=60)
        if result.returncode != 0:
            return ""
        return result.stdout.decode("utf-8", errors="ignore")
    except Exception:
        return ""
    finally:
        try:
            os.unlink(tmp_png)
        except Exception:
            pass


def _ocr_room_label(gray, bbox: tuple) -> str | None:
    """对单个房间区域做 OCR，返回匹配到的规范房间名；识别不到返回 None。

    任何异常都静默返回 None（降级为面积排名命名），不影响整体识别流程。
    """
    if gray is None or not _ocr_available():
        return None
    try:
        import cv2

        x, y, w, h = bbox
        # 向内裁剪少许，避免墙体黑线干扰文字识别
        pad = 4
        y0, y1 = max(0, y + pad), min(gray.shape[0], y + h - pad)
        x0, x1 = max(0, x + pad), min(gray.shape[1], x + w - pad)
        if y1 <= y0 or x1 <= x0:
            return None
        crop = gray[y0:y1, x0:x1]
        if crop.size == 0:
            return None
        # 小区域放大以提高 OCR 识别率
        scale = max(1, int(120 / max(1, min(crop.shape[:2]))))
        if scale > 1:
            crop = cv2.resize(crop, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        # 二值化（白底黑字）
        _, thresh = cv2.threshold(crop, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        text = _run_tesseract(thresh, psm=6, tsv=False)
        text = (text or "").lower().replace(" ", "").replace("\n", "")
        for name, kws in ROOM_KEYWORDS.items():
            for kw in kws:
                if kw in text:
                    return name
        return None
    except Exception:
        return None


def _assign_room_names(rooms: list[dict], ocr_labels: list | None = None) -> list[dict]:
    """房间命名：优先采用户型图上 OCR 识别到的标注，未标注的房间按面积排名命名。

    - OCR 识别到重复标注时自动编号（卧室1、卧室2）；
    - 未标注的房间从面积排名名池中取名（跳过已被 OCR 占用的名称）。
    """
    n = len(rooms)
    ocr_labels = list(ocr_labels or [None] * n)
    names: list = [None] * n

    # 1) 先采用户型图上识别到的标注，重复的自动编号
    from collections import Counter
    counts = Counter(l for l in ocr_labels if l)
    cursor: dict = {}
    for i, lab in enumerate(ocr_labels):
        if not lab:
            continue
        if counts[lab] > 1:
            cursor[lab] = cursor.get(lab, 0) + 1
            names[i] = f"{lab}{cursor[lab]}"
        else:
            names[i] = lab

    # 2) 未标注的房间按面积排名命名，跳过已被 OCR 占用的基础名
    used_bases = {nm.rstrip("0123456789") for nm in names if nm}
    unnamed = sorted(
        (i for i in range(n) if not names[i]),
        key=lambda i: rooms[i].get("area", 0),
        reverse=True,
    )
    pool = [p for p in ROOM_NAME_POOL if p not in used_bases]
    bedroom_n = 3
    for rank, idx in enumerate(unnamed):
        if rank < len(pool):
            names[idx] = pool[rank]
        else:
            names[idx] = f"卧室{bedroom_n}"
            bedroom_n += 1

    for i in range(n):
        rooms[i]["name"] = names[i]
    return rooms


def segment_rooms(processed: dict, outline: list[list[int]], annotations: list[dict] | None = None, image_path: str | None = None) -> list[dict]:
    """房间分割 (连通域/watershed) + 功能标注。

    Args:
        processed: 预处理结果
        outline: 外轮廓
        annotations: 用户标注的房间功能
        image_path: 原始图片路径（颜色兜底时需要）
    Returns: [{"name": "主卧", "polygon": [...], "palace": "东方"}, ...]
    """
    # 如果有用户标注, 优先使用
    if annotations:
        return _apply_annotations(annotations, outline, processed)

    # 自动分割: 使用连通域
    return _auto_segment_rooms(processed, outline, image_path)


def _apply_annotations(annotations: list[dict], outline: list[list[int]], processed: dict) -> list[dict]:
    """应用用户标注的房间功能。"""
    rect = calc_bounding_rect(outline)
    cell_w = rect["width"] / 3
    cell_h = rect["height"] / 3

    rooms = []
    for ann in annotations:
        name = ann.get("name", "")
        polygon = ann.get("polygon", [])

        # 计算房间中心
        if polygon:
            cx = sum(p[0] for p in polygon) / len(polygon)
            cy = sum(p[1] for p in polygon) / len(polygon)
        else:
            cx, cy = ann.get("center", [rect["x"] + rect["width"] / 2, rect["y"] + rect["height"] / 2])

        # 确定方位
        col = int((cx - rect["x"]) / cell_w)
        row = int((cy - rect["y"]) / cell_h)
        col = max(0, min(2, col))
        row = max(0, min(2, row))

        palace = ""
        for pname, (prow, pcol) in PALACE_GRID.items():
            if prow == row and pcol == col and pname != "中":
                palace = pname
                break

        rooms.append({
            "name": name,
            "polygon": polygon,
            "center": [round(cx, 2), round(cy, 2)],
            "palace": palace,
        })

    return rooms


def _auto_segment_rooms(processed: dict, outline: list[list[int]], image_path: str | None = None) -> list[dict]:
    """自动房间分割。

    优先用泛洪填充检测被墙体围合的房间内部区域；若墙体未闭合（找不到围合区域），
    回退到墙体结构连通域法。对装修/渲染户型图（墙体颜色分明但二值化失败），
    再用颜色墙兜底。
    """
    binary = processed.get("binary")
    gray = processed.get("gray")
    if binary is None:
        # 无OpenCV, 返回空
        return []

    try:
        import cv2

        # 形态学操作: 闭运算连接断裂墙体，避免泛洪从墙缝泄漏
        kernel = np.ones((5, 5), np.uint8)
        closed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)

        # 优先检测房间内部（泛洪填充），找不到再回退墙体连通域
        components = _find_interior_rooms(closed)
        if not components:
            components = _find_wall_components(closed)

        # 兜底：对装修/渲染户型图，用颜色墙分割
        if len(components) < 3 and image_path:
            color_components = _find_rooms_by_color(processed, outline, image_path)
            if len(color_components) >= len(components):
                components = color_components

        rect = calc_bounding_rect(outline)
        cell_w = rect["width"] / 3
        cell_h = rect["height"] / 3

        rooms = []
        bboxes = []
        for x, y, w, h, area, (cx, cy) in components:
            # 方位判定
            col = int((cx - rect["x"]) / cell_w)
            row = int((cy - rect["y"]) / cell_h)
            col = max(0, min(2, col))
            row = max(0, min(2, row))

            palace = ""
            for pname, (prow, pcol) in PALACE_GRID.items():
                if prow == row and pcol == col and pname != "中":
                    palace = pname
                    break

            rooms.append({
                "name": "",  # 先占位，循环结束后统一命名
                "polygon": [[x, y], [x + w, y], [x + w, y + h], [x, y + h]],
                "center": [round(float(cx), 2), round(float(cy), 2)],
                "palace": palace,
                "area": int(area),
            })
            bboxes.append((x, y, w, h))

        # OCR 识别户型图上的房间标注：有标明则优先采用，识别不到则回退面积排名命名
        ocr_labels = _ocr_room_labels(gray, bboxes)
        return _assign_room_names(rooms, ocr_labels)
    except (ImportError, Exception):
        return []


def _components_with_min_area(img, min_area: int = 500) -> list:
    """连通域分析，返回 [(x, y, w, h, area, (cx, cy)), ...]（已过滤小区域，按面积降序）。"""
    import cv2
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(img)
    out = []
    for i in range(1, num_labels):  # 跳过背景(0)
        x, y, w, h, area = stats[i]
        if area < min_area:
            continue
        out.append((int(x), int(y), int(w), int(h), int(area),
                    (float(centroids[i][0]), float(centroids[i][1]))))
    out.sort(key=lambda c: c[4], reverse=True)
    return out


# 真实住宅一般 3~8 个房间，分割数量上限，避免噪点碎片刷屏
MAX_ROOMS = 8


def _filter_room_components(components: list, img_area: int, rel_threshold: float = 0.01) -> list:
    """过滤房间连通域，剔除家具/文字/墙体碎片并限制数量。

    规则（components 已按面积降序）：
    1. 相对面积阈值：不小于图像面积的 rel_threshold（默认 1%，兜底可放宽，且不小于 500px），
       滤除文字与小家具；
    2. 长宽比：滤除极端细长（长短边 > 5:1）的墙体/走廊碎片；
    3. 包含关系：若某小块的外接框大部分落在某个更大块的外接框内（家具在房间内部），
       视为家具/室内物件剔除——这是区分“家具”与“相邻小房间”的最可靠依据；
    4. 数量上限 MAX_ROOMS（典型住宅 3-8 间）。
    """
    if not components:
        return []
    min_area = max(500, int(img_area * rel_threshold))
    kept = []
    for x, y, w, h, area, c in components:
        if area < min_area:
            continue
        long_side, short_side = max(w, h), max(1, min(w, h))
        if long_side / short_side > 5.0:
            continue
        kept.append((x, y, w, h, area, c))
    if not kept:
        return []

    # 包含关系过滤：从大到小遥个判定，小块被已保留的大块“包含”则视为家具剔除
    rooms: list = []
    for x, y, w, h, area, c in kept:
        contained = False
        for bx, by, bw, bh, barea, _ in rooms:
            ix0, iy0 = max(x, bx), max(y, by)
            ix1, iy1 = min(x + w, bx + bw), min(y + h, by + bh)
            if ix1 > ix0 and iy1 > iy0:
                inter = (ix1 - ix0) * (iy1 - iy0)
                # 小块外接框超 60% 落在大块内，且面积不足大块一半 → 家具
                if inter / max(1, w * h) > 0.6 and area < barea * 0.5:
                    contained = True
                    break
        if not contained:
            rooms.append((x, y, w, h, area, c))
    return rooms[:MAX_ROOMS]


def _find_interior_rooms(closed) -> list:
    """泛洪填充检测被墙体围合的房间内部区域。

    从图像边界所有背景像素泛洪标记外部区域，剩余未被到达的背景像素即被墙围合的房间内部。
    再经 _filter_room_components 剔除家具/文字碎片并限制数量，避免卧室识别过多。
    """
    import cv2
    h, w = closed.shape
    flood = closed.copy()
    mask = np.zeros((h + 2, w + 2), np.uint8)
    border_pts = (
        [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)]
        + [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]
    )
    for sx, sy in border_pts:
        if flood[sy, sx] == 0:
            cv2.floodFill(flood, mask, (sx, sy), 128)
    interior = ((flood == 0).astype(np.uint8)) * 255
    components = _components_with_min_area(interior)
    return _filter_room_components(components, h * w)


def _find_wall_components(closed) -> list:
    """回退方案：墙体结构连通域（墙体未闭合、泛洪找不到房间内部时使用）。

    墙体本身细长，不能用长宽比/碎片过滤，仅做相对面积阈值与数量上限。
    """
    h, w = closed.shape
    min_area = max(500, int(h * w * 0.01))
    return _components_with_min_area(closed, min_area)[:MAX_ROOMS]


def _find_rooms_by_color(processed: dict, outline: list[list[int]], image_path: str) -> list:
    """装修/渲染户型图兜底：综合利用颜色墙和二值化墙线分割房间。

    二值化算法在渲染户型图上会把地板/家具纹理也前景化，导致房间被填死。
    这里利用墙体通常为灰色、低饱和度的特点生成颜色墙掩膜，并叠加经过
    连通域过滤的二值化墙线，最后通过膨胀把门洞封闭，从而分割出房间。
    """
    import cv2
    import numpy as np

    img = cv2.imread(image_path)
    if img is None:
        return []

    h, w = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    s = hsv[:, :, 1].astype(np.int16)
    v = hsv[:, :, 2].astype(np.int16)

    # 二值化墙线：通过连通域过滤去除地板/家具纹理噪点，保留墙线
    binary_wall = processed.get("binary")
    if binary_wall is not None and binary_wall.shape == (h, w):
        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(binary_wall)
        binary_lines = np.zeros((h, w), np.uint8)
        for i in range(1, num_labels):
            area = stats[i, cv2.CC_STAT_AREA]
            if area > 500:  # 保留较大连通域（墙线），去除纹理噪点
                binary_lines[labels == i] = 255
    else:
        binary_lines = np.zeros((h, w), np.uint8)

    wall_mask = binary_lines

    # 用外轮廓把掩膜限制在室内，避免外部背景干扰
    outline_mask = np.zeros((h, w), np.uint8)
    if outline:
        pts = np.array(outline, dtype=np.int32).reshape(-1, 2)
        cv2.fillPoly(outline_mask, [pts], 255)
    if cv2.countNonZero(outline_mask) == 0:
        outline_mask = np.ones((h, w), np.uint8) * 255

    wall_mask = cv2.bitwise_and(wall_mask, outline_mask)

    # 尝试多种膨胀核，取房间数最合理且最多的一组
    best_components: list = []
    for k in [15, 31, 51, 71, 91, 111, 121]:
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        dilated = cv2.dilate(wall_mask, kernel)
        interior = cv2.bitwise_and(cv2.bitwise_not(dilated), outline_mask)
        components = _components_with_min_area(interior, 1000)
        filtered = _filter_room_components(components, h * w, rel_threshold=0.0)
        filtered = filtered[:MAX_ROOMS]
        if len(filtered) > len(best_components):
            best_components = filtered

    if best_components:
        return best_components

    # 若都不理想，返回最小核结果兜底
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
    dilated = cv2.dilate(wall_mask, kernel)
    interior = cv2.bitwise_and(cv2.bitwise_not(dilated), outline_mask)
    components = _components_with_min_area(interior, 1000)
    filtered = _filter_room_components(components, h * w, rel_threshold=0.0)
    return filtered[:MAX_ROOMS]


def _ocr_room_labels(gray, bboxes: list) -> list:
    """OCR 识别户型图上的房间标注文字，按位置匹配到对应房间。

    策略:
    1. 全图稀疏文字 OCR（psm 11），合并相邻文本块后按关键词与坐标匹配房间；
    2. 仍未标注的房间，裁剪该房间区域单独 OCR（psm 6）兜底；
    3. 识别不到的返回 None（调用方回退面积排名命名）。
    """
    n = len(bboxes)
    if gray is None or not _ocr_available():
        return [None] * n
    labels: list = [None] * n
    # 1) 全图稀疏 OCR + 合并 + 按位置匹配
    for m in _ocr_full_image(gray):
        name = _match_room_keyword(m["text"])
        if not name:
            continue
        for j, (x, y, w, h) in enumerate(bboxes):
            if labels[j] is None and x <= m["cx"] <= x + w and y <= m["cy"] <= y + h:
                labels[j] = name
                break
    # 2) 未标注房间裁剪 OCR 兜底
    for j, bbox in enumerate(bboxes):
        if labels[j] is None:
            labels[j] = _ocr_room_label(gray, bbox)
    return labels


def _ocr_full_image(gray) -> list:
    """全图稀疏文字 OCR，返回合并后的文本块 [{text, cx, cy}]（坐标为原图坐标系）。"""
    try:
        import cv2
        h, w = gray.shape[:2]
        # 户型图文字通常偏小，适当放大有利于 OCR，但不再缩小大图
        scale = 1.0
        img = gray
        if max(h, w) < 1200:  # 小图放大 2 倍
            scale = 2.0
            img = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        out = _run_tesseract(img, psm=11, tsv=True)
        if not out:
            return []
        lines = out.strip().split("\n")
        if len(lines) < 2:
            return []
        headers = lines[0].split("\t")
        idx = {name: i for i, name in enumerate(headers)}
        ti, li, toi = idx.get("text"), idx.get("left"), idx.get("top")
        wi, hi = idx.get("width"), idx.get("height")
        if ti is None or li is None:
            return []
        blocks = []
        for line in lines[1:]:
            cols = line.split("\t")
            if len(cols) <= ti:
                continue
            t = cols[ti].strip().lower().replace(" ", "")
            if not t:
                continue
            try:
                blocks.append({
                    "text": t,
                    "x": int(cols[li]) / scale,
                    "y": int(cols[toi]) / scale,
                    "w": int(cols[wi]) / scale,
                    "h": int(cols[hi]) / scale,
                })
            except (ValueError, IndexError, TypeError):
                continue
        return _merge_text_blocks(blocks)
    except Exception:
        return []


def _merge_text_blocks(blocks: list) -> list:
    """合并水平相邻的文本块为完整词组（如 OCR 把"主卧"拆成"主""卧"两块时重新拼合）。"""
    if not blocks:
        return []
    # 按垂直中心聚成行
    blocks = sorted(blocks, key=lambda b: b["y"] + b["h"] / 2)
    rows: list = []
    for b in blocks:
        cy = b["y"] + b["h"] / 2
        placed = False
        for row in rows:
            if abs(cy - row["cy"]) <= max(row["h"], b["h"]) * 0.8:
                row["items"].append(b)
                row["h"] = max(row["h"], b["h"])
                placed = True
                break
        if not placed:
            rows.append({"cy": cy, "h": b["h"], "items": [b]})
    # 行内按 x 排序，合并相邻块
    merged = []
    for row in rows:
        items = sorted(row["items"], key=lambda b: b["x"])
        cur = None
        for b in items:
            if cur is None:
                cur = {"text": b["text"], "x0": b["x"], "x1": b["x"] + b["w"], "cy": row["cy"]}
            elif b["x"] - cur["x1"] <= row["h"] * 1.5:  # 间距小于 1.5 倍字高 → 合并
                cur["text"] += b["text"]
                cur["x1"] = max(cur["x1"], b["x"] + b["w"])
            else:
                merged.append({"text": cur["text"], "cx": (cur["x0"] + cur["x1"]) / 2, "cy": cur["cy"]})
                cur = {"text": b["text"], "x0": b["x"], "x1": b["x"] + b["w"], "cy": row["cy"]}
        if cur is not None:
            merged.append({"text": cur["text"], "cx": (cur["x0"] + cur["x1"]) / 2, "cy": cur["cy"]})
    return merged
