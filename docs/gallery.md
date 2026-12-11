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

Examples generated with Nano Banana 2 Lite are on [a separate page](gallery-lite.md).
