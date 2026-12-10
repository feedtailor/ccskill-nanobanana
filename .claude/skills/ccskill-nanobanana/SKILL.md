---
name: ccskill-nanobanana
description: |
  Skill for image generation needs.
  Generate and edit high-quality images via Google Nano Banana (Gemini Image API).
  Three models: Nano Banana 2 Lite (fast, low-cost, default), Nano Banana 3
  (transparent PNGs, layer decomposition, editable layered SVG, upscaling,
  mask editing, up to 8K), and Nano Banana Pro (dense text, complex
  instruction following).
  Supports logos, infographics, illustrations, photorealistic images, and more.
---

# ccskill-nanobanana — Nano Banana Image Generation Skill

## Overview

This skill generates images with the Google Nano Banana family (Gemini Image API).
The user states their intent ("I want a hero image for my blog post"); Claude picks
the model, crafts a structured prompt, chooses parameters, and runs the command.
Users are not expected to write prompts themselves.

Sister skill: `ccskill-gptimage` (OpenAI gpt-image-2). If both are installed, see
"Sister skill comparison" below for which to reach for first.

## Prerequisites

- The repository is installed via `./install.sh`, which registers the
  `ccskill-nanobanana` command in `~/.local/bin`.
- If the command is not on PATH, fall back to the venv directly:
  `$CCSKILL_NANOBANANA_DIR/venv/bin/python $CCSKILL_NANOBANANA_DIR/generate_image.py "prompt"`
- A Gemini API key must be configured (`GEMINI_API_KEY` env var, or `.env` in the
  repository root). Get one at https://aistudio.google.com/apikey
- If anything fails, run `ccskill-nanobanana doctor` to diagnose.

## Usage

```bash
ccskill-nanobanana generate "prompt" [options...]
```

The prompt is required, except with `--task upscale`, which takes none.

### Options

