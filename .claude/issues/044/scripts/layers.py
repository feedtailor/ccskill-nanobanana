"""レイヤーを扱う道具（API は呼ばない）

使い方:
    layers.py stack <出力.png> <背景> <層1> <層2> ...          下から順に重ねる
    layers.py diff <画像A> <画像B> [マスク.png inside|outside]   画素の差の平均（0〜255）。マスクの白い側/黒い側だけでも測れる
    layers.py parallax <出力の接頭辞> <幅px> <コマ数> <背景> <層1> <層2> <層3>
        奥行きに応じて層を左右に動かしたコマを <接頭辞>_NN.png に書き出す
    layers.py exploded <出力.jpg> <幅px> <背景> <層1> ...      層を斜めにずらして並べた分解図
"""

import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageStat

Image.MAX_IMAGE_PIXELS = None


def stack(paths: list[str]) -> Image.Image:
    base = Image.open(paths[0]).convert("RGBA")
    for p in paths[1:]:
        layer = Image.open(p).convert("RGBA")
        if layer.size != base.size:
            raise SystemExit(f"寸法が違います: {p} {layer.size} != {base.size}")
        base = Image.alpha_composite(base, layer)
    return base


def diff(a_path: str, b_path: str, mask_path: str | None = None, side: str = "outside") -> None:
    a = Image.open(a_path).convert("RGB")
    b = Image.open(b_path).convert("RGB")
    if a.size != b.size:
        raise SystemExit(f"寸法が違います: {a.size} != {b.size}")
    d = ImageChops.difference(a, b).convert("L")
    if mask_path:
        m = Image.open(mask_path).convert("L").point(lambda v: 255 if v > 127 else 0)
        if side == "outside":
            m = ImageChops.invert(m)
        mean = ImageStat.Stat(d, m).mean[0]
        print(f"差の平均（マスクの{'外側' if side == 'outside' else '内側'}）: {mean:.2f}/255")
    else:
        print(f"差の平均: {ImageStat.Stat(d).mean[0]:.2f}/255")


def parallax(prefix: str, width: int, frames: int, paths: list[str]) -> None:
    layers = [Image.open(p).convert("RGBA") for p in paths]
    w, h = layers[0].size
    scale = 1.10
    big = [l.resize((round(w * scale), round(h * scale)), Image.LANCZOS) for l in layers]
    # 奥の層ほど小さく、手前の層ほど大きく動かす（px。拡大後の画像に対する量）
    depth = [0.12, 0.38, 0.72, 1.0][: len(big)]
    max_shift = (big[0].width - w) / 2 - 2
    out_h = round(h * width / w)
    for i in range(frames):
        t = math.sin(2 * math.pi * i / frames)
        frame = Image.new("RGBA", (w, h), (0, 0, 0, 255))
        for layer, dz in zip(big, depth):
            x = round((big[0].width - w) / 2 + t * max_shift * dz)
            y = round((big[0].height - h) / 2)
            part = layer.crop((x, y, x + w, y + h))
            frame = Image.alpha_composite(frame, part)
        frame.convert("RGB").resize((width, out_h), Image.LANCZOS).save(f"{prefix}_{i:02d}.png")
    print(f"{frames} コマを書き出しました: {prefix}_NN.png ({width}x{out_h})")


def exploded(out: str, width: int, paths: list[str]) -> None:
    n = len(paths)
    tile_w = round(width * 0.62)
    tiles = []
    for p in paths:
        im = Image.open(p).convert("RGBA")
        tile_h = round(im.height * tile_w / im.width)
        im = im.resize((tile_w, tile_h), Image.LANCZOS)
        # 透過部分が分かるよう、薄い板と枠を付ける
        card = Image.new("RGBA", im.size, (255, 255, 255, 60))
        card = Image.alpha_composite(card, im)
        ImageDraw.Draw(card).rectangle((0, 0, tile_w - 1, tile_h - 1), outline=(255, 255, 255, 230), width=3)
        tiles.append(card)
    step_x = (width - tile_w - 40) // (n - 1)
    step_y = round(tiles[0].height * 0.22)
    height = tiles[0].height + step_y * (n - 1) + 40
    canvas = Image.new("RGBA", (width, height), (34, 37, 42, 255))
    for i, t in enumerate(tiles):
        x = 20 + i * step_x
        y = 20 + (n - 1 - i) * step_y
        shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rectangle((x + 10, y + 12, x + t.width + 10, y + t.height + 12), fill=(0, 0, 0, 110))
        canvas = Image.alpha_composite(canvas, shadow.filter(ImageFilter.GaussianBlur(10)))
        canvas.alpha_composite(t, (x, y))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out, quality=90)
    print(out, canvas.size)


def main() -> None:
    cmd = sys.argv[1]
    if cmd == "stack":
        img = stack(sys.argv[3:])
        img.save(sys.argv[2])
        print(sys.argv[2], img.size)
    elif cmd == "diff":
        diff(*sys.argv[2:6])
    elif cmd == "parallax":
        parallax(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5:])
    elif cmd == "exploded":
        exploded(sys.argv[2], int(sys.argv[3]), sys.argv[4:])


if __name__ == "__main__":
    main()
