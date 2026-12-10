# Examples

[日本語版](gallery.ja.md)

## Nano Banana 3

Examples generated with Nano Banana 3 (the default model). Unless noted, images were generated at 1K. Examples of new features list the options used.

| | | |
|---|---|---|
| ![01](../assets/nb3-examples/01_basic_reading_nook.jpg) 01 Interior photo (4:3) | ![02](../assets/nb3-examples/02_transparent_sticker.jpg) 02 Sticker with transparent background (`--background transparent`; transparent areas shown as a checkerboard) | ![03](../assets/nb3-examples/03_isometric_bakery.jpg) 03 Isometric illustration (`--thinking minimal`) |
| ![04](../assets/nb3-examples/04_svg_poster_preview.jpg) 04 SVG poster (`--task svg`; text is editable in the SVG; image shows the preview) | ![05](../assets/nb3-examples/05_japanese_poster.jpg) 05 Japanese poster (2K) | ![06](../assets/nb3-examples/06_8k_full.jpg) 06 8K landscape (10880×6120, downscaled) |

### Editing and upscaling

Examples 07–09 use image 01 as input.

#### 07 Layer decomposition (`--reference`)

Top left: input. Top right: background. Middle row and bottom left: transparent layers for the armchair, plant, and side table. Bottom right: the layers stacked. Stating the input pixel size (1152×864) in the prompt kept each layer at its original position.

![07 Layer decomposition](../assets/nb3-examples/07_layer_decomposition.jpg)

#### 08 Mask editing (`--reference` and `--mask`)

Left: original. Right: result. Only the masked mug was replaced with a terracotta mug.

![08 Mask editing](../assets/nb3-examples/08_mask_edit_before_after.jpg)

#### 09 Upscaling (`--task upscale`)

1152×864 upscaled to 2304×1728, with the same region cropped from each. Left: the original simply stretched 2×. Right: the upscaled result.

![09 Upscaling](../assets/nb3-examples/09_upscale_crop_compare.jpg)

#### 10 8K at full size

Center of the 8K image from 06, cropped without downscaling.

![10 8K at full size](../assets/nb3-examples/10_8k_center_crop.jpg)

## Nano Banana 2 Lite

Examples generated with Nano Banana 2 Lite.

| | | |
|---|---|---|
| ![01](../assets/capability-survey/categories/01_photorealistic_portrait_woman.jpg) 01 Photorealistic portrait | ![02](../assets/capability-survey/categories/02_anime_warrior_character.jpg) 02 Anime character | ![03](../assets/capability-survey/categories/03_watercolor_mountain_landscape.jpg) 03 Watercolor landscape |
| ![04](../assets/capability-survey/categories/04_isometric_3d_reading_room.jpg) 04 Isometric 3D interior | ![05](../assets/capability-survey/categories/05_ui_mockup_login_english.jpg) 05 UI mockup (EN login) | ![06](../assets/capability-survey/categories/06_ui_mockup_settings_japanese.jpg) 06 UI mockup (JA iOS) |
| ![07](../assets/capability-survey/categories/07_infographic_quarterly_revenue.jpg) 07 Infographic bar chart | ![08](../assets/capability-survey/categories/08_flowchart_microservices_architecture.jpg) 08 Architecture diagram | ![09](../assets/capability-survey/categories/09_food_photo_tonkotsu_ramen.jpg) 09 Food photography |
| ![10](../assets/capability-survey/categories/10_architectural_render_modern_house.jpg) 10 Architectural render | ![11](../assets/capability-survey/categories/11_hand_drawn_pen_sketch_tokyo_alley.jpg) 11 Pen sketch + watercolor | ![12](../assets/capability-survey/categories/12_comic_4koma_japanese_programmer.jpg) 12 Japanese 4-koma manga |
| ![13](../assets/capability-survey/categories/13_logo_abstract_mark_vectra.jpg) 13 Logo design | ![14](../assets/capability-survey/categories/14_japanese_poster_vertical_tategaki.jpg) 14 Japanese tategaki poster | ![15](../assets/capability-survey/categories/15_abstract_generative_ribbons.jpg) 15 Abstract art |
| ![16](../assets/capability-survey/categories/16_daily_morning_kitchen.jpg) 16 Lifestyle snapshot | ![17](../assets/capability-survey/categories/17_nature_misty_cedar_forest.jpg) 17 Misty forest | ![18](../assets/capability-survey/categories/18_nature_volcanic_coast_dawn.jpg) 18 Long-exposure seascape |
| ![19](../assets/capability-survey/categories/19_urban_tokyo_rainy_night_v3.jpg) 19 Tokyo rainy night | ![20](../assets/capability-survey/categories/20_vehicle_cafe_racer_motorcycle.jpg) 20 Vintage cafe racer | ![21](../assets/capability-survey/categories/21_sports_rock_climbing_action.jpg) 21 Sports action |
| ![22](../assets/capability-survey/categories/22_pet_shiba_inu_autumn.jpg) 22 Pet portrait | ![23](../assets/capability-survey/categories/23_wildlife_red_fox_snow.jpg) 23 Wildlife | ![24](../assets/capability-survey/categories/24_line_drawing_fashion_sketch.jpg) 24 Fashion line drawing |
| ![25](../assets/capability-survey/categories/25_sumi_e_heron_ink_wash.jpg) 25 Sumi-e ink wash | ![26](../assets/capability-survey/categories/26_kids_crayon_doodle_family.jpg) 26 Kid's crayon doodle | |