| Option | Description | Default | Choices |
|--------|-------------|---------|---------|
| `--model` | Model to use | `lite` | `lite`, `nb3`, `pro`, or any Gemini image model ID |
| `--resolution` | Output resolution | lite: `1K` / nb3: `1K` / pro: `2K`. With `--task svg` or `upscale`: not sent (API default `2K`) | lite: `1K` only / nb3: `1K`, `2K`, `4K`, `8K` / pro: `1K`, `2K`, `4K` |
| `--aspect` | Aspect ratio | `16:9`; with `--reference`: not sent (the reference image's ratio is kept). Not allowed with `--task upscale` | `1:1`, `16:9`, `9:16`, `4:3`, `3:2`, etc. nb3 accepts 14 ratios, including `1:4`, `4:1`, `1:8`, `8:1`, `21:9` |
| `--thinking` | Thinking level | model default (lite: `minimal` / nb3: `medium`) | lite: `minimal`, `high` / nb3: `minimal`, `medium`, `high` / pro: not accepted |
| `--background` | Background (nb3 only) | not sent (model default) | `auto`, `transparent`, `opaque` |
| `--task` | Special task (nb3 only) | none | `svg` (layered SVG + PNG preview), `upscale` (enlarge the `--reference` images; needs at least one, and takes no prompt, `--aspect`, `--mask`, or `--thinking`) |
| `--mask` | Mask PNG for partial editing (nb3 only) | none | PNG with the same pixel size as the first `--reference` (PNG/JPEG/WebP), which is the image being edited; its white areas (value > 127) are edited. Cannot be combined with `--task` |
| `--output` | Output directory | `./generated_images` | any path |
| `--reference` | Reference image(s), repeatable | none | image file path (up to 14, counting `--mask`) |

### Model Selection

| | Nano Banana 2 Lite (`lite`) | Nano Banana 3 (`nb3`) | Nano Banana Pro (`pro`) |
|---|---|---|---|
| Model ID | `gemini-3.1-flash-lite-image` | `gemini-nano-banana-3` | `gemini-3-pro-image` |
| Cost (approx.) | ~$0.034 / image (1K) | $0.0336 (1K) / $0.0504 (2K) / $0.113 (4K) / $0.3402 (8K) per image, plus higher input and thinking token rates than lite | ~$0.134 (1K/2K) – $0.24 (4K) / image |
| Resolution | 1K only | 1K / 2K / 4K / 8K | 1K / 2K / 4K |
| Thinking | `minimal` (default) / `high` | `minimal` / `medium` (default) / `high` | Fixed (cannot be changed) |
| Speed | Lightning fast | Depends on `--thinking`; layers, SVG, and 4K/8K can take several minutes | Slower ("thinking" model) |
| Best for | Everyday images, iteration, drafts, illustrations, photos | Transparent assets, layer decomposition, editable SVG, upscaling, mask edits, edits that must keep everything else intact | Dense text, complex infographics, strict multi-reference composition |

**Default to `lite`.** Switch to `nb3` when the request needs:
- A transparent background, layer decomposition, an editable SVG, upscaling,
  or a mask edit
- 8K output
- An edit that must leave the rest of the image untouched

Switch to `pro` when the request needs:
- Long or dense legible text (infographics, posters with paragraphs)
- Complex multi-step instruction following or strict layout control

For 2K/4K output, use `nb3` or `pro`.

### Examples

Basic generation (lite, 1K):
```bash
ccskill-nanobanana generate "a cat playing piano in watercolor style"
```

High-resolution wide image with Pro:
```bash
ccskill-nanobanana generate "sunset coastline, cinematic" --model pro --resolution 4K --aspect 16:9
```

Edit with reference images:
```bash
ccskill-nanobanana generate "change background to sunset" --reference ./original.png
ccskill-nanobanana generate "draw this person in this pose" --reference ./person.png --reference ./pose.png
```

Reference image use cases: partial editing (background, colors), style transfer,
character consistency, image compositing.

Transparent PNG (nb3):
```bash
ccskill-nanobanana generate "a die-cut sticker of a rocket launching, thick even white die-cut contour, isolated on a transparent background" \
  --model nb3 --background transparent --aspect 1:1
```

Layer decomposition (nb3; describe the layers in the prompt, do not set `--background`):
```bash
ccskill-nanobanana generate "Decompose this image into 3 separate full-canvas layers at their exact original position and scale: (1) the clean inpainted background, (2) the mug, (3) the plant" \
  --model nb3 --reference ./photo.png --thinking high
```

Layered SVG with editable text (nb3):
```bash
ccskill-nanobanana generate "A layered jazz festival poster with editable text: title 'PARIS JAZZ 2026'" \
  --model nb3 --task svg --aspect 3:4
```

Upscale an approved image (nb3; no prompt):
```bash
ccskill-nanobanana generate --task upscale --model nb3 --reference ./approved.png --resolution 4K
```

Mask edit (nb3; white areas of the mask are edited):
```bash
ccskill-nanobanana generate "Replace the masked mug with a matte terracotta mug. Keep everything else unchanged." \
  --model nb3 --reference ./photo.png --mask ./mask.png
```

## Prompting Guides (read before crafting prompts)

Pick the guide matching the selected model and Read it when crafting non-trivial prompts:

- **Lite** (default): [guides/prompting-lite.md](guides/prompting-lite.md) —
  5 core components (Style/Subject/Setting/Action/Composition), editing
  strategies, fast-iteration workflow.
- **nb3**: [guides/prompting-nb3.md](guides/prompting-nb3.md) — keep clauses
  for edits, thinking levels, prompts and options for transparency, layer
  decomposition, SVG, upscaling, and masks.
- **Pro**: [guides/prompting-pro.md](guides/prompting-pro.md) — Creative
  Director approach, text rendering & infographics, identity locking,
  structural control, 2D→3D.

Universal principles (all models):
- Use natural language and full sentences, not keyword soups.
- Be specific: subject, setting, lighting, mood, materiality.
- When editing, state the change directly ("change the tie to green").
- For text in images, put the exact string in quotes and describe typography.

## Output

- Images are saved to the output directory (default: `./generated_images`),
  filename is a timestamp (e.g., `20260702_153045.png`); the extension is
  auto-detected from the API response (PNG/JPEG/WebP/SVG).
- When one call returns several images (layer decomposition, `--task svg`,
  upscaling several references), all are saved in returned order as
  `{timestamp}_00`, `{timestamp}_01`, …. `--task svg` saves
  `{timestamp}_00.svg` (editable SVG) and `{timestamp}_01.png` (flattened
  preview); if no SVG comes back, only `{timestamp}.png` is saved.
- A JSON metadata sidecar `{image}.json` is written next to each image,
  recording model, prompt, resolution, aspect ratio, and reference images, plus
  thinking level, background, task, and mask when given. `resolution` and
  `aspect_ratio` are `null` when left to the API or the reference image, and
  `prompt` is `null` for `--task upscale`, which also records the input
  image of each output as `source_image`. Images from the same
  call share a `group_id` and carry `part_index` / `part_count`.
- Every image is also stocked into the user-wide gallery store
  (`~/.ccskill-nanobanana/gallery/`, override with `CCSKILL_NANOBANANA_GALLERY_DIR`),
  regardless of which project it was generated from.

## Browsing Generated Images

```bash
ccskill-nanobanana browse            # delegates to ccskill-gallery if installed
ccskill-nanobanana browse --port 9000
ccskill-nanobanana browse --bind 0.0.0.0   # for remote-dev: view from another machine
```

`browse` has no built-in viewer. If [ccskill-gallery](https://github.com/feedtailor/ccskill-gallery)
is installed, it launches that (a cross-skill viewer that also covers
ccskill-omniflash and ccskill-gptimage output); `--port`/`--bind`/`--no-open`
are passed through as-is. If it isn't installed, `browse` just prints where
the files live — the gallery store itself is always written to regardless.

## Sister skill comparison (vs ccskill-gptimage)

| Use case | First choice |
|---|---|
| Fast, cheap everyday generation & iteration | nanobanana (lite) |
| Dense Japanese/multilingual text, complex instructions | gptimage or nanobanana (pro) — compare |
| 2K/4K high-resolution output | nanobanana (pro or nb3) |
| Transparent background | nanobanana (nb3 only; gptimage's gpt-image-2 cannot) |
| Mask editing | gptimage (--mask) or nanobanana (nb3, --mask) — compare |

## Notes

- Nano Banana is a paid API; charges apply per image. Prefer `lite` unless the
  task needs nb3 or Pro (see Model Selection).
- Layer decomposition bills each returned layer as one image.
- Generated images include a SynthID watermark. Nano Banana 3 images also
  carry C2PA Content Credentials.
- Verify factual accuracy of generated diagrams/infographics before use.

## Troubleshooting

Run `ccskill-nanobanana doctor` first. Common issues:

| Symptom | Fix |
|---|---|
| `command not found: ccskill-nanobanana` | `cd <repo> && ./install.sh`, ensure `~/.local/bin` is in PATH |
| API error mentioning key | Configure `GEMINI_API_KEY` (env or repo `.env`) |
| `doctor` marks google-genai with ✗ (`>= 3.8.0 required`) | `cd <repo> && ./install.sh` |
| `モデル ... は解像度 ... に対応していません` | lite is 1K-only; 8K is nb3-only. Drop `--resolution` or change `--model` |
| `モデル ... は --background の指定に対応していません` (also `--task` / `--mask`) | These are nb3-only; add `--model nb3` |
| `モデル ... は思考の深さ ... に対応していません` | pro does not accept `--thinking`; lite accepts only `minimal` / `high` |
| `--task upscale では ...` | Upscale takes only images: give at least one `--reference`, and drop the prompt, `--aspect`, `--mask`, and `--thinking` |
| `--task svg では --mask を指定できません` | SVG output cannot use a mask; drop one of them |
| `--mask を使うときは、...` / `--mask には PNG を指定してください` / `マスクの寸法 ... と違います` / `マスク編集の編集対象は ... にしてください` | The first `--reference` is the image being edited (PNG/JPEG/WebP); the mask must be a PNG of exactly the same pixel size |
| Mask edit fails at the API | The image being edited must be between 512x512 and 2K |
| `[Error] 応答に内容がありませんでした（finish_reason=... / ...）` | The response was blocked or stopped; the reason is in the parentheses. Rewrite the prompt. Transparent outputs are blocked more often than opaque ones |
| Transparent image has a painted checkerboard or light fringe | Remove "checkerboard" and any background words from the prompt |
| Layer count differs from the prompt, or layers repeat | The model does not always return the requested number of images; delete duplicates or run again |
| `[Info] SVG は返りませんでした。返ってきた画像だけを保存します` | The API does not always return the SVG; only the PNG preview was saved. Run again |
| Upscaling to 8K fails | 8K needs an input of at least 2K; upscale to 2K first |
| Old skill `nano-banana-pro` still appears | Re-run `./install.sh` (it migrates the old registration) |
