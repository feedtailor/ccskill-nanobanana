# ccskill-nanobanana

[日本語版 README](README.ja.md)

A Claude Code skill for image generation using the Google Nano Banana family
(Gemini Image API). Part of the **ccskill** series ([ccskill-gptimage](https://github.com/feedtailor/ccskill-gptimage) is its sister skill).

## Features

- **Two models**: Nano Banana 2 Lite (`gemini-3.1-flash-lite-image`, fast & low-cost, default) and Nano Banana Pro (`gemini-3-pro-image`, high-resolution & dense text)
- **One-command install**: clone → `./install.sh` → done
- **Works everywhere**: registers a user-level Claude Code skill and a `ccskill-nanobanana` CLI available from any project
- **Generation records**: every image gets a JSON metadata sidecar (prompt, model, options)
- **Gallery store**: every generated image is stocked user-wide as plain files; browse them with the companion [ccskill-gallery](https://github.com/feedtailor/ccskill-gallery) app via `ccskill-nanobanana browse`
- Reference-image editing (up to 14 images), aspect ratio and resolution control

## Examples

See the [Capability Gallery](docs/gallery.md) — 26 genres generated with Lite
(same prompts as the ccskill-gptimage gallery, for side-by-side comparison),
plus Lite vs Pro comparisons.

## Requirements

- **Python 3.10+**
- **Gemini API key** — get one at [Google AI Studio](https://aistudio.google.com/apikey)
  > Note: Nano Banana models are paid APIs; billing setup is required.

## Setup

```bash
# 1. Clone
git clone https://github.com/feedtailor/ccskill-nanobanana.git
cd ccskill-nanobanana

# 2. Configure your API key
echo 'GEMINI_API_KEY=your-api-key-here' > .env

# 3. Install
./install.sh
```

`install.sh` is idempotent and does everything:

1. Finds Python 3.10+ and builds the venv with dependencies
2. Installs the `ccskill-nanobanana` command into `~/.local/bin`
3. Registers the user-level Claude Code skill (`~/.claude/skills/ccskill-nanobanana`)
4. Migrates any old **nano-banana-pro** (v1) skill registration automatically
5. Checks your API key configuration (presence only; secrets are never read)

### Migrating from v1 (nano-banana-pro)

Just run `./install.sh` — the old user-level skill registration is replaced
automatically. If you had created per-project symlinks
(`your-project/.claude/skills/nano-banana-pro`), remove them; the skill is now
registered user-level and available in every project. The old
`CCSKILL_NANOBANANA_DIR` export in your shell config is no longer required
(harmless if left).

## Usage

In any Claude Code project, just ask:

> "Generate a hero image of a sunrise over Mt. Fuji"

Claude picks the model, crafts the prompt, and runs the command for you.

### CLI

```bash
ccskill-nanobanana generate "a cat playing piano in watercolor style"
ccskill-nanobanana generate "sunset coastline" --model pro --resolution 4K --aspect 16:9
ccskill-nanobanana generate "change background to sunset" --reference ./original.png
ccskill-nanobanana browse     # browse everything you have generated
ccskill-nanobanana doctor     # diagnose your setup
```

### Options

| Option | Description | Default | Choices |
|--------|-------------|---------|---------|
| `--model` | Model to use | `lite` | `lite`, `pro`, or any Gemini image model ID |
| `--resolution` | Output resolution | lite: `1K` / pro: `2K` | `1K`, `2K`, `4K` (lite: 1K only) |
| `--aspect` | Aspect ratio | `16:9` | `1:1`, `16:9`, `9:16`, `4:3`, etc. |
| `--output` | Output directory | `./generated_images` | any path |
| `--reference` | Reference image(s), repeatable | none | image path (up to 14) |

### Models

| | Lite (default) | Pro |
|---|---|---|
| Model ID | `gemini-3.1-flash-lite-image` | `gemini-3-pro-image` |
| Cost (approx.) | ~$0.034 / image | ~$0.134–$0.24 / image |
| Resolution | 1K | 1K / 2K / 4K |
| Best for | everyday images, fast iteration | dense text, infographics, 2K/4K |

## Gallery

Every generated image (from any project) is stocked into
`~/.ccskill-nanobanana/gallery/` (override with `CCSKILL_NANOBANANA_GALLERY_DIR`)
as plain files with a JSON sidecar — nothing database-backed to fall out of sync.

```bash
ccskill-nanobanana browse
```

If [ccskill-gallery](https://github.com/feedtailor/ccskill-gallery) is
installed, `browse` launches it — a cross-skill viewer that also picks up
ccskill-omniflash and ccskill-gptimage output. `--port`, `--bind`, and
`--no-open` are passed straight through to it. Without ccskill-gallery
installed, `browse` just points you to where the files live; nothing is
lost, there's simply no viewer to open.

## Output Files

```
generated_images/
├── 20260702_153045.png        # the image (extension auto-detected)
└── 20260702_153045.png.json   # metadata sidecar
```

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

## Updating

```bash
cd /path/to/ccskill-nanobanana && git pull
```

Symlinks pick up the update immediately; no re-install needed.

## Uninstalling

```bash
ccskill-nanobanana uninstall
```

Removes the command and skill symlinks. The repository, venv, and your
gallery store are kept intact.

## Testing

```bash
venv/bin/python -m pytest tests/ -v
```

All tests run offline (API calls are mocked; no charges).

## Specifications

- **Models**: `gemini-3.1-flash-lite-image` (Nano Banana 2 Lite) / `gemini-3-pro-image` (Nano Banana Pro)
- **Output format**: auto-detected from API response (PNG/JPEG/WebP)
- **Filename**: timestamp format (e.g., `20260702_153045.png`)
- **Watermark**: generated images include SynthID

## Troubleshooting

Run `ccskill-nanobanana doctor` first.

| Symptom | Fix |
|---|---|
| `command not found` | re-run `./install.sh`; ensure `~/.local/bin` is in PATH |
| API key error | set `GEMINI_API_KEY` (env var or `.env` in the repo root) |
| resolution error with lite | lite is 1K-only; drop `--resolution` or use `--model pro` |
| old `nano-banana-pro` skill remains | re-run `./install.sh` (auto-migrates) |

## License

MIT
