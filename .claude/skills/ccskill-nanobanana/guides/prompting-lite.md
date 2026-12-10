# Prompting Guide — Nano Banana 2 Lite (gemini-3.1-flash-lite-image)

> Source: [Nano Banana image prompt guide](https://deepmind.google/models/nano-banana/prompt-guide/) - Google DeepMind

Nano Banana 2 Lite is optimized for lightning-fast, low-cost generation. It keeps
character consistency, precise editing, and real-world knowledge. Because each
image costs a fraction of Pro, the ideal workflow is **rapid iteration**:
generate, inspect, refine the prompt, regenerate.

Lite is no longer this skill's default; nb3 is. Choose Lite when speed matters
most. In one trial with this CLI and the same prompt, Lite made a 1K image in
3.8 s for about $0.034, versus 8.5 s and about $0.039 on nb3. In that trial
Lite also added objects the prompt did not ask for (bookshelves, a framed
print), while nb3 drew only what was named.

## The 5 Core Prompt Components

Structure every prompt around these five elements:

1. **Style** — Are you creating an illustration, a photograph, or a watercolor
   painting? Include the aesthetic direction (retro-future, abstract, etc.).
2. **Subject** — Who or what is in the image? Describe appearance, outfit,
   posture in concrete detail.
3. **Setting** — Where does the scene take place? A cafe on Mars, a cluttered
   alchemist's library, a sun-drenched meadow at golden hour. Include time of
   day and quality of light.
4. **Action** — What's happening? Is something falling? Floating?
5. **Composition** — Portrait or landscape? Extreme close-up, wide shot, or
   low-angle shot?

Example combining all five:

```
A watercolor illustration of an elderly clockmaker (subject) carefully
repairing a golden pocket watch (action) at a cluttered workbench lit by
warm lamplight (setting), extreme close-up on his hands (composition),
soft washes of muted color (style).
```

## Editing Strategies (with --reference)

Five strategies from the DeepMind guide:

1. **Change the character** — swap the subject while keeping style, setting,
   and composition intact.
2. **Adjust the composition** — same subject from a different angle; only the
   new viewpoint details are generated.
3. **Alter the action** — change the pose or behavior of the character.
4. **Swap the setting** — replace the whole environment, or fine-tune a single
   element ("make it snow").
5. **Rethink the style** — reinterpret between photographic, illustration,
   manga, or other art styles.

Google's own pages disagree on how well Lite edits. The Gemini API image
generation page says Lite is "not optimized for multiple reference inputs or
multi-turn sequential editing", while the Lite model page lists fast multi-turn
local edits as a key feature. If an edit must leave the rest of the image
untouched, or uses several reference images, prefer nb3, the default (see
[prompting-nb3.md](prompting-nb3.md)).

## Advanced Techniques

- **Text rendering**: Enclose desired words in quotes (e.g., "Happy Birthday")
  and describe the typography style, like a "bold sans-serif font" or "neon
  cursive signage".
- **Localization**: Specify the target language and regional cultural cues.
  Provide the exact translated text in quotes.
- **Aspect ratio**: Describe the format ("widescreen backdrop", "vertical
  social post") in addition to passing `--aspect`.
- **Character consistency**: Upload clear reference images and assign a
  distinct name to each character, then refer to them by name.

## Lite-Specific Notes

- Pass `--model lite`; without it the CLI uses nb3.
- Resolution is fixed at 1K. If the user needs 2K/4K output or extremely
  dense text (complex infographics), use nb3 (the default) or `--model pro`.
- Transparent backgrounds, layer decomposition, layered SVG, upscaling, mask
  editing, and 8K are nb3 only.
- `--thinking` accepts `minimal` (default) or `high`.
- Iterate instead of over-engineering: a good-enough prompt now plus one
  refinement round usually beats a single perfect prompt.
