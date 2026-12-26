# Prompting Guide — Nano Banana 3 (gemini-nano-banana-3)

nb3 is this skill's default model. Use this guide whenever the model is nb3.
Each technique names its source. Official Google pages are cited by key.
Findings from people outside Google are marked "community report". [T] marks
trials run with this CLI on 2026-12-10 and 2026-12-12. Almost all community reports and every
[T] result come from a single run, so treat them as hints, not rules. Costs
for [T] are estimates from the token counts and the published prices.

Official sources:

- [CG] [The ultimate Nano Banana 3 prompting guide](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana) - Google Cloud Blog, 2026-12-08
- [AS] [Nano Banana image generation](https://ai.google.dev/gemini-api/docs/image-generation) - Gemini API docs
- [VB] [Image generation best practices](https://docs.cloud.google.com/gemini/platform/models/capabilities/gemini-image-generation-best-practices) - Google Cloud docs
- [VT] [Transparent images](https://docs.cloud.google.com/gemini/platform/models/capabilities/transparent-images) - Google Cloud docs
- [MC] [Nano Banana 3 model card](https://deepmind.google/models/model-cards/nano-banana-3/) - Google DeepMind

Community reports are listed at the end ([R1]–[R10]).

## nb3, lite, or pro

- Only nb3 can do transparent backgrounds, layer decomposition, layered SVG,
  upscaling, and mask editing, and only nb3 goes up to 8K. [AS]
- A 1K image is priced the same as lite ($0.0336), but nb3 charges more for
  input and thinking tokens, and thinks at `medium` by default. [AS] In one
  trial with the same prompt, a 1K image took 8.5 s and cost about $0.039 on
  nb3 (759 thinking tokens), versus 3.8 s and about $0.034 on lite. [T]
- In that trial, nb3 drew only the objects named in the prompt, while lite
  added a bookshelf and other items that were not asked for. [T]
- Use lite when speed matters most, such as many quick drafts.
- Reported areas where Pro does better (community reports): photographic skin
  texture (nb3 skin can look plastic) [R4][R10], shallow depth of field (nb3
  tends to keep the background sharp) [R4][R7][R8], and conversion into
  textured painting media such as pencil or watercolor [R9]. Each source is a
  single trial or an impression.

## Prompt Basics

Write a narrative scene, not keywords. Formula [CG]:

`[Subject] + [Action] + [Location/context] + [Composition] + [Style/specs]`

```
A matte ceramic espresso cup with a thin gold rim, steam rising from fresh
crema, resting solidly on a travertine counter in morning window light. Low
angle, cup in the left third with clean space on the right for copy.
```

- For realism, write a photographer's brief: camera, lens, film stock, light,
  imperfect texture, and a short avoid list. [CG]
  "Shot on a medium-format 6x7 film camera, 105mm lens, warm 400-speed color
  negative film, natural window light. Visible skin pores, natural fabric
  weave, and creases. Avoid: airbrushed skin, HDR, CGI sheen, stock-photo posing."
- Describe what you want, not what you don't: "empty cobblestone street"
  rather than "no cars". Negatives are fine for clean exclusions ("no logos, no
  watermarks") and removals ("remove the mug"). [CG]
- State context and intent ("a minimalist skincare wordmark logo for frosted
  glass packaging" beats "a logo"). Build complex scenes back to front:
  background, then midground, then foreground. [VB]
- Placement can be specified in detail. 12 scenes and 5 signs, each with a
  position, all appeared in both of two trials. In an 8:1 image, left-to-right
  order given as percentages was right both times. [T]

## Four Habits [CG]

1. **End every edit with a keep clause.** Name what must stay identical:
   "Keep the architecture, lighting, rug, and camera angle unchanged. Change
   nothing else."
2. **Target one unambiguous element.** Point by position ("the pendant lamp on
   the left"), reference number ("image 2"), or a colored mark drawn on the
   image ("circled in red"). Use a mask when surrounding pixels must stay locked.
3. **Turn on the dedicated mode and say it in the prompt too.** Use
   `--background transparent`, `--task svg`, or `--task upscale` instead of
   relying on prompt text alone.
4. **Branch from an approved master, then upscale last.** Draft at 1K–2K,
   branch variants in 1–2 steps from the best master instead of long chains,
   and upscale at the end.

## Thinking Level and Resolution

| `--thinking` | Use for [AS][VB] |
|---|---|
| `minimal` | Fast drafts, simple edits, edits that must keep the background fixed |
| `medium` (default) | Normal generation and everyday edits |
| `high` | Dense multilingual text, multi-object layouts, layer decomposition, multi-object cutouts |

- Higher levels add latency and thinking tokens. [AS] In one trial with the
  same prompt, `minimal` took 6.8 s (about $0.037) and `high` took 16.4 s
  (about $0.052, 2,409 thinking tokens). In that trial `high` garbled the
  small sign text ("FRESH BREOD"), so `high` is not always better. [T]
- Use `--resolution 2K` for dense text or fine texture. [VB]
- Measured sizes and times at 16:9 [T]:

  | `--resolution` | Size | Time | Cost (approx.) |
  |---|---|---|---|
  | `2K` | 2720×1530 | 16 s | $0.056 |
  | `4K` | 5440×3060 | 24 s | $0.12 |
  | `8K` | 10880×6120 | 43 s | $0.35 |

  The 8K size matches Google's docs. Viewed at full size, the 8K image's fine
  detail looked somewhat flat; whether it was upscaled internally could not be
  told from the image. `--aspect 1:4` at 1K gave 512×2048. Other sizes: 1K
  16:9 = 1344×756, 2K 3:4 = 1752×2336, 2K 8:1 = 5632×704. [T]
- Google's announcement and guide describe 1K and 2K as native and 4K/8K as
  upscaled [CG], while the API also accepts `4K`/`8K` as a generation size
  [AS]. Following habit 4, approve the image at 1K–2K, then run
  `--task upscale`.
- 4K/8K, layer decomposition, and SVG can take several minutes. [AS]

## Editing: Prompt, Sketch, or Mask

Pick the lightest control that works: a prompt for color, material, or finish
swaps; a sketch drawn on the image to show placement; a mask when products,
faces, or layout must stay locked. [CG]

Prompt edit — `[Change] + [Target] + [Material/color details] + [Keep clause]` [CG]:
```
Reupholster the cobalt sofa in this Milanese design gallery in warm terracotta
bouclé (#C86D49) and swap the green marble plinth for honed travertine. Keep
the amber Murano glass lamp, glass vessels, terrazzo floor, daylight, and
camera angle identical.
```

Sketch edit — `[Annotated image] + [Meaning of each mark] + [Remove all marks] + [Keep clause]` [CG]:
```
Move the cognac leather tubular-chrome lounge chair inside the dashed blue
circle across to the sunlit window where the blue arrow points, angled inward
toward the coffee table. Replace the wooden cube circled in red with an arched
brushed-chrome floor lamp. Remove all drawn marks and match the room's
daylight and shadows.
```

Mask edit — `[Base image] + [Same-size mask] + [Product reference] + [What fills the masked area] + [Keep clause]` [CG]. Example prompt from [AS]:
```bash
ccskill-nanobanana generate "Replace the cracked blue mug inside the masked area with a matte terracotta ceramic mug with a carved leaf pattern, matching the soft workshop lighting." \
  --model nb3 --reference ./base.png --mask ./mask.png
```

- With `--mask`, the first `--reference` is the image being edited (PNG,
  JPEG, or WebP). The mask must be a PNG with the same pixel size as that
  image (the CLI rejects it otherwise); white (>127) is edited, black is
  kept. The base image must be between 512x512 and 2K. [AS]
- For camera photos with an EXIF orientation, draw the mask in the photo's
  displayed orientation; the CLI rotates the photo to match before sending
  it and before comparing sizes. [AS]
- Masks cannot be combined with `--task svg` [AS] or `--task upscale`; the
  CLI rejects both. The 14-image reference limit counts the mask.
- Mask the old object plus its shadow and reflection, with a small margin.
  Keep the base image at 2K or under, and upscale afterwards. [CG]
- A quick mask: generate a black-and-white silhouette (or a transparent
  cutout) at 1K with `--thinking minimal`, then use or invert it. [CG]
- The keep clause protects only what it names; the changed object itself can
  change shape. Also state the shape to keep ("same shape, brass finish").
  (community report, single trial [R1])
- In one trial, a keep clause without a mask preserved the surroundings about
  as well as a mask did. (community report, single trial [R1])
- In one trial with this CLI, "Replace the white mug in the masked area with a
  matte terracotta mug of the same size. Keep everything else unchanged."
  changed only the mug; outside the mask the mean difference was 1.08/255,
  about what JPEG recompression causes. 10 s, about $0.043. [T]
- A mask that hugs the old object's shape can fail to swap it for a similar
  one (lemon slices stayed lemons). Make the mask large enough for the new
  object and say what it is not ("a yuzu, not a lemon: ..."). [T]
- A mask over one line of text replaced just that line, matching the font,
  color, and position, in one try. [T]
- A layer's alpha (from layer decomposition) works as a ready-made mask for
  swapping that object. [T]
- When `--reference` is given and `--aspect` is omitted, the CLI sends no
  aspect ratio, so the source image's ratio is kept. Leave `--aspect` unset
  for edits; changing the ratio is a known cause of shifted results. [CG]

## Transparent Images and Cutouts

Use `--background transparent`; the result is an RGBA PNG. Formula [CG]:

`[Subject, sticker, or extraction target] + [Isolated on a transparent background] + [Border, margin, and edges] + [Reconstruction or alignment rule]`

```bash
ccskill-nanobanana generate "Die-cut matte vinyl sticker for a cloud platform: circular Swiss-grid badge in electric cobalt (#1626C7) and white with a vermilion (#FF4D00) dot, reading \"99.99% UPTIME\" and \"GLOBAL CLOUD\", surrounded by a thick even white die-cut contour. Crisp edges, generous margin on all sides, isolated on a transparent background. No cast shadow." \
  --model nb3 --background transparent --aspect 1:1
```

- Do not write "checkerboard" (the model may paint the squares), or "white
  background", "black background", "solid background" (they leave fringes).
  Describe only the subject. [AS] Google Cloud's docs say not to use these
  words even in negative form. [VT]
- Floors and plinths compete with transparency. Add "no cast shadow" for
  stickers and catalog items, or ask for a "soft, semi-transparent contact
  shadow" if you want a grounded asset. [CG]
- For glass, smoke, and soft shadows, state the alpha behavior: "a crystal
  goblet, semi-transparent in the alpha channel". [AS] Even so, a glass wind
  chime came back opaque in all of three trials; soap bubbles came back
  semi-transparent on the first try. [T]
- Empty areas can hold alpha values of 1–5; treat `alpha < 16` as empty when
  cropping. [AS]
- Transparent outputs are blocked by safety and recitation filters more often
  than opaque ones. [VT]
- In one trial, "A die-cut sticker of a smiling red rocket ..., thick even
  white die-cut vinyl contour, no cast shadow, isolated on a transparent
  background" came back as an RGBA PNG without the CLI requesting a format:
  about 78% of the pixels fully transparent, semi-transparent edges, and no
  painted checkerboard. [T]

Cutouts from a photo (pass the photo with `--reference`) [AS]:
```
Segment and extract only the red espresso machine onto a transparent
background. Keep the object at its original canvas position, scale, lighting,
and edge detail. Remove all other objects, shadows on the counter, and
background.
```

- Always state "original canvas position and scale". Without it, cutouts were
  reported enlarged and redrawn. (community report [R1][R5])
- To extract several objects in one call, number them in order; each comes
  back as a separate image. [AS]
- When similar objects sit side by side, pass the clean photo as image 1 and a
  copy with a red box drawn around the target as image 2. [AS]

## Layer Decomposition

There is no dedicated option. Pass the image with `--reference`, describe the
layers in the prompt, use `--thinking high`, and do not set `--background`
(transparent would make the background layer transparent too). [AS]

Formula [CG]:

`[Decompose this image] + [Clean inpainted background] + [Named object or depth layers] + [Rebuild hidden parts] + [Preserve positions]`

```bash
ccskill-nanobanana generate "Decompose this image into 4 separate full-canvas registered layers, keeping every element at its EXACT original pixel coordinates and scale (do not re-center, enlarge, or crop any layer): (1) the clean, fully inpainted background with all foreground subjects and text removed, (2) the vermilion torii gate isolated at its exact original position and size on a transparent background, (3) the calico cat and stone lantern isolated at their exact original position and size on a transparent background, and (4) the 'KYOTO' title lettering isolated at its exact original position and size on a transparent background." \
  --model nb3 --reference ./poster.png --thinking high
```

- 3 to 6 images come back. The first (Layer 0) is the background with the
  foreground removed and filled in; the rest are transparent layers at their
  original position. The CLI saves them as `{timestamp}_00`, `_01`, … in that
  order. [AS]
- The official docs say Layer 0 comes back as JPEG unless PNG is requested
  [AS]. This CLI does not request a format; in one trial the background
  layer was saved as `_00.jpg` and the other three as RGBA PNGs. [T]
- Name every object or depth plane to separate; unnamed items stay in the
  background. Group small props into one layer. [CG]
- Ask explicitly to restore hidden parts ("with the hidden middle letters fully
  restored"). [CG]
- Leave `--aspect` unset so the source image's ratio is kept. Lower thinking
  levels can return enlarged, centered cutouts. [CG][AS] In one trial with a
  1152×864 input, every layer came back at 1152×864. [T]
- State the input's pixel size in the prompt. In one trial, "at their exact
  original position and scale, without centering, cropping, or rescaling"
  still left the plant layer enlarged and shifted. A second prompt that
  named the canvas size aligned every layer [T]:
  "Every layer must use the same 1152x864 canvas as the input, and each
  object must stay at exactly the same pixel coordinates and size as in the
  input, so that stacking layer 1 at the bottom and layers 2 to 4 on top
  reproduces the input image exactly. Do not move, enlarge, shrink, center,
  or crop anything."
  That run took longer and cost more: 82 s and about $0.21 (8,482 thinking
  tokens), versus 31 s and about $0.16 for the first. [T] With the canvas
  size stated, 4 layers aligned on the first try at both 1K (69 s, $0.18)
  and 2K (104 s, $0.24). [T]
- The model does not always return the number of images asked for. [AS]
  Duplicate layers were reported. (community report [R1])
- Shadows were reported missing from the layers, so moved objects looked like
  they were floating. (community report [R1][R3])
- The filled-in background is the model's guess, not recovered pixels. Do not
  use it as a record of what was there. (community report [R1][R8])
- Each layer is billed as one image. [AS] Both 4-layer trials were billed as
  four images. [T]

## Layered SVG

`--task svg` returns an SVG with editable `<text>` and `<g>` groups, plus a
flattened PNG preview, saved as `{timestamp}_00.svg` and `{timestamp}_01.png`.
Sometimes only the PNG comes back [AS]; it is then saved as `{timestamp}.png`.
Without `--resolution`, the API default of 2K is used.

Formula [CG]:

`[Layered design + format] + [Each quoted text string + role] + [Font style and HEX colors] + [Clean imagery]`

```bash
ccskill-nanobanana generate "A minimalist mid-century modern poster for a jazz festival in Paris, bold geometric saxophone silhouette, warm terracotta, navy, and cream palette, clean title 'PARIS JAZZ 2026'." \
  --model nb3 --task svg --aspect 3:4
```

- Write "layered" and "editable text" in the prompt. Quote each block of copy
  separately and give its role (headline, stat, CTA). [CG]
- Name standard or web fonts (Google Fonts). Other fonts are replaced by the
  closest match. Converting an image to SVG rebuilds its structure; it is not
  a pixel trace. [CG][VB]
- Single turn only; no search or other tools. Raster layers inside the SVG
  are capped at 2K; asking for 4K/8K only enlarges the PNG preview. [AS]
- Photos are embedded as raster data, so SVGs with photos grew to several MB
  (2.7–10.8 MB reported); text-and-shape designs stayed small. (community
  report [R1][R2])
- In one trial (`--aspect 3:4`, no `--resolution`), the SVG was 11 MB: the
  three quoted strings as `<text>`, six `<g>` groups, and two embedded raster
  images. Fonts were Google Fonts (Cinzel, Cormorant Garamond, Montserrat)
  loaded from an external URL with `@import`. The preview PNG was 900×1200,
  although the call was billed as two 2K images. 57 s, about $0.15. [T]
- With `--background transparent`, `--task svg` is accepted, but in one trial
  the preview PNG came back opaque (RGB); the SVG itself was a 3.1 KB pure
  vector file. For a transparent PNG, use `--background transparent` without
  `--task svg`. [T]
- To render a large SVG to PNG with `rsvg-convert`, add `--unlimited` (a
  10.3 MB SVG failed without it). [T]
- For photographic lighting or complex compositing, prefer layer
  decomposition over SVG. [VB]

## Upscaling

`--task upscale` enlarges the `--reference` images without changing their
content. Give at least one `--reference`; the CLI rejects a prompt,
`--aspect`, and `--mask`. The input's aspect ratio is kept. [AS]

```bash
ccskill-nanobanana generate --task upscale --model nb3 --reference ./approved_2k.png --resolution 4K
```

- Choose `2K`, `4K`, or `8K` with `--resolution`; without it, the API
  default of 2K is used. [AS] In one trial without `--resolution`, a
  1152×864 input came back at 2304×1728 in 12.6 s, about $0.05. [T]
- 8K needs an input of at least 2K class. From a 1K image, upscale to 2K
  first, then upscale that to 8K. [AS]
- 1 to 14 images per call; one output per input, in input order. [AS]
- Thinking has no effect on upscaling [AS], so the CLI rejects `--thinking`.
- From 2K (16:9): to 4K took 29 s and about $0.115 (5440×3060); to 8K took
  54–73 s and about $0.34 (10880×6120). At 8K full size, line art stayed
  sharp, but a photoreal bouquet looked smoothly painted. [T]

## Colors, Fonts, and Text

- Give colors as HEX codes and fonts by name instead of "brand red" or "clean
  serif". [CG] Measured colors came out close to the requested HEX on flat
  graphics; a photo recolor came out noticeably darker. (community report
  [R1][R3][R6] for flat graphics, single trial [R5] for photos)
- Put every string to render in quotes, one per line or panel. Small text left
  unspecified gets filled with made-up copy. [CG]
- Text quality improves if you first write the text, then ask for an image
  using it. [AS]
- For dense text use `--resolution 2K` and `--thinking high`. [VB]
- For translation, give the exact translated strings in quotes:
  "Localize all English text on this slide into Spanish ("...", "..."). Keep
  the grid, knob, and studio shadow identical." [CG] Done this way, English,
  Korean, and Chinese versions of an ad each came out right on the first try,
  with the rest of the image unchanged. [T]
- Japanese (ja-JP) is in the list of languages with the best performance. [AS]
- Known limits: small text is often blurry at 1K, and long paragraphs or
  page-length text come out poorly. [MC]
- Japanese, one trial each at 1K and 2K: a poster with a headline, a subtitle,
  and a small line ("2027年4月3日〜5日　参加費 12,000円　定員30名") had no
  wrong characters at either size, and the small line was readable even at
  1K. The requested Mincho (明朝体) typeface was not followed; the headline
  came out close to a Gothic (sans-serif) face; this happened again in a
  later trial, where vertical text and its punctuation were set correctly. [T]
- Read every word after generation. (community report [R1][R6][R8])

## Reference Images

- Up to 14 references; nb3 keeps fidelity for up to 10 objects and resemblance
  for up to 4 characters. [AS]
- `--reference` order defines image 1, image 2, …. Give each a role
  ("Place the ceramic vase from image 1 onto the wooden table from image 2")
  and say what not to copy from it, so its background or lighting does not
  leak in. [CG][VB]
- A character sheet as reference kept the outfit, props, and colors in all
  five scene generations. A sheet on a plain background sometimes came back with
  plain margins around the scene. [T]
- A floor plan (room lines, labeled furniture boxes) turned into a 3D room
  with the layout matched and not mirrored, in both of two trials. [T]

## Iterating with This CLI

Each `generate` call is a single turn. To continue an edit, pass the previous
output with `--reference`.

- One change per call, each ending with a keep clause. [CG]
- Branch from one approved master in 1–2 steps; quality softens over long
  chains. [CG]
- Draft at 1K with `--thinking minimal`, then raise settings for the final.
  (community report [R1][R2], official habit 4 [CG])

## Quick Fixes [CG]

| Problem | Fix |
|---|---|
| Edit changed untouched areas | Add a keep clause; if it still drifts, circle the area or use `--mask` |
| Shadow or part of the old object left behind | Extend the mask slightly beyond the silhouette, shadow, and reflection |
| Cutout or layer shifted | Keep the original aspect ratio (leave `--aspect` unset), write "keep exact original position and size", use `--thinking high` for layers |
| People look plastic or pasted in | Describe skin texture ("fine lines, pores, natural freckles, prominent film texture") and how light falls on skin, hair, and eyes |
| Phantom light or unwanted logos | Name every light source ("lit only by the amber lamp; no ceiling lights") and add "no logos, no extra text" |

## Known Limitations

- Small text at 1K, long passages of text, occasional left/right mix-ups, and
  imperfect character consistency between input and output. [MC]
- Real objects can come out wrong: in one trial a five-story pagoda (五重塔)
  was drawn with four tiers. Check factual details, not just text. [T]
- Not available through this CLI: Google Search grounding, video or PDF input.

## Community Sources

| Key | Source |
|---|---|
| R1 | [Nano Banana 3 in practice](https://rohitghumare.com/blog/nano-banana-3-in-practice/) - Rohit Ghumare |
| R2 | [Nano Banana 3](https://flaviocopes.com/nano-banana-3/) - Flavio Copes |
| R3 | [Nano Banana 3 API measurements](https://note.com/iam_lima/n/n28338b9cf590) - note (Japanese) |
| R4 | [Nano Banana 3 vs Nano Banana Pro](https://fuser.studio/articles/nano-banana-3-vs-nano-banana-pro) - Fuser (image generation service) |
| R5 | [Nano Banana 3 vs GPT Image 2.6](https://aihubmix.com/blog/fr/nano-banana-3-vs-gpt-image-2-6-which-is-better-for-image-editing) - AIHubMix (API reseller) |
| R6 | [8 prompts](https://mattpaige68.substack.com/p/nano-banana-3-just-fixed-the-most) - Matt Paige |
| R7 | [Nano Banana v3 vs v2.1 votes](https://micjm.com/blog/nano-banana-v3-vs-v2-1/) - micjm |
| R8 | [Launch thread](https://news.ycombinator.com/item?id=50810966) - Hacker News |
| R9 | [Nano Banana 3 vs Pro](https://note.com/munou_ac/n/n807d238c7e89) - note (Japanese) |
| R10 | [Post on X](https://x.com/rovvmut_/status/2130537167839793656) - @rovvmut_ |
