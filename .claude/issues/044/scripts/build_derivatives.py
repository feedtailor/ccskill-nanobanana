"""採用した画像から、作例ページ用の派生物を作る（API は呼ばない）

使い方: build_derivatives.py <作例番号 ...>   例: build_derivatives.py 01 03 06
出力先: generated_images/044/final/
"""

import os
import sys
import unicodedata
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

Image.MAX_IMAGE_PIXELS = None
W = Path("generated_images/044")
OUT = W / "final"
OUT.mkdir(parents=True, exist_ok=True)


def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    # macOS のフォント名は分解された文字（NFD）で保存されているため、正規化して探す
    wanted = {
        "mincho": "ヒラギノ明朝 ProN.ttc",
        "gothic": "ヒラギノ角ゴシック W6.ttc",
        "latin": "Helvetica.ttc",
    }[kind]
    font_dir = "/System/Library/Fonts"
    for name in os.listdir(font_dir):
        if unicodedata.normalize("NFC", name) == wanted:
            # 明朝は W6（太い方）を使う。ttc の 0 番が W3、1 番が W6 でない環境でも読めるよう既定は 0
            return ImageFont.truetype(os.path.join(font_dir, name), size)
    raise SystemExit(f"フォントが見つかりません: {wanted}")


def checker(size, cell=28):
    img = Image.new("RGB", size, (255, 255, 255))
    d = ImageDraw.Draw(img)
    for y in range(0, size[1], cell):
        for x in range(0, size[0], cell):
            if (x // cell + y // cell) % 2:
                d.rectangle((x, y, x + cell - 1, y + cell - 1), fill=(206, 206, 206))
    return img


def on_checker(img):
    img = img.convert("RGBA")
    base = checker(img.size).convert("RGBA")
    return Image.alpha_composite(base, img).convert("RGB")


def abox(img):
    """アルファ 16 未満を空とみなした外接矩形（空白部分にはアルファ 1〜5 の画素が残るため）"""
    return img.getchannel("A").point(lambda v: 255 if v >= 16 else 0).getbbox()


def fit_w(img, w):
    return img.resize((w, round(img.height * w / img.width)), Image.LANCZOS)


def fit_h(img, h):
    return img.resize((round(img.width * h / img.height), h), Image.LANCZOS)


def grid(tiles, cols, gap=12, bg=(255, 255, 255)):
    rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
    widths = [max(r[c].width for r in rows if c < len(r)) for c in range(cols)]
    heights = [max(t.height for t in r) for r in rows]
    canvas = Image.new("RGB", (sum(widths) + gap * (cols - 1), sum(heights) + gap * (len(rows) - 1)), bg)
    y = 0
    for r, h in zip(rows, heights):
        x = 0
        for c, t in enumerate(r):
            canvas.paste(t.convert("RGB"), (x, y))
            x += widths[c] + gap
        y += h + gap
    return canvas


def save(img, name, quality=90):
    path = OUT / name
    if name.endswith(".png"):
        img.save(path)
    else:
        img.convert("RGB").save(path, quality=quality)
    print(path, img.size)


def w01():
    raw = Image.open(W / "01/raw.jpg")
    exp = Image.open(W / "01/expanded.jpg")
    save(grid([fit_w(raw, 1200), fit_w(exp, 1200)], 2), "01_compare.jpg")
    save(raw, "01_raw.jpg")
    save(exp, "01_expanded.jpg")
    # 余白に見出しを重ねる
    img = exp.copy()
    d = ImageDraw.Draw(img)
    f = font("mincho", 118)
    d.text((1560, 560), "春の新作、", font=f, fill=(74, 52, 40))
    d.text((1560, 720), "そろいました。", font=f, fill=(74, 52, 40))
    d.text((1566, 900), "季節の練り切り 三種", font=font("mincho", 52), fill=(120, 96, 80))
    save(img, "01_expanded_with_copy.jpg")


SCENES_02 = {  # 番号: (x0, y0, x1, y1) の比率。採用した画像を見て割り出した
    1: (0.03, 0.03, 0.31, 0.27), 2: (0.42, 0.16, 0.62, 0.31), 3: (0.84, 0.06, 1.0, 0.25),
    4: (0.02, 0.38, 0.22, 0.64), 5: (0.22, 0.36, 0.42, 0.64), 6: (0.42, 0.40, 0.60, 0.66),
    7: (0.61, 0.36, 0.81, 0.66), 8: (0.80, 0.36, 0.98, 0.66), 9: (0.05, 0.76, 0.25, 0.99),
    10: (0.33, 0.66, 0.53, 0.98), 11: (0.61, 0.72, 0.77, 0.98), 12: (0.83, 0.70, 0.98, 0.97),
}


# 番号の印を置く位置（比率）。探す対象のすぐ上か横になるよう、全体図を見て1つずつ決めた
BADGES_02 = {
    1: (178 / 1200, 108 / 675), 2: (612 / 1200, 150 / 675), 3: (1095 / 1200, 62 / 675),
    4: (238 / 1200, 372 / 675), 5: (345 / 1200, 270 / 675), 6: (590 / 1200, 272 / 675),
    7: (860 / 1200, 268 / 675), 8: (1080 / 1200, 262 / 675), 9: (185 / 1200, 560 / 675),
    10: (548 / 1200, 548 / 675), 11: (790 / 1200, 528 / 675), 12: (1000 / 1200, 575 / 675),
}


def w02(src_name="02/master_fixed.jpg", tag="2k"):
    src = Image.open(W / src_name)
    over = fit_w(src, 2000)
    d = ImageDraw.Draw(over)
    f = font("latin", 34)
    for n, (bx, by) in BADGES_02.items():
        cx, cy = round(bx * over.width), round(by * over.height)
        d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=(217, 72, 43), outline=(255, 255, 255), width=4)
        tw = d.textlength(str(n), font=f)
        d.text((cx - tw / 2, cy - 19), str(n), font=f, fill=(255, 255, 255))
    save(over, "02_overview.jpg")
    save(fit_w(src, 2000), "02_plain.jpg")
    tiles = []
    for n in (4, 6, 7, 10, 11, 9):
        x0, y0, x1, y1 = SCENES_02[n]
        cx, cy = (x0 + x1) / 2 * src.width, (y0 + y1) / 2 * src.height
        cw = round(src.width * 0.19)
        ch = round(cw * 3 / 4)
        left = min(max(round(cx - cw / 2), 0), src.width - cw)
        top = min(max(round(cy - ch / 2), 0), src.height - ch)
        crop = src.crop((left, top, left + cw, top + ch))
        save(crop, f"02_crop_{tag}_{n:02d}.jpg")
        tiles.append(fit_w(crop, 800))
    save(grid(tiles, 3), f"02_crops_{tag}.jpg")


