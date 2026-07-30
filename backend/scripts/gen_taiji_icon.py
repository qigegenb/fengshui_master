"""生成太极图带金光图标 (200x200 PNG, 无圆角, <2MB)。

用于小程序 AppIcon 上传：格式 PNG、尺寸 200x200、文件<2M、不带圆角。
设计：暗色底 + 金色光晕(金光) + 金墨双色太极 + 亮金描边。
"""

import numpy as np
from PIL import Image, ImageDraw

SIZE = 200
CX = CY = 100
R = 66            # 太极半径
HALF = R // 2     # 小圆半径(鱼头)

# 配色
GOLD = (224, 172, 100)   # 金色鱼身 #e0ac64
DARK = (22, 22, 42)      # 墨色鱼身 #16162a
RIM = (247, 215, 148)    # 亮金描边 #f7d794
GLOW = np.array([212, 160, 85], dtype=float)  # 金光 #d4a055


def make_background() -> Image.Image:
    """暗色径向底 + 金色光晕(金光)。"""
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(float)
    dist = np.sqrt((xx - CX) ** 2 + (yy - CY) ** 2)

    # 底色: 中心稍亮的暗紫蓝 -> 四周更暗
    c_center = np.array([0x1e, 0x1e, 0x33], dtype=float)
    c_edge = np.array([0x0a, 0x0a, 0x14], dtype=float)
    t = np.clip(dist / (SIZE * 0.78), 0, 1)[..., None]
    bg = c_center * (1 - t) + c_edge * t

    # 金光: 紧贴太极边缘的亮环 + 外围柔和光晕
    ring = np.exp(-((dist - (R + 2)) ** 2) / (2 * 13 ** 2))
    halo = 0.45 * np.exp(-((dist - (R + 2)) ** 2) / (2 * 38 ** 2))
    intensity = np.clip(ring + halo, 0, 1)[..., None]

    img = bg * (1 - intensity) + GLOW * intensity
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")


def draw_taiji(im: Image.Image) -> None:
    """绘制金墨双色太极(竖直S曲线) + 双鱼眼 + 亮金描边。"""
    d = ImageDraw.Draw(im)
    box = (CX - R, CY - R, CX + R, CY + R)

    # 左半金 / 右半墨
    d.pieslice(box, 90, 270, fill=GOLD)   # 左半圆(金)
    d.pieslice(box, 270, 90, fill=DARK)   # 右半圆(墨)

    # 两个小圆构成 S 曲线: 上小圆全金(金鱼头), 下小圆全墨(墨鱼头)
    top_box = (CX - HALF, CY - R, CX + HALF, CY)
    bot_box = (CX - HALF, CY, CX + HALF, CY + R)
    d.ellipse(top_box, fill=GOLD)
    d.ellipse(bot_box, fill=DARK)

    # 双鱼眼: 金鱼头内墨眼, 墨鱼头内金眼
    er = int(R * 0.16)
    d.ellipse((CX - er, CY - HALF - er, CX + er, CY - HALF + er), fill=DARK)
    d.ellipse((CX - er, CY + HALF - er, CX + er, CY + HALF + er), fill=GOLD)

    # 亮金描边(金边)
    d.ellipse(box, outline=RIM, width=3)


def main() -> None:
    im = make_background()
    draw_taiji(im)
    out = "/Users/wangxinqi/zq/fengshui_master/taiji_icon.png"
    im.save(out, "PNG", optimize=True)

    import os
    size_kb = os.path.getsize(out) / 1024
    print(f"已生成: {out}")
    print(f"尺寸: {im.size[0]}x{im.size[1]}  格式: PNG  大小: {size_kb:.1f} KB")
    assert im.size == (200, 200)
    assert size_kb < 2048, "超过2MB!"
    print("校验: 200x200 ✓  PNG ✓  <2MB ✓  无圆角(方形满幅) ✓")


if __name__ == "__main__":
    main()
