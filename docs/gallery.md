# Capability Gallery — Nano Banana 2 Lite

[日本語版](gallery.ja.md)

All images below were generated with **Nano Banana 2 Lite**
(`gemini-3.1-flash-lite-image`, 1K resolution) via `ccskill-nanobanana generate`.
Prompts are identical to the ones used in the sister project's
[ccskill-gptimage gallery](https://github.com/feedtailor/ccskill-gptimage/blob/main/docs/gallery.md),
so the two skills can be compared genre by genre. Each image ships with its JSON
metadata sidecar in [`assets/capability-survey/`](../assets/capability-survey/).

- 26 categories, **26/26 first-try success** (no re-generation)
- Cost: 27 Lite images ≈ $0.91 + 2 Pro comparison images ≈ $0.27 → **total ≈ $1.18**
- Note: a few images contain a "ccskill gptimage" credit **inside the artwork** —
  the reused prompts themselves ask for that text, which demonstrates prompt fidelity.

## Part 1 — 26-Category Capability Survey (Lite, 1K)

| | | |
|---|---|---|
| ![01](../assets/capability-survey/categories/01_photorealistic_portrait_woman.jpg) 01 Photorealistic portrait | ![02](../assets/capability-survey/categories/02_anime_warrior_character.jpg) 02 Anime character | ![03](../assets/capability-survey/categories/03_watercolor_mountain_landscape.jpg) 03 Watercolor landscape |
| ![04](../assets/capability-survey/categories/04_isometric_3d_reading_room.jpg) 04 Isometric 3D interior | ![05](../assets/capability-survey/categories/05_ui_mockup_login_english.jpg) 05 UI mockup (EN login) | ![06](../assets/capability-survey/categories/06_ui_mockup_settings_japanese.jpg) 06 UI mockup (JA iOS) ⚡ reference edit |
| ![07](../assets/capability-survey/categories/07_infographic_quarterly_revenue.jpg) 07 Infographic bar chart | ![08](../assets/capability-survey/categories/08_flowchart_microservices_architecture.jpg) 08 Architecture diagram | ![09](../assets/capability-survey/categories/09_food_photo_tonkotsu_ramen.jpg) 09 Food photography |
| ![10](../assets/capability-survey/categories/10_architectural_render_modern_house.jpg) 10 Architectural render | ![11](../assets/capability-survey/categories/11_hand_drawn_pen_sketch_tokyo_alley.jpg) 11 Pen sketch + watercolor | ![12](../assets/capability-survey/categories/12_comic_4koma_japanese_programmer.jpg) 12 Japanese 4-koma manga ⚡ |
| ![13](../assets/capability-survey/categories/13_logo_abstract_mark_vectra.jpg) 13 Logo design | ![14](../assets/capability-survey/categories/14_japanese_poster_vertical_tategaki.jpg) 14 Japanese tategaki poster ⚡ | ![15](../assets/capability-survey/categories/15_abstract_generative_ribbons.jpg) 15 Abstract art |
| ![16](../assets/capability-survey/categories/16_daily_morning_kitchen.jpg) 16 Lifestyle snapshot | ![17](../assets/capability-survey/categories/17_nature_misty_cedar_forest.jpg) 17 Misty forest | ![18](../assets/capability-survey/categories/18_nature_volcanic_coast_dawn.jpg) 18 Long-exposure seascape |
| ![19](../assets/capability-survey/categories/19_urban_tokyo_rainy_night_v3.jpg) 19 Tokyo rainy night ⚡ | ![20](../assets/capability-survey/categories/20_vehicle_cafe_racer_motorcycle.jpg) 20 Vintage cafe racer | ![21](../assets/capability-survey/categories/21_sports_rock_climbing_action.jpg) 21 Sports action |
| ![22](../assets/capability-survey/categories/22_pet_shiba_inu_autumn.jpg) 22 Pet portrait | ![23](../assets/capability-survey/categories/23_wildlife_red_fox_snow.jpg) 23 Wildlife | ![24](../assets/capability-survey/categories/24_line_drawing_fashion_sketch.jpg) 24 Fashion line drawing |
| ![25](../assets/capability-survey/categories/25_sumi_e_heron_ink_wash.jpg) 25 Sumi-e ink wash | ![26](../assets/capability-survey/categories/26_kids_crayon_doodle_family.jpg) 26 Kid's crayon doodle | |

⚡ = text-rendering / instruction-following stress test

## Part 2 — Lite vs Pro Comparison

Two categories where Pro's strengths matter (dense text, 2K resolution) were
re-generated with `--model pro --resolution 2K`:

| Category | Lite (1K) | Pro (2K) |
|---|---|---|
| 14 Tategaki poster | ![lite](../assets/capability-survey/categories/14_japanese_poster_vertical_tategaki.jpg) | ![pro](../assets/capability-survey/pro-comparison/14_japanese_poster_vertical_tategaki_pro.jpg) |
| 19 Tokyo rainy night | ![lite](../assets/capability-survey/categories/19_urban_tokyo_rainy_night_v3.jpg) | ![pro](../assets/capability-survey/pro-comparison/19_urban_tokyo_rainy_night_v3_pro.jpg) |

## Observations

- **Lite text rendering is remarkably strong** for its cost: English UI copy (05),
  Japanese UI labels (06), chart numerals (07), diagram labels (08), 4-koma
  speech bubbles (12), and a full tategaki title (14) all rendered correctly.
- **Reference-image editing works precisely**: category 06 changed only the
  requested Wi-Fi label ("MyHome-5G" → "MyHome") while preserving the entire
  iOS Settings screen from the reference.
- **Lite's visible limit**: very dense, small signage (19) shows occasional
  glitched characters. The Pro 2K version renders the same scene with far more
  legible signs — matching the model-selection guidance in the skill
  (dense text / high resolution → `--model pro`).
- Photorealistic genres (01, 09, 16–23) are essentially indistinguishable from
  Pro-class output at 1K, at roughly a quarter of the price.