def w03(src_name="03/master.jpg", tag="2k"):
    src = Image.open(W / src_name)
    save(fit_w(src, 2400), "03_strip.jpg")
    q = src.width // 4
    names = ["spring", "summer", "autumn", "winter"]
    tiles = []
    for i, n in enumerate(names):
        part = src.crop((i * q, 0, (i + 1) * q, src.height))
        save(part, f"03_{tag}_{n}.jpg")
        tiles.append(fit_w(part, 1200))
    save(grid(tiles, 2), "03_panels.jpg")


def w04():
    img = Image.open(W / "04/poster.jpg")
    save(img, "04_poster.jpg")
    save(img.crop((0, round(img.height * 0.84), img.width, img.height)), "04_text_crop.jpg")


def w05():
    save(Image.open(W / "05/infographic.jpg"), "05_infographic.jpg")


def w06():
    save(Image.open(W / "06/sheet.jpg"), "06_sheet.jpg")
    tiles = [fit_w(Image.open(W / f"06/scene{s}.jpg"), 1360) for s in "ABCD"]
    for s in "ABCD":
        save(Image.open(W / f"06/scene{s}.jpg"), f"06_scene{s}.jpg")
    save(grid(tiles, 2), "06_scenes.jpg")


def w07():
    tiles = [fit_h(Image.open(W / f"07/{n}.jpg"), 720) for n in ("label", "can", "yuzu", "lineup")]
    save(grid(tiles, 4), "07_steps.jpg")
    for n in ("label", "can", "yuzu", "lineup"):
        save(Image.open(W / f"07/{n}.jpg"), f"07_{n}.jpg")


