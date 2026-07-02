# 能力調査ギャラリー — Nano Banana 2 Lite

[English](gallery.md)

以下の画像はすべて `ccskill-nanobanana generate` により **Nano Banana 2 Lite**
(`gemini-3.1-flash-lite-image`、1K解像度) で生成したものです。
プロンプトは姉妹プロジェクトの
[ccskill-gptimage ギャラリー](https://github.com/feedtailor/ccskill-gptimage/blob/main/docs/gallery.ja.md)
と同一で、両スキルをジャンル別に比較できます。各画像には JSON メタデータが
[`assets/capability-survey/`](../assets/capability-survey/) に付属しています。

- 26カテゴリ、**26/26 一発成功**（再生成ゼロ）
- 費用: Lite 27枚 ≈ $0.91 + Pro 比較2枚 ≈ $0.27 → **合計 ≈ $1.18（約180円）**
- 注: 一部の画像内に「ccskill gptimage」というクレジットが**作品の中に**
  描かれていますが、これは再利用した元プロンプト自体がその文字を要求している
  ためで、プロンプト忠実性の高さを示すものです。

## Part 1 — 26カテゴリ能力調査 (Lite, 1K)

| | | |
|---|---|---|
| ![01](../assets/capability-survey/categories/01_photorealistic_portrait_woman.jpg) 01 写実ポートレート | ![02](../assets/capability-survey/categories/02_anime_warrior_character.jpg) 02 アニメキャラクター | ![03](../assets/capability-survey/categories/03_watercolor_mountain_landscape.jpg) 03 水彩風景画 |
| ![04](../assets/capability-survey/categories/04_isometric_3d_reading_room.jpg) 04 アイソメ3Dインテリア | ![05](../assets/capability-survey/categories/05_ui_mockup_login_english.jpg) 05 UIモック(英語ログイン) | ![06](../assets/capability-survey/categories/06_ui_mockup_settings_japanese.jpg) 06 UIモック(日本語iOS) ⚡ 参照編集 |
| ![07](../assets/capability-survey/categories/07_infographic_quarterly_revenue.jpg) 07 インフォグラフィック | ![08](../assets/capability-survey/categories/08_flowchart_microservices_architecture.jpg) 08 アーキテクチャ図 | ![09](../assets/capability-survey/categories/09_food_photo_tonkotsu_ramen.jpg) 09 料理写真 |
| ![10](../assets/capability-survey/categories/10_architectural_render_modern_house.jpg) 10 建築レンダリング | ![11](../assets/capability-survey/categories/11_hand_drawn_pen_sketch_tokyo_alley.jpg) 11 ペンスケッチ+水彩 | ![12](../assets/capability-survey/categories/12_comic_4koma_japanese_programmer.jpg) 12 日本語4コマ漫画 ⚡ |
| ![13](../assets/capability-survey/categories/13_logo_abstract_mark_vectra.jpg) 13 ロゴデザイン | ![14](../assets/capability-survey/categories/14_japanese_poster_vertical_tategaki.jpg) 14 日本語縦書きポスター ⚡ | ![15](../assets/capability-survey/categories/15_abstract_generative_ribbons.jpg) 15 抽象アート |
| ![16](../assets/capability-survey/categories/16_daily_morning_kitchen.jpg) 16 日常スナップ | ![17](../assets/capability-survey/categories/17_nature_misty_cedar_forest.jpg) 17 霧の森 | ![18](../assets/capability-survey/categories/18_nature_volcanic_coast_dawn.jpg) 18 長時間露光の海岸 |
| ![19](../assets/capability-survey/categories/19_urban_tokyo_rainy_night_v3.jpg) 19 雨上がりの東京夜景 ⚡ | ![20](../assets/capability-survey/categories/20_vehicle_cafe_racer_motorcycle.jpg) 20 ビンテージバイク | ![21](../assets/capability-survey/categories/21_sports_rock_climbing_action.jpg) 21 スポーツアクション |
| ![22](../assets/capability-survey/categories/22_pet_shiba_inu_autumn.jpg) 22 ペット写真 | ![23](../assets/capability-survey/categories/23_wildlife_red_fox_snow.jpg) 23 野生動物 | ![24](../assets/capability-survey/categories/24_line_drawing_fashion_sketch.jpg) 24 ファッション線画 |
| ![25](../assets/capability-survey/categories/25_sumi_e_heron_ink_wash.jpg) 25 水墨画 | ![26](../assets/capability-survey/categories/26_kids_crayon_doodle_family.jpg) 26 子供のクレヨン画 | |

⚡ = テキスト描画・指示追従のストレステスト

## Part 2 — Lite と Pro の比較

Pro の強み（高密度テキスト・2K解像度）が活きる2カテゴリを
`--model pro --resolution 2K` で再生成して比較:

| カテゴリ | Lite (1K) | Pro (2K) |
|---|---|---|
| 14 縦書きポスター | ![lite](../assets/capability-survey/categories/14_japanese_poster_vertical_tategaki.jpg) | ![pro](../assets/capability-survey/pro-comparison/14_japanese_poster_vertical_tategaki_pro.jpg) |
| 19 東京夜景 | ![lite](../assets/capability-survey/categories/19_urban_tokyo_rainy_night_v3.jpg) | ![pro](../assets/capability-survey/pro-comparison/19_urban_tokyo_rainy_night_v3_pro.jpg) |

## 所見

- **Lite のテキスト描画はコストに対して非常に強力**: 英語UI文言(05)、
  日本語UIラベル(06)、グラフ数値(07)、図のラベル(08)、4コマの吹き出し(12)、
  縦書きタイトル(14)まで正確に描画できた
- **参照画像編集は正確**: カテゴリ06では指示した Wi-Fi 表記のみ変更
  (「MyHome-5G」→「MyHome」)し、iOS設定画面の他の要素は参照画像の通り保持された
- **Lite の限界が見えた領域**: 非常に高密度で小さい看板文字(19)では時折
  文字の乱れが出る。同じシーンの Pro 2K 版でははるかに判読性が高く、
  スキルのモデル選択ガイド（高密度テキスト/高解像度 → `--model pro`）と一致する
- 写実系ジャンル(01, 09, 16〜23)は 1K であれば Pro 級と見分けがつかない品質を
  約1/4の価格で得られる
