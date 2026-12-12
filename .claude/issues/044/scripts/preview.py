"""確認用の画像を作る小さな道具（API は呼ばない）

使い方:
    preview.py sheet <出力.jpg> <幅px> <列数> <入力...>      入力を格子状に並べる（透過は市松模様に重ねる）
    preview.py crop  <出力.jpg> <入力> <x0> <y0> <x1> <y1> [最大幅]   0〜1 の比率で切り出す
    preview.py size  <入力...>                              画素数とモードを表示する
"""

import sys
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = None


def checker(size: tuple[int, int], cell: int = 24) -> Image.Image:
    w, h = size
    img = Image.new("RGB", size, (255, 255, 255))
    px = img.load()
    for y in range(h):
        for x in range(w):
            if (x // cell + y // cell) % 2:
                px[x, y] = (204, 204, 204)
    return img


def flatten(img: Image.Image) -> Image.Image:
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA")
        base = checker(img.size)
        base.paste(img, (0, 0), img)
        return base
    return img.convert("RGB")


def sheet(out: str, width: int, cols: int, paths: list[str]) -> None:
    cell_w = width // cols
    tiles = []
    for p in paths:
        img = Image.open(p)
        scale = cell_w / img.width
        img = img.resize((cell_w, max(1, round(img.height * scale))), Image.LANCZOS)
        tiles.append(flatten(img))
    rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
    row_heights = [max(t.height for t in row) for row in rows]
    canvas = Image.new("RGB", (cell_w * cols, sum(row_heights) + 6 * (len(rows) - 1)), (40, 40, 40))
    y = 0
    for row, rh in zip(rows, row_heights):
        for i, t in enumerate(row):
            canvas.paste(t, (i * cell_w, y))
        y += rh + 6
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, quality=88)
    print(out, canvas.size)


def crop(out: str, src: str, x0: float, y0: float, x1: float, y1: float, max_w: int = 1400) -> None:
    img = Image.open(src)
    w, h = img.size
    box = (round(x0 * w), round(y0 * h), round(x1 * w), round(y1 * h))
    part = flatten(img.crop(box))
    if part.width > max_w:
        part = part.resize((max_w, round(part.height * max_w / part.width)), Image.LANCZOS)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    part.save(out, quality=90)
    print(out, "box", box, "->", part.size)


def main() -> None:
    cmd = sys.argv[1]
    if cmd == "sheet":
        sheet(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5:])
    elif cmd == "crop":
        extra = [int(sys.argv[8])] if len(sys.argv) > 8 else []
        crop(sys.argv[2], sys.argv[3], *map(float, sys.argv[4:8]), *extra)
    elif cmd == "size":
        for p in sys.argv[2:]:
            with Image.open(p) as img:
                print(p, img.size, img.mode, f"{Path(p).stat().st_size / 1e6:.2f}MB")


if __name__ == "__main__":
    main()
