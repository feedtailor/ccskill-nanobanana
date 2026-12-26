"""透過 PNG のアルファの分布を表示する（API は呼ばない）

使い方: alpha_stats.py <画像> [x0 y0 x1 y1]   範囲は 0〜1 の比率（省略時は全体）
"""

import sys

from PIL import Image

path = sys.argv[1]
im = Image.open(path).convert("RGBA")
w, h = im.size
if len(sys.argv) > 2:
    x0, y0, x1, y1 = map(float, sys.argv[2:6])
    im = im.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1)))
hist = im.getchannel("A").histogram()
t = sum(hist)
lo = min(i for i, v in enumerate(hist) if v)
hi = max(i for i, v in enumerate(hist) if v)
print(
    f"{path} {im.size} min={lo} max={hi} "
    f"alpha0={hist[0] / t * 100:.1f}% <16={sum(hist[:16]) / t * 100:.1f}% "
    f"16..239={sum(hist[16:240]) / t * 100:.2f}% >=240={sum(hist[240:]) / t * 100:.1f}%"
)
