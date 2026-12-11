# 作例

[English](gallery.md)

## Nano Banana 3

Nano Banana 3（既定のモデル）で生成した作例です。特に記さないものは 1K で生成しています。新しい機能の作例には、使ったオプションを添えています。

| | | |
|---|---|---|
| ![01](../assets/nb3-examples/01_basic_reading_nook.jpg) 01 室内の写真（4:3） | ![02](../assets/nb3-examples/02_transparent_sticker.jpg) 02 透過背景のステッカー（`--background transparent`。透過した部分を市松模様で表示） | ![03](../assets/nb3-examples/03_isometric_bakery.jpg) 03 アイソメトリックのイラスト（`--thinking minimal`） |
| ![04](../assets/nb3-examples/04_svg_poster_preview.jpg) 04 SVG のポスター（`--task svg`。文字は SVG 上で編集できる。画像はプレビュー） | ![05](../assets/nb3-examples/05_japanese_poster.jpg) 05 日本語のポスター（2K） | ![06](../assets/nb3-examples/06_8k_full.jpg) 06 8K の風景（10880×6120 を縮小） |

### 編集と拡大の作例

07〜09 は 01 の画像を入力にしています。

#### 07 レイヤー分解（`--reference`）

左上が入力、右上が背景、中段と左下が椅子・植物・テーブルの透過レイヤー、右下がそれらを重ねた結果です。プロンプトに入力の画素数（1152×864）を書くと、各レイヤーが元の位置にそろいました。

![07 レイヤー分解](../assets/nb3-examples/07_layer_decomposition.jpg)

#### 08 マスク編集（`--reference` と `--mask`）

左が元の画像、右が結果です。マスクで指定したマグだけを、テラコッタ色のマグに替えています。

![08 マスク編集](../assets/nb3-examples/08_mask_edit_before_after.jpg)

#### 09 拡大（`--task upscale`）

1152×864 を 2304×1728 に拡大し、同じ範囲を切り出して並べています。左は元の画像を単純に 2 倍へ引き伸ばしたもの、右が拡大の結果です。

![09 拡大](../assets/nb3-examples/09_upscale_crop_compare.jpg)

#### 10 8K の等倍表示

06 の 8K 画像の中央を、縮小せずに切り出したものです。

![10 8K の等倍表示](../assets/nb3-examples/10_8k_center_crop.jpg)

Nano Banana 2 Lite で生成した作例は、[別のページ](gallery-lite.ja.md)に掲載しています。
