# Examples

[日本語版](gallery.ja.md)

## Nano Banana 3

A showcase of Nano Banana 3 (the default model). Every example starts from a short request to Claude Code. Claude handles the design and the sequence of steps behind the request, and each example shows the result. The requests are examples prepared for this showcase.

Each example includes these six items:

- The finished images
- The request given to Claude
- The steps Claude took
- The options used (listed per step; every call used `--model nb3`, which is omitted below, as is `--output`)
- The cost and the number of API calls
- The full prompts (collapsed)

Where a result did not follow the instructions, the example says so.

| No. | Example | What it shows |
|---|---|---|
| 01 | Same request, two results — a wagashi ad photo | Photorealistic product photo; control of composition and copy space |
| 02 | A find-the-details picture in 8K — a harbor morning market | Many placed objects, mask editing, upscaling to 8K |
| 03 | A scroll of four seasons — ultra-wide 8:1 | 8:1 aspect ratio, positions specified across the frame, upscaling to 4K |
| 04 | A vertical Japanese poster — fireworks festival | Japanese typesetting, vertical and horizontal |
| 05 | Diagram — how one sentence becomes an image | A diagram with Japanese text and numbers |
| 06 | From a character sheet to four scenes — the lighthouse-keeper otter | Character consistency through a reference image |
| 07 | Launch kit for a fictional craft soda, "HAMANONE" | Wrapping a label on a curved can, recoloring, partial edits, localization, upscaling to 4K |
| 08 | Turning one ad back into editable parts — a flower shop poster | Layer decomposition, mask editing, upscaling to 8K |
| 09 | Parallax animation from layers — hot-air balloons at dawn | Layer decomposition by depth |
| 10 | Redecorating by drawing on the image | Editing with marks drawn on the input |
| 11 | From a floor plan to a 3D room | Generation that follows a drawn plan |
| 12 | Six transparent stickers and a shop page | Transparent PNG, a series in one style |
| 13 | A flyer in SVG with editable text | SVG with live text |
| 14 | A semi-transparent material — soap bubbles | Semi-transparency in the alpha channel |

## From one sentence to one picture

### 01 Same request, two results — a wagashi ad photo

Left: the result of passing the request as written. Right: the result of the shooting brief Claude expanded from it. Both are first outputs; neither was re-picked.