def w08():
    master = Image.open(W / "08/master.jpg").convert("RGBA")
    bg = Image.open(W / "08/layer1_wall.jpg").convert("RGBA")
    head = Image.open(W / "08/layer2_headline.png").convert("RGBA")
    bouquet = Image.open(W / "08/layer3_bouquet.png").convert("RGBA")
    text = Image.open(W / "08/layer4_text.png").convert("RGBA")
    Wd, Ht = master.size
    save(master, "08_spring.jpg")
    # 4層の図（背景はそのまま、透過の層は市松模様の上）
    tiles = [fit_w(bg.convert("RGB"), 1200)] + [fit_w(on_checker(l), 1200) for l in (head, bouquet, text)]
    save(grid(tiles, 2), "08_layers.jpg")
    save(on_checker(head), "08_layer_headline.jpg")

    def compose(*layers):
        img = bg.copy()
        for layer, (dx, dy) in layers:
            shifted = Image.new("RGBA", img.size, (0, 0, 0, 0))
            shifted.paste(layer, (dx, dy), layer)
            img = Image.alpha_composite(img, shifted)
        return img

    # 別の配置1: 花を左へ移す（見出しの文字がすべて見える）
    v1 = compose((head, (0, 0)), (bouquet, (-1150, 0)), (text, (1500, 0)))
    # 別の配置2: 見出しの色を変える（アルファはそのまま、色だけ置き換える）
    recolor = Image.new("RGBA", head.size, (200, 85, 61, 255))
    recolor.putalpha(head.getchannel("A"))
    v2 = compose((recolor, (0, 0)), (bouquet, (0, 0)), (text, (0, 0)))
    # 別の配置3: 1:1 に組み直す
    side = Ht
    sq = bg.crop((Wd - side, 0, Wd, Ht)).copy()
    hb = abox(head)
    hcrop = head.crop(hb)
    hs = (side - 160) / hcrop.width
    hsmall = hcrop.resize((round(hcrop.width * hs), round(hcrop.height * hs)), Image.LANCZOS)
    sq.alpha_composite(hsmall, (80, 150))
    bb = abox(bouquet)
    bcrop = bouquet.crop(bb)
    bs = 0.92
    bsmall = bcrop.resize((round(bcrop.width * bs), round(bcrop.height * bs)), Image.LANCZOS)
    by = bb[3] - round((bb[3] - bb[1]) * bs)  # 棚に接する位置を保つ
    sq.alpha_composite(bsmall, ((side - bsmall.width) // 2 + 120, by))
    tb = abox(text)
    sq.alpha_composite(text.crop(tb), (80, tb[1]))
    save(v1, "08_variant_bouquet_left.jpg")
    save(v2, "08_variant_headline_color.jpg")
    save(sq, "08_variant_square.jpg")
    save(grid([fit_h(v1.convert("RGB"), 620), fit_h(v2.convert("RGB"), 620), fit_h(sq.convert("RGB"), 620)], 3), "08_variants.jpg")

    # 夏の花に替えた画像。文言は、背景の層と元の文字の位置を使ってローカルで「夏の花」に替える
    summer = Image.open(W / "08/summer_flowers.jpg").convert("RGBA")
    save(summer, "08_summer_flowers_only.jpg")
    pad = 26
    box = (tb[0] - pad, tb[1] - pad, tb[2] + pad, tb[3] + pad)
    patched = summer.copy()
    patched.paste(bg.crop(box), box[:2])
    d = ImageDraw.Draw(patched)
    line = "夏の花、入荷しました。"
    size = 10
    while True:
        f = font("gothic", size + 2)
        l, t, r, b = d.textbbox((0, 0), line, font=f)
        if r - l > tb[2] - tb[0]:
            break
        size += 2
    f = font("gothic", size)
    l, t, r, b = d.textbbox((0, 0), line, font=f)
    # 元の文字の色（層の不透明な画素の平均）
    px = [p for p in text.crop(tb).getdata() if p[3] > 200]
    color = tuple(round(sum(p[i] for p in px) / len(px)) for i in range(3))
    d.text((tb[0] - l, tb[1] + ((tb[3] - tb[1]) - (b - t)) // 2 - t), line, font=f, fill=color + (255,))
    save(patched, "08_summer.jpg")
    save(grid([fit_w(master.convert("RGB"), 1200), fit_w(patched.convert("RGB"), 1200)], 2), "08_spring_summer.jpg")
    print("文言の位置", tb, "文字の大きさ", size, "色", color)


def w10():
    names = ["annotated.png", "moved.jpg", "night.jpg", "sofa.jpg"]
    tiles = [fit_w(Image.open(W / "10" / n).convert("RGB"), 1360) for n in names]
    save(grid(tiles, 2), "10_grid.jpg")
    save(Image.open(W / "10/base.jpg"), "10_base.jpg")
    for n in names:
        save(Image.open(W / "10" / n).convert("RGB"), "10_" + n.rsplit(".", 1)[0] + ".jpg")


def w11():
    plan = fit_h(Image.open(W / "11/plan.png").convert("RGB"), 900)
    room = fit_h(Image.open(W / "11/room.jpg"), 900)
    save(grid([plan, room], 2), "11_plan_room.jpg")
    save(Image.open(W / "11/room.jpg"), "11_room.jpg")
    save(Image.open(W / "11/plan.png"), "11_plan.png")


def w12():
    d = OUT / "12_stickers"
    d.mkdir(exist_ok=True)
    names = ["cream_soda", "pudding", "napolitan", "siphon_coffee", "hotcake", "morning"]
    trimmed = []
    for i, n in enumerate(names, start=1):
        img = Image.open(W / f"12/s{i}.png").convert("RGBA")
        bbox = img.getchannel("A").point(lambda v: 255 if v >= 16 else 0).getbbox()
        pad = 12
        bbox = (max(bbox[0] - pad, 0), max(bbox[1] - pad, 0), min(bbox[2] + pad, img.width), min(bbox[3] + pad, img.height))
        t = img.crop(bbox)
        t.save(d / f"{n}.png")
        trimmed.append(t)
        print(d / f"{n}.png", t.size)

    def sheet(bg_color):
        cell = 520
        canvas = Image.new("RGBA", (cell * 3, cell * 2), bg_color)
        for i, t in enumerate(trimmed):
            s = min((cell - 80) / t.width, (cell - 80) / t.height)
            t2 = t.resize((round(t.width * s), round(t.height * s)), Image.LANCZOS)
            x = (i % 3) * cell + (cell - t2.width) // 2
            y = (i // 3) * cell + (cell - t2.height) // 2
            canvas.alpha_composite(t2, (x, y))
        return canvas.convert("RGB")

    save(grid([sheet((242, 181, 68, 255)), sheet((34, 37, 42, 255)), sheet((31, 166, 122, 255))], 3), "12_on_colors.jpg")


def w14():
    bub = Image.open(W / "14/bubbles.png").convert("RGBA")
    size = bub.size
    # 背景1: 夏空のグラデーション
    sky = Image.new("RGB", size)
    d = ImageDraw.Draw(sky)
    for y in range(size[1]):
        t = y / size[1]
        d.line((0, y, size[0], y), fill=(round(40 + 120 * t), round(120 + 100 * t), round(220 + 30 * t)))
    # 背景2: 作例03の夏の部分
    strip = Image.open(W / "03/master.jpg")
    q = strip.width // 4
    summer = strip.crop((q + (q - strip.height) // 2, 0, q + (q - strip.height) // 2 + strip.height, strip.height)).resize(size, Image.LANCZOS)
    # 背景3: 濃紺
    navy = Image.new("RGB", size, (20, 33, 61))
    tiles = [on_checker(bub)]
    for bgimg in (sky, summer, navy):
        tiles.append(Image.alpha_composite(bgimg.convert("RGBA"), bub).convert("RGB"))
    save(grid(tiles, 4), "14_bubbles_on_backgrounds.jpg")
    bub.save(OUT / "14_bubbles.png")
    furin = Image.open(W / "14/furin.png")
    save(on_checker(furin), "14_furin_opaque_glass.jpg")


FUNCS = {"01": w01, "02": w02, "03": w03, "04": w04, "05": w05, "06": w06, "07": w07,
         "08": w08, "10": w10, "11": w11, "12": w12, "14": w14}

if __name__ == "__main__":
    for key in sys.argv[1:]:
        FUNCS[key]()
