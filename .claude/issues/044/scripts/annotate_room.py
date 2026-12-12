"""作例10: 部屋の画像に、移動と差し替えの印を描き込む（API は呼ばない）

位置は、生成した画像を目で見て割り出した比率（0〜1）で指定している。
使い方: annotate_room.py <入力.jpg> <出力.png>
"""

import math
import sys

from PIL import Image, ImageDraw

src, out = sys.argv[1], sys.argv[2]
img = Image.open(src).convert("RGB")
W, H = img.size
d = ImageDraw.Draw(img)
BLUE = (20, 90, 255)
RED = (235, 30, 30)
LW = max(6, W // 300)


def dashed_ellipse(cx, cy, rx, ry, color, dashes=36):
    pts = []
    for i in range(dashes * 2):
        a0 = 2 * math.pi * i / (dashes * 2)
        a1 = 2 * math.pi * (i + 1) / (dashes * 2)
        if i % 2 == 0:
            pts.append(((cx + rx * math.cos(a0), cy + ry * math.sin(a0)),
                        (cx + rx * math.cos(a1), cy + ry * math.sin(a1))))
    for p0, p1 in pts:
        d.line((p0, p1), fill=color, width=LW)


def arrow(x0, y0, x1, y1, color):
    d.line(((x0, y0), (x1, y1)), fill=color, width=LW)
    ang = math.atan2(y1 - y0, x1 - x0)
    size = LW * 6
    for da in (math.radians(155), math.radians(-155)):
        d.line(((x1, y1), (x1 + size * math.cos(ang + da), y1 + size * math.sin(ang + da))),
               fill=color, width=LW)


# 椅子（青い破線の丸）
dashed_ellipse(0.239 * W, 0.775 * H, 0.140 * W, 0.225 * H, BLUE)
# 椅子から窓際の床へ（青い矢印）
arrow(0.385 * W, 0.86 * H, 0.80 * W, 0.90 * H, BLUE)
# 木の立方体と花瓶（赤い丸）
d.ellipse((0.475 * W - 0.055 * W, 0.50 * H - 0.175 * H, 0.475 * W + 0.055 * W, 0.50 * H + 0.175 * H),
          outline=RED, width=LW)

img.save(out)
print(out, img.size)