![01 The request as written (left) and Claude's expanded prompt (right)](../assets/nb3-showcase/01_compare.jpg)

An example with a headline placed in the copy space of the right-hand image. The text is overlaid locally, not generated (Hiragino Mincho).

![01 A headline placed in the copy space](../assets/nb3-showcase/01_expanded_with_copy.jpg)

**Request to Claude** (originally in Japanese)

> I want to announce a new spring product from a wagashi shop. Make a wide photo for the top of the website. Leave room on the right side for text.

**Steps Claude took**

1. Generated from the request as written. Options: `--resolution 2K --aspect 16:9`
2. Expanded the request into a shooting brief (in English) that fixes subject, layout, light, texture, copy space and what to avoid, and generated from it. Options: same as step 1
3. Built a side-by-side comparison, and overlaid the headline "春の新作、そろいました。" ("Our new spring sweets are here.") and, below it, a smaller line "季節の練り切り 三種" ("Seasonal nerikiri, three kinds") in the copy space of the step 2 image (local processing, no API call)

**Results and notes**

- The image from the request as written is already attractive and has space on the right. The difference showed up not in image quality but in whether the specification was carried through
- In the image from the expanded prompt, the black lacquer tray, the three nerikiri sweets, the celadon cup, the cherry twig and the plaster-wall copy space all match the specification

**Cost**: $0.123 (2 API calls)

<details>
<summary>Full prompts</summary>

Step 1 (the request as written, in Japanese)

```text
和菓子屋の春の新作を告知したい。サイトのトップに置く横長の写真を作って。右側に文字を入れる余白がほしい。
```

Step 2 (the prompt Claude expanded)

```text
A photorealistic editorial food photograph for a Japanese confectionery's spring campaign, composed as a wide website hero image. Three nerikiri wagashi sit on a matte black lacquer tray in the left third of the frame: one shaped like a pale pink cherry blossom with a tiny yellow center, one like a fresh green leaf bud, and one white-and-pink gradient dome. Beside the tray stand a small hand-thrown celadon cup of matcha with fine foam and a single cherry blossom twig that casts a soft shadow. The surface is warm unvarnished hinoki wood with visible grain. The right half of the frame is an empty, softly lit sand-beige plaster wall (#E9DFD0), kept completely clean as copy space. Soft morning window light from the upper left, long gentle shadows, natural color. Shot on a medium-format camera with an 80mm lens from slightly above the tray, everything in focus, fine film grain. Visible texture: the matte, slightly grainy surface of the bean paste, tiny tool marks on the petals, the moist sheen of the matcha foam. Avoid: glossy plastic look, HDR, oversaturated pink, text, logos, watermarks.
```

</details>

### 02 A find-the-details picture in 8K — a harbor morning market

An illustration with twelve small scenes and five signs, each placed by position. Below are the overview with numbers marking the scenes, and the same picture without numbers.

![02 Overview with the twelve scenes numbered](../assets/nb3-showcase/02_overview.jpg)

<details>
<summary>Overview without numbers</summary>

![02 Overview without numbers](../assets/nb3-showcase/02_plain.jpg)

</details>

Six regions cropped from the upscaled 8K image (10880×6120), shown reduced.

![02 Six crops from the 8K image](../assets/nb3-showcase/02_crops_8k.jpg)

A crop at actual size from the 8K image (1200×900), not reduced.

![02 A crop at actual size from the 8K image](../assets/nb3-showcase/02_8k_native_fish.jpg)

**Request to Claude** (originally in Japanese)

> Make a morning market in a harbor town into a single picture that rewards looking closely at every detail. Finish in 8K.

**Steps Claude took**

1. Decided the twelve scenes (numbered 1 to 12), the text and positions of five signs, and generated two candidates. Options: `--resolution 2K --aspect 16:9 --thinking high`
2. Cropped out the twelve scenes and five signs from each candidate and checked them. Both candidates had everything, so Claude picked the first, whose scenes and signs are larger and easier to read (local processing, no API call)
3. The front of the takoyaki stall carried four small scribbled-text tags that were not requested. Claude made a mask over that area (about 116×78 px) and replaced them with a plain board with no text. Options: `--reference <selected image> --mask <mask> --resolution 2K`
4. Upscaled to 8K. Options: `--task upscale --reference <step 3 image> --resolution 8K`
5. Added scene numbers to the overview and cut out crops from the 8K image (local processing, no API call)

**Results and notes**

- Outside the mask in step 3, the image changed by 1.15/255 on average. A 2K image (2720×1530) worked as the input for mask editing
- The upscale to 8K took 73 seconds. For this line illustration, lines and text stay crisp even at actual size
- Scene 12 was specified as "a balloon about to slip from the child's hand", but the balloon has already flown away. Four fishing boats were drawn where three were specified. Neither was regenerated
- The 8K image (31.6 MB) is not included in this repository

**Cost**: $0.622 (4 API calls; the upscale to 8K was $0.342)

<details>
<summary>Full prompts</summary>

Step 1 (the picture)

```text
A highly detailed bird's-eye illustration of a morning market in a small Japanese harbor town, drawn in a clean flat-color style with fine dark-brown ink outlines and a warm limited palette (cream #F6EBD9, vermilion #D9482B, teal #2E7F86, mustard #E0A526, navy #243B55). Three-quarter overhead view, everything in sharp focus from front to back, no depth blur.

Layout, back to front: at the top, a calm sea with a white lighthouse on a breakwater at the top right and three small fishing boats; in the middle band, a stone quay lined with about twenty market stalls under striped awnings; at the bottom, a row of old wooden shop houses with tiled roofs along a narrow street.

Place these twelve small scenes clearly, each one only once:
1. top left: a fisherman unloading a crate of silver fish from a boat while a gray heron watches from a mooring post.
2. top center: two children fishing from the quay with a red bucket.
3. top right: the lighthouse keeper hanging laundry beside the lighthouse.
4. middle left: a fish stall with a huge tuna on ice and a calico cat reaching up with one paw.
5. middle, left of center: a vegetable stall with pyramids of daikon, tomatoes and yellow yuzu, and an old woman weighing them on a hanging scale.
6. exact center: a street musician playing an accordion with an open case, and a small crowd of five people.
7. middle, right of center: a flower stall with buckets of sunflowers and a florist wrapping a bouquet.
8. middle right: a takoyaki stall with steam rising and a queue of three customers.
9. bottom left: a postman on a red bicycle ringing his bell at a shiba dog lying in the street.
10. bottom center: a cafe terrace with two people playing shogi and a waiter carrying a tray.
11. bottom, right of center: a painter at an easel painting the harbor, with paint tubes on a stool.
12. bottom right: a child holding a red balloon that is about to slip away, pointing at the sky.

Five stall signs carry exactly this hand-painted Japanese lettering, each used once: "鮮魚", "やさい", "花", "たこ焼き", "喫茶". No other text anywhere. Dozens of townspeople in total, each with a distinct pose and clothing. Crisp edges and rich small details on goods, roof tiles, ropes and crates.
```

Step 3 (fixing the masked area)

```text
Inside the masked area, on the front of the red takoyaki stall counter, replace the small paper strips that carry scribbled writing with a plain red wooden panel decorated with two simple cream horizontal stripes and no text, drawn in the same flat-color style with fine dark-brown ink outlines. Keep everything outside the masked area unchanged.
```

</details>

### 03 A scroll of four seasons — ultra-wide 8:1

A scroll in which one valley changes from spring to summer, autumn and winter, left to right. The aspect ratio is 8:1, and the position of each season was specified by horizontal position across the frame (in percent).

![03 The whole scroll after upscaling to 4K (reduced)](../assets/nb3-showcase/03_strip.jpg)

The four seasons cut apart (top left to bottom right: spring, summer, autumn, winter; reduced).

![03 The four seasons](../assets/nb3-showcase/03_panels.jpg)

A crop at actual size of the spring area from the 4K image (11264×1408), 1200×600.

![03 A crop at actual size from the 4K image](../assets/nb3-showcase/03_4k_native_crop.jpg)

**Request to Claude** (originally in Japanese)

> Make one scroll showing the four seasons of the same valley, changing from left to right.

**Steps Claude took**

1. Fixed the horizontal range of each season (spring 0–25%, summer 25–50%, and so on) and generated two candidates (5632×704). Options: `--resolution 2K --aspect 8:1 --thinking high`
2. Checked the order of seasons and the transitions. Both candidates ran spring, summer, autumn, winter from left to right. The first had hard vertical lines at the season boundaries and the second blended colors gradually, so Claude picked the second (local processing, no API call)
3. Upscaled to 4K (11264×1408). Options: `--task upscale --reference <selected image> --resolution 4K`
4. Cut out the full strip and four panels, one per season (local processing, no API call)

**Results and notes**

- The upscale to 4K took 29 seconds. No major breakup is visible at actual size
- The prompt asked for the same river to flow unbroken through all four seasons, but the river is not visible in the autumn section
- The prompt asked for no outlines and flat color; the result has outlines and soft shading

**Cost**: $0.336 (3 API calls; the upscale to 4K was $0.115)

<details>
<summary>Full prompt</summary>

```text
An ultra-wide panoramic illustration of one continuous river valley in the Japanese countryside, in which the seasons change smoothly from left to right like a picture scroll. Clean flat color shapes with soft gradients and fine detail, no outlines, calm muted palette, everything in focus.

Follow this exact spatial layout along the width:
- x = 0-25% (far left): spring. Cherry trees in full bloom on the riverbank, pale pink petals drifting, light-green rice seedlings in flooded paddies, morning haze.
- x = 25-50%: summer. Deep green rice fields and forest, towering white cumulus clouds, a wooden bridge crossing the river, a child with a straw hat and an insect net.
- x = 50-75%: autumn. Golden rice ready for harvest, rice sheaves drying on racks, red and orange maples on the hillside, persimmons on a bare tree, low warm sunlight.
- x = 75-100% (far right): winter. Deep snow on thatched farmhouses, smoke from a chimney, bare trees, the river edged with ice, a blue dusk sky with the first stars.

The same river flows unbroken through all four parts from left to right, and the same mountain ridge runs along the horizon. Between neighboring seasons the colors blend gradually over a short distance, with no hard border, no panels and no frames. No text.
```

</details>

## Setting type

### 04 A vertical Japanese poster — fireworks festival

A poster with a large vertical headline and small horizontal notices on one sheet.

<img src="../assets/nb3-showcase/04_poster.jpg" width="400" alt="04 Fireworks festival poster">

A crop of the notice text (reduced).

![04 The notice text](../assets/nb3-showcase/04_text_crop.jpg)

**Request to Claude** (originally in Japanese)

> Make a poster for our neighborhood fireworks festival. Set the headline vertically, and include the date, time and place.

**Steps Claude took**

1. Wrote the text first: the headline "納涼 花火の夕べ", the tagline "川風と、二千発。" and three lines of notice. Confirmed with Python's `datetime` that 14 August 2027 is a Saturday
2. Generated two candidates. Options: `--resolution 2K --aspect 3:4`
3. Compared the text character by character. Neither candidate had a typo, and the placement of the vertical comma and full stop was natural. The first had a white border around the edge, so Claude picked the second, which has none (local processing, no API call)

**Results and notes**

- The headline was specified as a heavy Mincho (serif) typeface, but the result looks closer to a heavy Gothic (sans-serif) with slightly varying stroke widths. Mincho was not followed in earlier trials either

**Cost**: $0.130 (2 API calls)

<details>
<summary>Full prompt</summary>

```text
A flat, print-ready Japanese summer fireworks festival poster in a vertical 3:4 format, not a photo of a poster. Style: bold modern graphic illustration with flat shapes and subtle paper grain. A deep indigo night sky (#14213D) with large fireworks in vermilion (#E4572E), gold (#F2B544) and pale cyan (#9BD8E0) bursting in the upper left and center, their reflections on a calm river, small black silhouettes of people in yukata on the riverbank at the bottom, and a low bridge at the left.

Typography, all text in Japanese exactly as quoted, with no other text:
- Main headline set vertically (tategaki, characters stacked from top to bottom) along the right edge, in a very large heavy Mincho typeface in white: "納涼 花火の夕べ"
- To the left of the headline, a shorter vertical line in gold, in a thin Gothic typeface: "川風と、二千発。"
- At the bottom, on a solid indigo band, three horizontal lines in white Gothic type, centered:
"2027年8月14日（土）19:30〜20:30"
"会場　河川敷 特設会場　入場無料"
"雨天の場合は翌日に順延します"

Keep generous margins. The fireworks must not cross the headline.
```

</details>

### 05 Diagram — how one sentence becomes an image

A diagram for a README that explains this skill in four steps. The numbers in it (about 8.5 seconds and about $0.039 at 1K) were taken from the repository's documents.

![05 A four-step diagram](../assets/nb3-showcase/05_infographic.jpg)

**Request to Claude** (originally in Japanese)

> Make a diagram of how this skill works that I can put in the README. Take the numbers from the documents in the repository.

**Steps Claude took**

1. Took the four steps, the speed and cost figures, and the feature list from the skill's documentation (`SKILL.ja.md`) and turned them into the text for the diagram
2. Generated two candidates. Options: `--resolution 2K --aspect 16:9 --thinking high`
3. Compared the text and numbers with their sources. Both candidates had the title, four cards, numbers and five tags as specified, with no typos and no extra text. Claude picked the first, which has calmer colors and margins (local processing, no API call)

**Cost**: $0.202 (2 API calls)

<details>
<summary>Full prompt</summary>

```text
A clean flat infographic in a 16:9 format for a software README, explaining a four-step workflow from left to right. Off-white background (#FAF8F3), banana yellow (#F7C948), charcoal (#22252A) and teal (#1F8A8A). Four rounded cards of equal size in a row, connected by three short arrows. Each card has a simple friendly flat icon above its text: card 1 a speech bubble, card 2 a pencil writing on a sheet of paper, card 3 a paintbrush painting a small landscape picture, card 4 a folder holding a picture file. Under the row of cards, a single row of five small rounded tags.

All text is Japanese exactly as quoted, set in a bold rounded Gothic typeface in charcoal, with no other text:
- Title at the top left, large: "ひとことが、画像になるまで"
- Card 1 heading: "1 依頼する" and inside the speech bubble: "ヒーロー画像がほしい"
- Card 2 heading: "2 Claude がプロンプトを書く" and below it, smaller: "モデルと解像度も選ぶ"
- Card 3 heading: "3 Nano Banana 3 が描く" and below it, smaller: "1K なら約8.5秒・約$0.039"
- Card 4 heading: "4 保存する" and below it, smaller: "画像とメタデータ（JSON）"
- The five tags, left to right: "透過 PNG", "レイヤー分解", "編集できる SVG", "マスク編集", "最大 8K"

Even spacing, generous margins, crisp edges.
```

</details>

## Drawing the same character and the same product, again and again

### 06 From a character sheet to four scenes — the lighthouse-keeper otter

A character sheet was made first, and four picture-book scenes were drawn using it as a reference.

The character sheet (three full-body views on the left, four expressions on the right, the palette along the bottom).

![06 Character sheet](../assets/nb3-showcase/06_sheet.jpg)

The four scenes (top left to bottom right: A inside the lighthouse, B the cape in the morning, C a stormy night, D a snowy afternoon).

![06 Four scenes](../assets/nb3-showcase/06_scenes.jpg)

**Request to Claude** (originally in Japanese)

> Create a lighthouse-keeper sea otter character. Draw four picture-book scenes with the same otter.

**Steps Claude took**

1. Wrote a design brief that fixes colors (HEX) and items down to the fur, cap, pom-pom, scarf, the star on the satchel and the lantern, and generated two character sheets. Claude adopted the first, which shows the satchel's star in all three views. Options: `--resolution 2K --aspect 16:9 --thinking high`
2. Generated the four scenes. A shared preamble preceded each scene's own text, and the character sheet was passed as a reference each time. Options: `--reference <character sheet> --resolution 2K --aspect 16:9`
3. Scene D came back as a framed illustration with paper margins, which did not match the other three. Claude added "draw to the edge of the frame, no margins or border" and regenerated it
4. For each scene, checked the cap, pom-pom, scarf, satchel star, lantern and fur against the sheet one by one (local processing, no API call)

**Results and notes**

- In all four scenes, every checked item matched the character sheet
- Scene A was specified as looking straight down the stairwell, but the view came out from diagonally above
- The prompt asked for five color chips, so of the six designed colors the satchel's teal is not among them
- Scene D before regeneration contained a cat that was not requested

**Cost**: $0.489 (7 API calls, including $0.059 for the first scene D)

<details>
<summary>Full prompts</summary>

Character sheet

```text
A character design sheet for an original picture-book character: a young sea otter who works as a lighthouse keeper. Soft-shaded 2D illustration with clean dark-brown outlines and gentle flat fills, on a plain warm off-white sheet.

Design, kept identical in every view: a round body with chestnut-brown fur (#7A4E2D) and a cream face and chest (#F3E3C8); small black eyes and a dark nose; a navy knit cap (#1F3A5F) with a mustard pom-pom (#E0A526); a vermilion scarf (#D9482B) with one end hanging down the back; a teal canvas satchel (#2E7F86) worn across the body with one white star patch on its flap; a small brass lantern with a warm light carried in one paw.

Layout: on the left, three full-body views in a row at the same scale, standing on a faint ground line: front, side, back. On the right, four head-and-shoulder expressions in a 2x2 grid: happy, surprised, sleepy, determined. Along the bottom, five round color chips showing the palette. No text, no labels, no logos.
```

Shared preamble for the scenes

```text
Image 1 is the character design sheet. Draw the same sea otter character from image 1 in a new picture-book scene, keeping its design exactly: chestnut-brown fur, cream face and chest, navy knit cap with a mustard pom-pom, vermilion scarf, teal satchel with one white star patch, small brass lantern. Use the same illustration style as image 1. Do not copy the sheet layout, the color chips or the plain background. No text.
```

Scene A

```text
Scene: inside the lighthouse at dusk. The otter climbs a spiral iron staircase holding up the lit lantern, seen from above looking down the stairwell. Warm lantern light on the curved white wall, blue evening light from a round window.
```

Scene B

```text
Scene: a bright windy morning on a rocky cape. The otter sits on a wooden crate outside the red-and-white lighthouse eating a rice ball, the satchel still across its body and the unlit lantern at its feet. Seagulls overhead, a sparkling sea, a wide shot with the lighthouse standing tall on one side.
```

Scene C

```text
Scene: a stormy night on the gallery at the top of the lighthouse. The otter, scarf blowing sideways, braces against the wind at the rail and holds the lantern high toward a small fishing boat on huge dark waves, while the great lamp behind sweeps a beam through the rain. Low angle, dramatic.
```

Scene D (after regeneration)

```text
Scene: a quiet snowy afternoon in the keeper's small round room. The otter, cap and scarf still on, is curled in an armchair by an iron stove reading a big book, with the satchel hanging on a hook and the lantern glowing on a side table. Snow falls outside the window. A close, cozy view. Full-bleed illustration that fills the entire frame from edge to edge, with no vignette and no paper border.
```

</details>

### 07 Launch kit for a fictional craft soda, "HAMANONE"

One request was split into nine steps: the label artwork, wrapping it on a can, three flavors, an ad photo, four languages, and upscaling to 4K, all keeping the same product. "HAMANONE" is a fictional product name.

The label artwork, the blank can, the can with the label, and the lineup of three flavors.

![07 From the label to three cans](../assets/nb3-showcase/07_steps.jpg)

The ad photo in Japanese.

![07 The ad photo in Japanese](../assets/nb3-showcase/07_hero_ja.jpg)

The text swapped into four languages (top left: Japanese, top right: English, bottom left: Korean, bottom right: Chinese). The Korean and Chinese texts are translations by Claude and have not been reviewed by a native speaker.

![07 The ad photo in four languages](../assets/nb3-showcase/07_languages.jpg)

**An example of a partial edit.** In the first ad photo, three pieces of fruit that look like lemon slices were drawn instead of the specified yuzu. They were fixed to yuzu by specifying the area with a mask. Top: before. Middle: the masked area. Bottom: after.

![07 Fixing the fruit to yuzu: before, mask, after](../assets/nb3-showcase/07_fruit_fix_before_mask_after.jpg)

A crop at actual size of the 4K image (5440×3060), 1200×900.

![07 A crop at actual size of the 4K image (can labels)](../assets/nb3-showcase/07_4k_crop_label.jpg)

The Japanese text area cut from the 4K image (reduced).

![07 The text area of the 4K image](../assets/nb3-showcase/07_4k_crop_text.jpg)

**Request to Claude** (originally in Japanese)

> Make a full launch kit for a fictional craft soda, "HAMANONE": a label, three flavors, an ad photo, and English, Korean and Chinese versions for overseas.

**Steps Claude took**

1. Generated the flat label artwork. Options: `--aspect 16:9` (1K)
2. Generated a photo of a blank can without a label. Options: `--resolution 2K --aspect 3:4`
3. Wrapped the label on the can. Options: `--reference <can> --reference <label> --resolution 2K --aspect 3:4`
4. Using the can from step 3 as the master, generated a lineup of three flavors (yuzu, shiso, salt lemon), specifying colors by HEX. Options: `--reference <can from step 3> --resolution 2K --aspect 16:9`
5. Wrote the ad copy ("海辺の、ひとやすみ。" and "クラフトソーダ 3つの味、新発売") and generated the ad photo. Options: `--reference <lineup> --resolution 2K --aspect 16:9 --thinking high`
6. Fixed the fruit in the ad photo to yuzu with mask editing, using a mask made with Pillow. The first try used a mask that hugged the fruit's shape; it stayed a lemon slice, so Claude discarded it. The second try widened the mask and rewrote the prompt to say that a yuzu is not a lemon, and was adopted. Options: `--reference <ad photo> --mask <mask> --resolution 2K`
7. Using the fixed ad photo as the reference, swapped the text inside the image into English, Korean and Chinese. Claude wrote the translations and passed them in quotation marks. Options: `--reference <fixed ad photo> --resolution 2K` (no `--aspect`)
8. Upscaled the fixed ad photo to 4K. Options: `--task upscale --reference <fixed ad photo> --resolution 4K`
9. Re-read the label spelling, the colors of the three cans, and the Japanese and translated text in the images one by one, and built the comparison images and crops at actual size (local processing, no API call)

**Results and notes**

- The label spelling (HAMANONE; YUZU SODA / SHISO SODA / SALT LEMON; 350ml), the wrapping on the can, the recoloring of three cans, the cans staying consistent in the ad photo and the Japanese text were all correct on the first try. The swap into three languages also put in the text exactly as given
- On the wrapped can, "350ml" wraps around the side of the can and is partly cut off
- Among the fixed fruit, the whole fruits took the shape of yuzu. The cut face of the halved fruit still looks close to a lemon
- A mask that hugged the object's shape could not swap in a different kind of fruit. It needed a mask wide enough for the replacement, and a description that also said what the object is not
- A procedural mistake: the command that copies the fixed image to its working name stopped at an overwrite prompt without being noticed, so the three language versions were first made from the unfixed image. After redoing the copy and checking the contents, the three versions were regenerated. That waste was $0.184
- The Korean and Chinese texts are translations by Claude. The images were displayed and the text in them checked against the translations, but no native speaker has reviewed them

**Cost**: $1.227 (18 API calls). About $0.687 of that went to the images actually used. The rest went to the three language versions and the 4K version made from the unfixed ad photo, the first fruit edit, and the three language versions affected by the procedural mistake.

<details>
<summary>Full prompts</summary>

Step 1 (label artwork)

```text
Flat print-ready label artwork for a fictional craft soda, as a wide rectangle meant to wrap around a can. It is not a photo and not a mockup. Solid pale yuzu-yellow background (#F4E04D). A band of three hand-drawn navy (#1B2A49) wave lines runs across the lower third. Centered, the brand name in bold rounded navy capital letters: "HAMANONE". Beneath it, in smaller navy letters: "YUZU SODA". At the left end, a small simple line icon of a seashell. At the right end, small navy text: "350ml". Flat colors only, no gradients, no shadows, no other text.
```

Step 2 (blank can)

```text
A photorealistic studio product photograph of one blank matte silver aluminum 350ml beverage can with no label, standing upright in the center on a pale gray seamless backdrop. Even soft light from both sides, a soft contact shadow, the silver lid and pull tab visible. Vertical framing with space around the can. No text, no logos.
```

Step 3 (wrapping; reference image 1 is the can, 2 is the label)

```text
Wrap the label artwork from image 2 around the blank aluminum can in image 1 as a matte printed label covering the can body, leaving the silver lid and the bottom rim exposed. The brand name "HAMANONE" faces the camera and bends naturally with the cylinder, with "YUZU SODA" below it. Add fine cold condensation droplets over the print. Keep the can's position, the backdrop, the lighting and the camera angle of image 1 unchanged. No other text.
```

Step 4 (lineup of three flavors)

```text
Using the can in image 1 as the master, create a product lineup photo of three cans standing side by side on the same pale gray backdrop, evenly spaced, with the same lighting. Left: the original yellow can exactly as in image 1, reading "HAMANONE" and "YUZU SODA". Center: the same design recolored to shiso red-purple (#8E2A5B) with cream lettering, reading "HAMANONE" and "SHISO SODA". Right: the same design recolored to deep teal (#1F7A7A) with cream lettering, reading "HAMANONE" and "SALT LEMON". Keep the wave lines, the seashell icon, "350ml", the typeface and the condensation identical on all three cans. No other text.
```

Step 5 (ad photo)

```text
Create a summer advertising key visual using the three cans from image 1, keeping every label, color and letter exactly as they are. The three cans stand half-buried in crushed ice inside a weathered wooden fish crate on a sunlit harbor quay, in the left 60% of the frame, with a few yuzu slices and shiso leaves on the ice. Behind them, a calm blue sea and a clear pale sky. Bright midday sun from above, sharp sparkling highlights on the ice and droplets. The right 40% of the frame is open sky and sea, kept clean as copy space, carrying this Japanese text in bold navy (#1B2A49) rounded Gothic type: the headline "海辺の、ひとやすみ。" and below it, smaller, "クラフトソーダ 3つの味、新発売". No other text, no logos.
```

Step 6, first try (not adopted)

```text
Replace each lemon slice inside the three masked areas with Japanese yuzu, a small yellow citrus with a thick, bumpy, dimpled rind. Show a halved yuzu in each place, with a thick uneven rind, pale yellow flesh in wide segments and several large seeds on the cut face, and with the dimpled outer skin visible at the edge. Match the bright midday sunlight and the wet, chilled look of the scene. Keep the three cans, their labels, the ice, the green shiso leaves, the wooden crate, the sea, the sky and the Japanese text unchanged, and keep everything outside the masked areas unchanged.
```

Step 6, second try (adopted)

```text
Remove the lemon slices inside the three masked areas and put Japanese yuzu fruit there instead. A yuzu is not a lemon: it is a small, slightly flattened round citrus about the size of a mandarin, with a thick, rough, bumpy and deeply dimpled yellow rind and a small green calyx at the top. In the left masked area: one whole yuzu partly hidden behind the yellow can. In the large front masked area: one whole yuzu showing its bumpy rind and green calyx, and one halved yuzu leaning against it, whose cut face shows a very thick pale rind, a small amount of pale yellow flesh and many large seeds. In the right masked area: one whole yuzu resting on the ice. No lemons, no smooth-skinned fruit, no thin wedges. Fill the rest of each masked area with the same crushed ice and green shiso leaves as the surroundings. Match the bright midday sunlight and the wet, chilled look of the scene. Keep the three cans, their labels, the wooden crate, the sea, the sky and the Japanese text unchanged, and keep everything outside the masked areas unchanged.
```

Step 7 (English)

```text
Localize the Japanese text in this advertisement into English. Replace the headline with "A little break by the sea." and the smaller line below it with "Craft soda. Three new flavors." Use the same weight, color, position and size of type. Keep the cans, their labels, the ice, the crate, the sea, the sky and the lighting identical. Change nothing else.
```

Step 7 (Korean)

```text
Localize the Japanese text in this advertisement into Korean. Replace the headline with "바닷가에서, 잠깐 쉬어가요." and the smaller line below it with "크래프트 소다 3가지 맛 새로 출시". Use the same weight, color, position and size of type. Keep the cans, their labels, the ice, the crate, the sea, the sky and the lighting identical. Change nothing else.
```

Step 7 (Chinese)

```text
Localize the Japanese text in this advertisement into Simplified Chinese. Replace the headline with "海边，小憩片刻。" and the smaller line below it with "手工苏打 三种口味 全新上市". Use the same weight, color, position and size of type. Keep the cans, their labels, the ice, the crate, the sea, the sky and the lighting identical. Change nothing else.
```

</details>

## Splitting, fixing, animating

### 08 Turning one ad back into editable parts — a flower shop poster

A generated poster was split into four layers, only the flowers were swapped for summer flowers, the text line was replaced, and the result was upscaled to 8K.

The spring and summer posters side by side (left: spring; right: summer, with the flowers and the text line below replaced).

![08 Spring and summer](../assets/nb3-showcase/08_spring_summer.jpg)

The four-layer decomposition of the spring poster (top left to bottom right: wall and shelf, headline, bouquet and vase, small text). In the headline layer at top right, "BLOOM" is restored even where the bouquet hid the O.

![08 Four layers](../assets/nb3-showcase/08_layers.jpg)

Other arrangements made by moving layers (bouquet moved left, headline recolored vermilion, recomposed as 1:1).

![08 Three arrangements from moved layers](../assets/nb3-showcase/08_variants.jpg)

A crop at actual size of the 8K image (10880×6120), 1200×900.

![08 A crop at actual size of the 8K image (flowers)](../assets/nb3-showcase/08_8k_crop_flowers.jpg)

The text area cut from the 8K image (reduced).

![08 The text area of the 8K image](../assets/nb3-showcase/08_8k_crop_text.jpg)

**Request to Claude** (originally in Japanese)

> Make a spring poster for a flower shop. I want to swap the flowers later, so split it into layers. Also make a version with summer flowers, and finish in 8K.

**Steps Claude took**

1. Generated two poster candidates and picked the second. Options: `--resolution 2K --aspect 16:9`
2. Split it into four layers, stating the pixel size (2720×1530) in the prompt. Options: `--reference <poster> --resolution 2K --thinking high` (no `--background` or `--aspect`)
3. Stacked the four layers again and measured the difference from the original (5.33/255 on average). Also made three other arrangements by moving layers (local processing, no API call)
4. From the alpha of the bouquet layer (16 and above), took the part above the vase, grew it by 22 pixels and made it the mask (local processing, no API call)
5. Replaced the masked area with summer flowers (sunflowers, delphinium, cosmos). Options: `--reference <poster> --mask <mask> --resolution 2K`
6. Swapping the flowers leaves the text below as "春の花、入荷しました。" ("Spring flowers have arrived."), so Claude replaced the line with "夏の花、入荷しました。" ("Summer flowers have arrived.") using a mask over the text. Options: `--reference <step 5 image> --mask <text mask> --resolution 2K`
7. Upscaled the summer poster to 8K. Options: `--task upscale --reference <summer poster> --resolution 8K`
8. Built the layer figure, the spring and summer comparison and the 8K crops (local processing, no API call)

**Results and notes**

- The decomposition produced all four layers on the first try. The restacked image differs from the original by 5.33/255 on average. The bouquet layer also holds the shadow under the vase
- For both the flower swap and the text swap, the image outside the mask changed by 1 or less on average (0.96/255 and 0.78/255). Both succeeded on the first try
- At actual size in 8K, the flowers look more like smooth paint than a photograph. They are fine at reduced size
- The empty parts of the decomposed layers kept pixels with alpha 1 to 5. Treating alpha below 16 as empty was necessary
- The 8K image (10880×6120) is not included in this repository

**Cost**: $0.841 (7 API calls, one of which returned a spending-cap error and was not billed; the upscale to 8K was $0.342)

<details>
<summary>Full prompts</summary>

Step 1 (poster)

```text
A flat, print-ready 16:9 campaign poster for a flower shop, not a photo of a poster. Back to front: a warm plaster wall in pale apricot (#F3D9C4) with the soft diagonal shadow of a window frame; then a giant bold sans-serif headline in deep green (#1E4D3B) spanning almost the full width: "BLOOM"; then, in front of the headline, a large loose bouquet of spring flowers (pink tulips, white ranunculus, yellow mimosa, eucalyptus) in a matte white ceramic vase, standing right of center on a pale wooden shelf that runs along the bottom, so that the bouquet partly covers the two letters "O"; then a small line of Japanese text at the bottom left in deep green Gothic type: "春の花、入荷しました。" The flowers and the vase are photorealistic, lit by soft daylight from one side, with a soft contact shadow under the vase; the wall and the lettering are flat and graphic. No other text, no logos.
```

Step 2 (four-layer decomposition)

```text
Split this exact poster into 4 pixel-aligned layers for compositing. Every layer must use the same 2720x1530 canvas as the input, and each element must stay at exactly the same pixel coordinates and size as in the input, so that stacking layer 1 at the bottom and layers 2 to 4 on top reproduces the input exactly. Do not move, enlarge, shrink, center, or crop anything. Layer 1: the plaster wall with the window shadow and the wooden shelf only, with the headline, the bouquet, the vase and the small text removed and inpainted. Layer 2: ONLY the giant headline "BLOOM", on transparency, with the parts of the letters hidden behind the bouquet fully restored. Layer 3: ONLY the vase and the bouquet together with the soft contact shadow under the vase, on transparency. Layer 4: ONLY the small Japanese text line "春の花、入荷しました。", on transparency.
```

Step 5 (flower swap)

```text
Replace the spring bouquet inside the masked area with a loose summer bouquet of sunflowers, blue delphinium and white cosmos with green foliage, arranged in the same white ceramic vase and filling a similar outline. Match the soft daylight of the scene. Keep the vase, the shelf, the headline, the wall, the small text and everything outside the masked area unchanged.
```

Step 6 (text swap)

```text
Replace the Japanese text line inside the masked area with this exact text: "夏の花、入荷しました。" Use the same deep green color, the same Gothic typeface, the same size and the same left edge and baseline as the original line, on the same pale wooden shelf surface. Keep everything outside the masked area unchanged.
```

</details>

### 09 Parallax animation from layers — hot-air balloons at dawn

A picture with four planes at different depths was split into four layers and animated by moving each layer by a different amount.

![09 The dawn balloon picture](../assets/nb3-showcase/09_master.jpg)

The four layers arranged diagonally (from the back: sky and mountains, three hot-air balloons, hilltop and hut, foreground flowers and branch).

![09 The four layers, exploded](../assets/nb3-showcase/09_exploded.jpg)

The result (640×360, 24 frames).

![09 Parallax animation](../assets/nb3-showcase/09_parallax_640.gif)

Three frames of the animation side by side.

![09 Three frames](../assets/nb3-showcase/09_frames.jpg)

**Request to Claude** (originally in Japanese)

> Make a single picture like the title screen of an adventure game. Also turn it into an animation with depth.

**Steps Claude took**

1. Designed a picture with four depth planes so that it splits cleanly, with no people or animals, and generated two candidates. Claude picked the second, where the hill is small and the foreground grass is a clearly separate dark band (1344×756). Options: `--aspect 16:9`
2. Split it into four layers, stating the pixel size in the prompt. Options: `--reference <selected image> --thinking high`
3. Enlarged each layer to 110%, made 24 frames that move the layers sideways in the ratio 0.12, 0.38, 0.72, 1.0 from back to front, and built a GIF. Also made the exploded view (local processing, no API call)

**Results and notes**

- The decomposition produced all four layers on the first try; the restacked image differs from the original by 3.15/255 on average
- The hut's dome was specified as copper, but came out green with verdigris. It was not regenerated
- The first subject was a floating island with a stone tower. It might recall an existing work, so it was replaced with hot-air balloons and redone. The cost of that first subject (about $0.266) is included in the cost below
- The GIF is 640×360, 24 frames, 96 colors, 1.8 MB

**Cost**: $0.531 (8 API calls, two of which returned a spending-cap error and were not billed). The adopted hot-air balloon version accounts for $0.265.

<details>
<summary>Full prompts</summary>

Step 1 (the picture)

```text
A 16:9 key art illustration of an original scene, a dawn balloon festival over a wide valley, in a clean stylized digital illustration style with soft gradients and crisp silhouettes, built from four clearly separated depth planes with open air between them. Plane 1, far background: a huge pale-gold and peach dawn sky with thin layered clouds, a low sun, and a distant range of blue-violet mountains above a misty valley floor. Plane 2, middle distance: three large hot-air balloons floating at different heights in the left and center of the frame, each with its own pattern: vermilion and cream vertical stripes, teal with small white stars, and mustard with navy chevrons, each carrying a small wicker basket. Plane 3, near: a grassy hilltop at the lower right with a small round weather station hut with a copper dome, a brass telescope on a tripod, and a tall pole flying a line of colorful signal flags. Plane 4, closest foreground: tall wildflowers and grasses along the bottom edge and a birch branch with leaves entering from the top left corner, larger and darker than everything else. No people, no animals. Everything sharp, no depth blur, no text.
```

Step 2 (four-layer decomposition)

```text
Split this exact illustration into 4 pixel-aligned depth layers for 2.5D parallax. Every layer must use the same 1344x756 canvas as the input, and each element must stay at exactly the same pixel coordinates and size as in the input. Do not move, enlarge, shrink, center, or crop anything. Layer 1: the dawn sky, the clouds, the sun, the distant mountains and the misty valley only, with the balloons, the hilltop, the hut, the telescope, the flag pole, the wildflowers and the birch branch removed and inpainted. Layer 2: ONLY the three hot-air balloons with their baskets, on transparency. Layer 3: ONLY the grassy hilltop with the weather station hut, the telescope and the flag pole with its signal flags, on transparency. Layer 4: ONLY the foreground wildflowers and grasses and the birch branch, on transparency.
```

</details>

### 10 Redecorating by drawing on the image

The room image was also generated from scratch for this example. Claude drew circles and an arrow on a generated room image and passed that image to the edit as the instruction.

Top left: the image with marks drawn on it. Top right: the chair and floor lamp moved. Bottom left: the night version. Bottom right: the reupholstered sofa.

![10 The marks and three edit results](../assets/nb3-showcase/10_grid.jpg)

**Request to Claude** (originally in Japanese)

> Move the chair in this living room to the window and add a floor lamp. I'd also like to see it at night, and with the sofa reupholstered.

**Steps Claude took**

1. Generated a photo of the room. Options: `--resolution 2K --aspect 16:9`
2. Looked at the image to locate the chair and the side table, circled the chair with a dashed blue circle, drew a blue arrow to the floor by the window, and circled the wooden cube and its vase in red. Claude displayed the marked image and checked the positions before passing it on (local processing, no API call)
3. Following the marks, moved the chair and replaced the cube and vase with a floor lamp. Options: `--reference <marked image> --resolution 2K`
4. From the step 3 result, made the night image. Options: `--reference <step 3 image> --resolution 2K`
5. From the step 3 result, made the reupholstered sofa image. Options: `--reference <step 3 image> --resolution 2K`

**Results and notes**

- On the first try, the chair moved to the window, the cube and vase became an arched brushed-brass floor lamp, and all drawn marks disappeared. The night image and the reupholstered sofa were also first tries, and the furniture positions and shapes were kept
- In the generated room, a vase stood on the cube, so the red circle surrounds the vase too, and the prompt adds "replace the cube and the vase" and "leave only the floor and rug where the chair was"

**Cost**: $0.235 (4 API calls)

<details>
<summary>Full prompts</summary>

Step 1 (the room photo)

```text
A photorealistic interior photograph of a calm Japanese-modern living room in the late morning. Back wall: pale plaster, with a low oak sideboard on one side and a large window with sheer linen curtains on the other, sunlight falling across an oak floor. Center: a three-seat sofa in cobalt blue fabric facing a low round travertine coffee table on a cream wool rug. In the foreground on the side away from the window: a cognac leather lounge chair with a tubular steel frame, angled toward the table. Beside the sofa: a plain wooden cube side table with a ceramic vase of dried pampas grass. Eye-level view from the room's entrance, 28mm lens, everything sharp, natural colors, no people, no text.
```

Step 3 (move the chair, add the floor lamp)

```text
Move the cognac leather lounge chair inside the dashed blue circle to the sunlit spot on the floor by the window where the blue arrow points, angled inward toward the coffee table, and leave only the bare floor and rug where the chair used to be. Replace the wooden cube side table and its vase, circled in red, with an arched brushed-brass floor lamp with a white shade. Remove all drawn marks completely and match the room's daylight and shadows. Keep the sofa, the rug, the coffee table, the sideboard, the curtains, the walls, the floor and the camera angle unchanged.
```

Step 4 (night)

```text
Change the time to night. The room is lit only by the brass floor lamp, which casts a warm pool of light on the sofa and the rug; the window shows a dark blue evening sky; no ceiling lights. Keep every piece of furniture, its position, the camera angle and the framing identical. Change nothing else.
```

Step 5 (reupholstered sofa)

```text
Reupholster the cobalt blue sofa in warm terracotta boucle (#C86D49), keeping the same shape, cushions and position. Keep the lounge chair, the floor lamp, the rug, the coffee table, the curtains, the daylight and the camera angle identical. Change nothing else.
```

</details>

### 11 From a floor plan to a 3D room

A floor plan drawn by Claude in code was passed as a reference, and the room was turned into a 3D illustration that follows the plan. Left: the plan. Right: the result.

![11 The floor plan and the 3D room](../assets/nb3-showcase/11_plan_room.jpg)

**Request to Claude** (originally in Japanese)

> Design a 1LDK floor plan and turn it into a 3D image with furniture. South-facing windows, Scandinavian style.

**Steps Claude took**

1. Designed a 1LDK layout and drew a plan (1600×1200) with Pillow, showing walls, doors, windows, furniture positions with English names, and a compass mark (local processing, no API call)
2. Generated two candidates with the plan as the reference. Options: `--reference <plan> --resolution 2K --aspect 4:3 --thinking high`
3. Compared the room positions, the direction of the windows and balcony, and the furniture positions with the plan, and picked the second, which has more depth (local processing, no API call)

**Results and notes**

- Both candidates follow the plan. The entrance, bathroom and bedroom run down the west side from the top, the living area is on the east, and the balcony is on the south, without mirroring. The positions of the sink, the dining table with four chairs, the low table, the sofa, the bed, the wardrobe and the bathtub also match. The plan's text and compass mark did not appear in the picture
- Items not in the plan were added (a basin and toilet in the bathroom, a shelf at the entrance, a window in the east wall, a houseplant, a chair on the balcony)

**Cost**: $0.207 (2 API calls)

<details>
<summary>Full prompt</summary>

```text
Image 1 is an architectural floor plan drawn as a simple diagram, with north at the top. Turn it into a detailed isometric 3D cutaway illustration of the same apartment, seen from above the south side, with the walls cut at half height so that every room is visible. Follow the floor plan exactly: the same room shapes, wall positions, doors, windows and balcony, and place each piece of furniture where its rectangle is drawn in the plan (sofa, low table, dining table with four chairs, kitchen counter, double bed, wardrobe, bathtub). Scandinavian style: pale birch floors, white walls, light gray textiles, a few green plants, warm pendant lamps. Soft daylight enters through the south windows. A clean, finely detailed 3D illustration on a plain light-gray background. Do not draw the labels, the compass mark or any text.
```

</details>

## Getting results in a ready-to-use form

### 12 Six transparent stickers and a shop page

Six stickers were made as PNGs with transparent backgrounds and placed on a sample HTML shop page.

The stickers on yellow, charcoal and green backgrounds.

![12 Stickers on three backgrounds](../assets/nb3-showcase/12_on_colors.jpg)

The sample shop page on a light background and on a dark background.

| Light background | Dark background |
|---|---|
| ![12 The shop page (light)](../assets/nb3-showcase/12_page_light.jpg) | ![12 The shop page (dark)](../assets/nb3-showcase/12_page_dark.jpg) |

**Request to Claude** (originally in Japanese)

> Make six retro coffee-shop stickers with transparent backgrounds. Also put together a sample shop page.

**Steps Claude took**

1. Decided six subjects and their text (cream soda, pudding, Napolitan spaghetti, siphon coffee, hotcakes, morning set) and generated the first one as the style master. Options: `--background transparent --aspect 1:1`
2. Generated the other five with the first as the reference. A shared preamble was followed by each subject's own text. Options: `--reference <first sticker> --background transparent --aspect 1:1`
3. Measured the alpha distribution, treated alpha below 16 as empty and trimmed the margins. Built a shop page (HTML and CSS) with the six stickers, and captured it with headless Chrome on a light and a dark background (local processing, no API call)

**Results and notes**

- All six were usable on the first try. The style, outline weight, white border and banner design match, and the text has no errors
- Fully transparent pixels were 62–74%, and semi-transparent pixels about 0.3% (the outline). No checkerboard pattern or colored fringe appeared
- The sample page's HTML is not included in this repository (only the captured screens)

**Cost**: $0.276 (6 API calls)

<details>
<summary>Full prompts</summary>

First sticker (the style master)

```text
A die-cut vinyl sticker of a retro Japanese coffee-shop cream soda: a tall glass of emerald-green melon soda with a scoop of vanilla ice cream and a red cherry on top, drawn in a nostalgic flat illustration style with bold dark-brown outlines, a slightly off-register print texture and a limited palette (emerald #1FA67A, cream #FFF1D6, cherry red #D7263D, mustard #F2B544, brown #4A2C2A). Below the glass, a small cream banner with the Japanese text "クリームソーダ" in rounded brown Gothic letters. Surrounded by a thick even white die-cut contour. Crisp edges, generous margin on all sides, isolated on a transparent background. No cast shadow.
```

Shared preamble for the other five

```text
Image 1 is the style master. Draw a new die-cut vinyl sticker in exactly the same illustration style, outline weight, print texture, palette, banner design and thick even white die-cut contour as image 1, but with a different subject. Do not copy the cream soda. Crisp edges, generous margin on all sides, isolated on a transparent background. No cast shadow.
```

Subject text (pudding)

```text
Subject: a firm custard pudding with dark caramel on top, whipped cream and a red cherry, on a small footed silver dish. Banner text: "プリン"
```

Subject text (Napolitan spaghetti)

```text
Subject: a plate of Napolitan spaghetti with green pepper and sausage, with a fork resting on the plate. Banner text: "ナポリタン"
```

Subject text (siphon coffee)

```text
Subject: a glass siphon coffee maker with a small flame under it. Banner text: "サイフォン珈琲"
```

Subject text (hotcakes)

```text
Subject: a stack of two thick hotcakes with a square of butter and dripping syrup. Banner text: "ホットケーキ"
```

Subject text (morning set)

```text
Subject: a thick slice of toast with a boiled egg in an egg cup and a small coffee cup. Banner text: "モーニング"
```

</details>

### 13 A flyer in SVG with editable text

A flyer for a letterpress printing workshop was made as an SVG with editable text. The next-month version with a changed date and a recolored version were made without calling the API.

From the left: the May version, the June version, and a recolored June version.

![13 May, June, and recolored June](../assets/nb3-showcase/13_flyer_variants.jpg)

**Request to Claude** (originally in Japanese)

> Make a flyer for a letterpress printing workshop in a format where I can fix the date later. Also prepare next month's version in the same design.

**Steps Claude took**

1. Decided five lines of text (headline, subheading, date, details, price) and the typefaces (Zen Old Mincho, Noto Sans JP), and generated the SVG. Confirmed with Python's `datetime` that 15 May 2027 is a Saturday. Options: `--task svg --aspect 3:4`
2. Read the SVG and checked that the five lines of text are present as `<text>` (local processing, no API call)
3. Made the June version by rewriting the date `<text>` (19 and 20 June 2027, Saturday and Sunday), and a recolored version that replaced five vermilion values with teal (local processing, no API call)
4. Converted the three versions to PNG and placed them side by side (local processing, no API call)

**Results and notes**

- The SVG came back on the first try. All five lines are present as `<text>`, the typefaces are as specified (loaded through an `@import` from Google Fonts), there are 13 `<g>` groups (with names such as `layer-headline` and `layer-date`), and two embedded images
- The letterpress machine illustration is an embedded image, so it stays vermilion in the recolored version (only the circles, stripes, subheading and price circle turn teal)
- The full-width space in the details line had become a half-width space
- The SVG is 10.3 MB and is not included in this repository. Only the converted images are shown here

**Cost**: $0.152 (1 API call)

<details>
<summary>Full prompt</summary>

```text
A layered flyer in a vertical 3:4 format with live editable text layers, for a letterpress printing workshop. Two-color print look on warm off-white paper (#F5EFE4): vermilion (#D9482B) and ink navy (#1B2A49). Clean imagery on its own layers: large overlapping circles and stripes as a geometric background in the upper half, and in the lower half a simple flat illustration of a tabletop letterpress machine, a tray of metal type and a few printed cards.

Editable text, each on its own text layer, exactly as quoted and nothing else:
- headline, large, navy, font "Zen Old Mincho" bold: "はじめての活版印刷"
- subheading, vermilion, font "Noto Sans JP" medium: "名刺づくり体験教室"
- date line, navy, font "Noto Sans JP": "2027年5月15日（土）・16日（日）"
- details line, navy, smaller, font "Noto Sans JP": "各日 10:00 / 14:00（約90分）　定員 各回6名"
- price badge, white text on a vermilion circle, font "Noto Sans JP" bold: "参加費 3,500円"
```

</details>

### 14 A semi-transparent material — soap bubbles

The original subject was a glass wind chime, but the glass could not be rendered semi-transparent, so the subject was changed to soap bubbles.

The soap bubbles over four backgrounds: a checkerboard, a summer sky, the summer section of example 03, and navy. The background shows through the film.

![14 Soap bubbles over four backgrounds](../assets/nb3-showcase/14_bubbles_on_backgrounds.jpg)

A record of the wind chime whose glass came back opaque. No checkerboard shows through inside the globe, which is how you can tell the glass is opaque.

<img src="../assets/nb3-showcase/14_furin_opaque_glass.jpg" width="400" alt="14 The wind chime with opaque glass">

**Request to Claude** (originally in Japanese)

> Make a glass wind chime as a material you can see through.

**Steps Claude took**

1. Generated a glass wind chime with a transparent background. Options: `--background transparent --resolution 2K --aspect 3:4`
2. Measured the alpha distribution (the share of pixels with alpha from 16 up to but not including 240). The glass was gray at alpha 255, which means opaque (local processing, no API call)
3. Moved the semi-transparency instruction to the start and regenerated. Options: same as step 1
4. Regenerated once more with a short prompt close to the official example. Options: `--background transparent --aspect 3:4`
5. Changed the subject to soap bubbles and generated. Options: `--background transparent --aspect 1:1`
6. Measured the bubbles' alpha distribution and placed them over four backgrounds (local processing, no API call)

**Results and notes**

- The wind chime's glass came back opaque all three times. Semi-transparent pixels (alpha 16–239) were only 0.5–0.7% within the globe in the first two tries, and 0.4% of the whole image in the third
- The soap bubbles had 28% semi-transparent pixels on the first try. A thin film came out semi-transparent, but a glass vessel could not be reproduced
- The resolution is 1K, not the 2K originally planned

**Cost**: $0.198 (4 API calls, including $0.160 for the three wind chime attempts)

<details>
<summary>Full prompts</summary>

Wind chime (first try)

```text
A Japanese glass wind chime (furin): a clear hand-blown glass globe painted with two small red goldfish and a few blue water lines, a thin cord, and a long pale-blue paper strip hanging below, swaying slightly. The glass is semi-transparent in the alpha channel, so that whatever is placed behind it shows through, with only its thin bright highlights, its rim and the painted goldfish clearly visible; the cord and the paper strip are opaque. Crisp edges, generous margin on all sides, isolated on a transparent background. No cast shadow.
```

Wind chime (second try)

```text
A transparent-background asset whose glass is semi-transparent in the alpha channel: a Japanese glass wind chime (furin). The clear hand-blown glass globe must have low alpha, around 20 to 40 percent opacity, across its whole body, so that any backdrop placed behind it shows through the glass. Only the thin bright highlights, the rim, two small painted red goldfish and a few blue water lines on the globe are fully opaque. A thin cord and a long pale-blue paper strip hang below the globe; the cord and the paper strip are opaque. Crisp edges, generous margin on all sides, isolated on a transparent background. No cast shadow.
```

Wind chime (third try)

```text
A Japanese glass wind chime (furin) with two small painted red goldfish, a thin cord and a pale-blue paper strip, the glass globe semi-transparent in the alpha channel.
```

Soap bubbles

```text
Three large soap bubbles of different sizes floating in the air, each a thin iridescent film with soft rainbow reflections and one bright highlight, semi-transparent in the alpha channel so that whatever is placed behind them shows through the film.
```

</details>

## About this showcase

- Generated: 2026-12-11 to 2026-12-12
- Model: Nano Banana 3 (`--model nb3`; model ID `gemini-nano-banana-3`)
- Cost: 70 API calls in total, for an estimated cost of about $5.57 (three of the calls returned a monthly spending-cap error and are estimated to have cost nothing). This includes candidates not chosen, regenerations, the subject that was dropped (09) and the procedural mistake (07). Costs are estimates from the token counts in the generation log and public prices ($30 per million image output tokens, $7.50 for text and thinking, $1.50 for input)
- Images: shown as JPEGs (the 09 animation is a GIF) reduced to 1200 px wide or less. The original 8K and 4K images (for example, the 8K image of 02 is 31.6 MB) are not in this repository. Crops described as at actual size have not been reduced
- Product name: "HAMANONE" is fictional. A web search run twice on 2026-12-11 found no beverage with the same name. This is not a trademark search
- Translations: the Korean and Chinese versions in 07 are translations by Claude. No native speaker has reviewed them
- Prompts: the full text is in the collapsed section of each example. Text to appear inside an image is passed in quotation marks

Examples generated with Nano Banana 2 Lite are on [a separate page](gallery-lite.md).
