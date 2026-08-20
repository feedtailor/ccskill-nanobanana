# ccskill-nanobanana

[日本語版 README](README.ja.md)

A Claude Code skill for image generation using Google Nano Banana, with Atlas
Cloud available as an optional text-to-image provider.

## Features

- Supports both Nano Banana 2 Lite and Nano Banana Pro.
- Supports Atlas Cloud text-to-image generation without changing the Gemini default.
- Lets you set the aspect ratio and resolution.
- Can edit or rework part of an existing image using a reference.
- Installs as a user-level skill, so it's available in every project.
- Saves the prompt, model, and options for each generation as JSON.
- Generated images are stocked in a shared gallery store, browsable with ccskill-gallery.

## Examples

See the [examples gallery](docs/gallery.md).

## Requirements

- **Python 3.10+**
- **Provider API key** — `GEMINI_API_KEY` for the default Gemini provider, or
  `ATLASCLOUD_API_KEY` for the optional Atlas provider.
  > Note: Both providers use paid APIs; billing setup is required.

## Setup

```bash
# 1. Clone
git clone https://github.com/feedtailor/ccskill-nanobanana.git
cd ccskill-nanobanana

# 2. Configure your API key
echo 'GEMINI_API_KEY=your-api-key-here' > .env
# Or, to use Atlas Cloud:
# echo 'ATLASCLOUD_API_KEY=your-atlascloud-api-key-here' > .env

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

## Technical Details

### The ccskill-nanobanana command

You can also use it directly from the terminal:

```bash
ccskill-nanobanana generate "a cat playing piano in watercolor style"
ccskill-nanobanana generate "sunset coastline" --model pro --resolution 4K --aspect 16:9
ccskill-nanobanana generate "change background to sunset" --reference ./original.png
ccskill-nanobanana generate "paper-cut mountain landscape" --provider atlas --aspect 1:1
```

Options:

| Option | Description | Default | Choices |
|--------|-------------|---------|---------|
| `--provider` | Image provider | `gemini` | `gemini`, `atlas` |
| `--model` | Provider model | `lite` | `lite`, `pro`, or a provider model ID |
| `--resolution` | Output resolution | lite: `1K` / pro: `2K` | `1K`, `2K`, `4K` (lite: 1K only) |
| `--aspect` | Aspect ratio | `16:9` | `1:1`, `16:9`, `9:16`, `4:3`, etc. |
| `--reference` | Reference image(s), repeatable | none | image path (up to 14) |

### Model Comparison

| | Lite (default) | Pro |
|---|---|---|
| Model ID | `gemini-3.1-flash-lite-image` | `gemini-3-pro-image` |
| Cost (approx.) | ~$0.034 / image | ~$0.134–$0.24 / image |
| Resolution | 1K | 1K / 2K / 4K |
| Best for | everyday images, fast iteration | dense text, infographics, 2K/4K |

### Atlas Cloud provider

Use `--provider atlas` to generate through Atlas Cloud. The default Atlas model
is `black-forest-labs/flux-schnell`, currently the only Atlas model accepted by
this command. This path supports text-to-image
generation at 1K with `1:1`, `16:9`, `9:16`, `4:3`, `3:2`, or `2:3` aspect
ratios. Reference images and 2K/4K output remain Gemini-only. Atlas submissions
are sent once, then the command polls the returned result URL until completion.

## Gallery

Generated images are also stocked into `~/.ccskill-nanobanana/gallery/`. You
can browse them in your browser using the
[ccskill-gallery](https://github.com/feedtailor/ccskill-gallery) web app,
like this. See [ccskill-gallery](https://github.com/feedtailor/ccskill-gallery)
for details.

![ccskill-gallery showing generated images across multiple ccskill skills](assets/ccskill-gallery/browse.png)

## Generation Info JSON

A JSON file like this is saved next to each generated image:

```json
{
  "provider": "gemini",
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

## Updating

```bash
cd /path/to/ccskill-nanobanana && git pull
```

## Uninstalling

```bash
ccskill-nanobanana uninstall
```

## Testing

```bash
venv/bin/python -m pytest tests/ -v
```

## Troubleshooting

Run `ccskill-nanobanana doctor` to check your environment.

| Symptom | Fix |
|---|---|
| `command not found` | Re-run `./install.sh`. Check that `~/.local/bin` is in your PATH |
| API key error | Set `GEMINI_API_KEY` for Gemini or `ATLASCLOUD_API_KEY` for Atlas in `.env` or the environment |

## License

MIT
