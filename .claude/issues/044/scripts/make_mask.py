"""マスク画像（白 = 編集する範囲）を作る（API は呼ばない）

使い方:
    make_mask.py rect  <出力.png> <基準画像> <x0> <y0> <x1> <y1>      画素座標の長方形を白くする
    make_mask.py alpha <出力.png> <透過レイヤー.png> <広げる量px> [y の上限px]
        レイヤーのアルファ（16 以上）を白くし、指定した量だけ広げる。
        y の上限を付けると、それより下（花瓶など）は黒のままにする
"""

import sys

from PIL import Image, ImageDraw, ImageFilter

cmd, out = sys.argv[1], sys.argv[2]
if cmd == "rect":
    with Image.open(sys.argv[3]) as base:
        size = base.size
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rectangle(tuple(map(int, sys.argv[4:8])), fill=255)
elif cmd == "alpha":
    layer = Image.open(sys.argv[3]).convert("RGBA")
    grow = int(sys.argv[4])
    mask = layer.getchannel("A").point(lambda v: 255 if v >= 16 else 0)
    if len(sys.argv) > 5:
        y_max = int(sys.argv[5])
        ImageDraw.Draw(mask).rectangle((0, y_max, mask.width, mask.height), fill=0)
    if grow > 0:
        mask = mask.filter(ImageFilter.MaxFilter(grow * 2 + 1))
        if len(sys.argv) > 5:
            ImageDraw.Draw(mask).rectangle((0, int(sys.argv[5]), mask.width, mask.height), fill=0)
else:
    raise SystemExit("rect か alpha を指定してください")
mask = mask.convert("L")
mask.save(out)
white = sum(mask.histogram()[128:]) / (mask.width * mask.height) * 100
print(out, mask.size, f"白 {white:.1f}%")
