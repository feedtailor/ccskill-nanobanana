"""作例11: 1LDK の間取り図を描く（API は呼ばない）

使い方: make_plan.py <出力.png> [color]
  color を付けると、部屋を色分けし、文字と方位の記号を描かない（作り直し用）
"""

import sys

from PIL import Image, ImageDraw, ImageFont

out = sys.argv[1]
colored = len(sys.argv) > 2 and sys.argv[2] == "color"

W, H = 1600, 1200
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 30)
small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
WALL = (30, 30, 30)

# 部屋（x0, y0, x1, y1）。北が上
rooms = {
    "ENTRANCE": (100, 100, 600, 350, (228, 228, 228)),
    "BATH": (100, 350, 600, 600, (190, 228, 232)),
    "BEDROOM": (100, 600, 600, 1000, (190, 205, 240)),
    "LIVING / DINING / KITCHEN": (600, 100, 1500, 1000, (250, 238, 190)),
    "BALCONY": (600, 1000, 1500, 1110, (200, 232, 196)),
}
for name, (x0, y0, x1, y1, tint) in rooms.items():
    d.rectangle((x0, y0, x1, y1), fill=tint if colored else "white")

# 壁
def wall(x0, y0, x1, y1, w=14):
    d.line((x0, y0, x1, y1), fill=WALL, width=w)

wall(100, 100, 1500, 100)      # 北
wall(100, 100, 100, 1000)      # 西
wall(1500, 100, 1500, 1000)    # 東
wall(100, 1000, 1500, 1000)    # 南
wall(600, 100, 600, 1000)      # 中央の間仕切り
wall(100, 350, 600, 350)       # 玄関と浴室の間
wall(100, 600, 600, 600)       # 浴室と寝室の間
# ベランダの手すり（細線）
d.line((600, 1110, 1500, 1110), fill=WALL, width=5)
d.line((600, 1000, 600, 1110), fill=WALL, width=5)
d.line((1500, 1000, 1500, 1110), fill=WALL, width=5)

# 扉（壁を白く抜き、開く向きの弧を描く）
def door(x0, y0, x1, y1, arc_box, start, end):
    d.line((x0, y0, x1, y1), fill="white", width=18)
    d.arc(arc_box, start, end, fill=(120, 120, 120), width=3)

door(250, 100, 350, 100, (150, 0, 350, 200), 0, 90)          # 玄関扉（北の壁）
door(600, 190, 600, 290, (500, 190, 700, 390), 270, 360)     # 玄関から居間へ
door(300, 350, 400, 350, (200, 350, 400, 550), 270, 360)     # 玄関から浴室へ
door(600, 660, 600, 760, (500, 660, 700, 860), 270, 360)     # 寝室から居間へ

# 窓（南の壁。水色の二重線）
def window(x0, x1, y=1000):
    d.line((x0, y, x1, y), fill="white", width=18)
    d.line((x0, y - 5, x1, y - 5), fill=(60, 140, 220), width=4)
    d.line((x0, y + 5, x1, y + 5), fill=(60, 140, 220), width=4)

window(200, 500)     # 寝室の窓
window(750, 1400)    # 居間の掃き出し窓（ベランダへ）

# 家具
def furn(box, label, fill=(235, 235, 235)):
    d.rectangle(box, fill=fill, outline=(90, 90, 90), width=3)
    if not colored:
        x0, y0, x1, y1 = box
        tw = d.textlength(label, font=small)
        d.text(((x0 + x1 - tw) / 2, (y0 + y1) / 2 - 12), label, fill=(60, 60, 60), font=small)

furn((880, 115, 1480, 200), "KITCHEN COUNTER")
furn((780, 330, 1040, 490), "DINING TABLE")
for cx, cy in ((830, 295), (990, 295), (830, 525), (990, 525)):   # 椅子4脚
    d.rectangle((cx - 28, cy - 28, cx + 28, cy + 28), fill=(215, 215, 215), outline=(90, 90, 90), width=3)
furn((1010, 850, 1390, 950), "SOFA")
furn((1090, 690, 1310, 780), "LOW TABLE")
furn((130, 690, 400, 960), "DOUBLE BED")
furn((440, 620, 585, 800), "WARD-\nROBE" if False else "WARDROBE")
furn((120, 370, 330, 580), "BATHTUB")

if not colored:
    for name, (x0, y0, x1, y1, _) in rooms.items():
        pos = {
            "ENTRANCE": (390, 215),
            "BATH": (400, 460),
            "BEDROOM": (260, 630),
            "LIVING / DINING / KITCHEN": (800, 610),
            "BALCONY": (980, 1040),
        }[name]
        d.text(pos, name, fill=(20, 20, 20), font=font)
    # 方位
    d.line((1550, 180, 1550, 60), fill=WALL, width=5)
    d.polygon(((1550, 40), (1535, 75), (1565, 75)), fill=WALL)
    d.text((1541, 185), "N", fill=WALL, font=font)

img.save(out)
print(out, img.size)
