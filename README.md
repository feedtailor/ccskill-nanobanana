# ccskill-nanobanana

[日本語版 README](README.ja.md)

A Claude Code skill for image generation using Google Nano Banana.

## Features

- Supports Nano Banana 2 Lite, Nano Banana 3, and Nano Banana Pro.
- Lets you set the aspect ratio and resolution.
- With Nano Banana 3, you can create transparent PNGs, split an image into
  layers, create SVGs with editable text, upscale up to 8K, and edit only a
  masked area.
- Can edit or rework part of an existing image using a reference.
- Installs as a user-level skill, so it's available in every project.
- Saves the prompt, model, and options for each generation as JSON.
- Generated images are stocked in a shared gallery store, browsable with ccskill-gallery.

## Examples

See the [examples gallery](docs/gallery.md).

## Setup
### Requirements

- **Python 3.11+**
- **Gemini API key** — get one at [Google AI Studio](https://aistudio.google.com/apikey)
  > Note: Nano Banana models are paid APIs; billing setup is required.

### Steps

```bash
# 1. Clone
git clone https://github.com/feedtailor/ccskill-nanobanana.git
cd ccskill-nanobanana

# 2. Configure your API key
echo 'GEMINI_API_KEY=your-api-key-here' > .env

# 3. Install
./install.sh
```

### What install.sh registers

`install.sh` registers two things:

- The `ccskill-nanobanana` command (`~/.local/bin`)
- The user-level Claude Code skill (`~/.claude/skills/ccskill-nanobanana`)

If you only want it in a specific project, move the skill under that
project's directory instead.

### Migrating from an older version

If you were using this skill before July 3, 2026, run `./install.sh`. The
following are no longer needed afterward — remove them manually:

- Per-project `.claude/skills/nano-banana-pro`
- The `CCSKILL_NANOBANANA_DIR` export in your shell config

## Usage
### Ask Claude Code

Just describe the image you want.

> "Generate a hero image of a sunrise over Mt. Fuji"

Claude picks the model, crafts the prompt, and runs the command for you.

### The ccskill-nanobanana command

You can also use it directly from the terminal:

```bash
ccskill-nanobanana generate "a cat playing piano in watercolor style"
ccskill-nanobanana generate "sunset coastline" --model pro --resolution 4K --aspect 16:9
ccskill-nanobanana generate "change background to sunset" --reference ./original.png
ccskill-nanobanana generate "a die-cut sticker of a rocket" --model nb3 --background transparent --aspect 1:1
ccskill-nanobanana generate --task upscale --model nb3 --reference ./approved.png --resolution 4K
```

Options:

| Option | Description | Default | Choices |
|--------|-------------|---------|---------|
| `--model` | Model to use | `lite` | `lite`, `nb3`, `pro`, or any Gemini image model ID |
| `--resolution` | Output resolution | lite: `1K` / nb3: `1K` (`2K` with `--task`) / pro: `2K` | `1K`, `2K`, `4K`, `8K` (lite: 1K only, 8K: nb3 only) |
| `--aspect` | Aspect ratio | `16:9` (with `--reference`: the reference image's ratio) | `1:1`, `16:9`, `9:16`, `4:3`, etc. (nb3 adds `1:4`, `4:1`, `1:8`, `8:1`) |
| `--thinking` | Thinking level | model default | `minimal`, `medium`, `high` (lite: `minimal`/`high`, pro: not accepted) |
| `--background` | Background (nb3 only) | model default | `auto`, `transparent`, `opaque` |
| `--task` | Special task (nb3 only) | none | `svg` (layered SVG), `upscale` (enlarge the reference images; no prompt, `--aspect`, or `--thinking`) |
| `--mask` | Mask for partial editing (nb3 only) | none | PNG the same size as the first reference, which is the image being edited; its white area is edited |
| `--reference` | Reference image(s), repeatable | none | image path (up to 14, counting `--mask`) |

## Updating

```bash
cd /path/to/ccskill-nanobanana && git pull
```

If you are updating from a version without Nano Banana 3, also re-run
`./install.sh`. It rebuilds the environment for Python 3.11+ and google-genai
3.8.0+.

## Uninstalling

```bash
ccskill-nanobanana uninstall
```

## Gallery

Generated images are also stocked into `~/.ccskill-nanobanana/gallery/`. You
can browse them in your browser using the
[ccskill-gallery](https://github.com/feedtailor/ccskill-gallery) web app,
like this. See [ccskill-gallery](https://github.com/feedtailor/ccskill-gallery)
for details.

![ccskill-gallery showing generated images across multiple ccskill skills](assets/ccskill-gallery/browse.png)

## Technical Details
### Model Comparison

| | Lite (default) | Nano Banana 3 | Pro |
|---|---|---|---|
| Model ID | `gemini-3.1-flash-lite-image` | `gemini-nano-banana-3` | `gemini-3-pro-image` |
| Cost (approx.) | ~$0.034 / image | ~$0.034 (1K) – $0.34 (8K) / image | ~$0.134–$0.24 / image |
| Resolution | 1K | 1K / 2K / 4K / 8K | 1K / 2K / 4K |
| Best for | everyday images, fast iteration | transparency, layers, SVG, upscaling, mask edits | dense text, infographics, 2K/4K |

## Generation Info JSON

A JSON file like this is saved next to each generated image:

```json
{
  "model": "gemini-3.1-flash-lite-image",
  "model_alias": "lite",
  "prompt": "a cat playing piano in watercolor style",
  "resolution": "1K",
  "aspect_ratio": "16:9",
  "reference_images": [],
  "mime_type": "image/png",
  "timestamp": "2026-07-02T15:30:45"
}
```

When one generation returns several images (for example, layer
decomposition), they are saved as `{timestamp}_00.png`, `{timestamp}_01.png`,
and so on. Each JSON also records a shared `group_id`, plus `part_index` and
`part_count`.

### Troubleshooting

Run `ccskill-nanobanana doctor` to check your environment.

| Symptom | Fix |
|---|---|
| `command not found` | Re-run `./install.sh`. Check that `~/.local/bin` is in your PATH |
| API key error | Check that `GEMINI_API_KEY` is set in the repo's `.env` or as an environment variable |

## License

MIT
