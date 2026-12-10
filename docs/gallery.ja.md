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

## Nano Banana 2 Lite

Nano Banana 2 Lite で生成した作例です。

| | | |
|---|---|---|
| ![01](../assets/capability-survey/categories/01_photorealistic_portrait_woman.jpg) 01 写実ポートレート | ![02](../assets/capability-survey/categories/02_anime_warrior_character.jpg) 02 アニメキャラクター | ![03](../assets/capability-survey/categories/03_watercolor_mountain_landscape.jpg) 03 水彩風景画 |
| ![04](../assets/capability-survey/categories/04_isometric_3d_reading_room.jpg) 04 アイソメ3Dインテリア | ![05](../assets/capability-survey/categories/05_ui_mockup_login_english.jpg) 05 UIモック(英語ログイン) | ![06](../assets/capability-survey/categories/06_ui_mockup_settings_japanese.jpg) 06 UIモック(日本語iOS) |
| ![07](../assets/capability-survey/categories/07_infographic_quarterly_revenue.jpg) 07 インフォグラフィック | ![08](../assets/capability-survey/categories/08_flowchart_microservices_architecture.jpg) 08 アーキテクチャ図 | ![09](../assets/capability-survey/categories/09_food_photo_tonkotsu_ramen.jpg) 09 料理写真 |
| ![10](../assets/capability-survey/categories/10_architectural_render_modern_house.jpg) 10 建築レンダリング | ![11](../assets/capability-survey/categories/11_hand_drawn_pen_sketch_tokyo_alley.jpg) 11 ペンスケッチ+水彩 | ![12](../assets/capability-survey/categories/12_comic_4koma_japanese_programmer.jpg) 12 日本語4コマ漫画 |
| ![13](../assets/capability-survey/categories/13_logo_abstract_mark_vectra.jpg) 13 ロゴデザイン | ![14](../assets/capability-survey/categories/14_japanese_poster_vertical_tategaki.jpg) 14 日本語縦書きポスター | ![15](../assets/capability-survey/categories/15_abstract_generative_ribbons.jpg) 15 抽象アート |
| ![16](../assets/capability-survey/categories/16_daily_morning_kitchen.jpg) 16 日常スナップ | ![17](../assets/capability-survey/categories/17_nature_misty_cedar_forest.jpg) 17 霧の森 | ![18](../assets/capability-survey/categories/18_nature_volcanic_coast_dawn.jpg) 18 長時間露光の海岸 |
| ![19](../assets/capability-survey/categories/19_urban_tokyo_rainy_night_v3.jpg) 19 雨上がりの東京夜景 | ![20](../assets/capability-survey/categories/20_vehicle_cafe_racer_motorcycle.jpg) 20 ビンテージバイク | ![21](../assets/capability-survey/categories/21_sports_rock_climbing_action.jpg) 21 スポーツアクション |
| ![22](../assets/capability-survey/categories/22_pet_shiba_inu_autumn.jpg) 22 ペット写真 | ![23](../assets/capability-survey/categories/23_wildlife_red_fox_snow.jpg) 23 野生動物 | ![24](../assets/capability-survey/categories/24_line_drawing_fashion_sketch.jpg) 24 ファッション線画 |
| ![25](../assets/capability-survey/categories/25_sumi_e_heron_ink_wash.jpg) 25 水墨画 | ![26](../assets/capability-survey/categories/26_kids_crayon_doodle_family.jpg) 26 子供のクレヨン画 | |
