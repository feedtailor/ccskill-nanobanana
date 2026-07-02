# Prompting Guide — Nano Banana 2 Lite (gemini-3.1-flash-lite-image)

> Source: [Nano Banana image prompt guide](https://deepmind.google/models/gemini-image/prompt-guide/) - Google DeepMind

Nano Banana 2 Lite is optimized for lightning-fast, low-cost generation. It keeps
character consistency, precise editing, and real-world knowledge. Because each
image costs a fraction of Pro, the ideal workflow is **rapid iteration**:
generate, inspect, refine the prompt, regenerate.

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

Lite excels at iterative editing. Five proven strategies:

1. **Change the character** — swap the subject while keeping style, setting,
   and composition intact.
2. **Adjust the composition** — same subject from a different angle; only the
   new viewpoint details are generated.
3. **Alter the action** — change the pose or behavior of the character.
4. **Swap the setting** — replace the whole environment, or fine-tune a single
   element ("make it snow").
5. **Rethink the style** — reinterpret between photographic, illustration,
   manga, or other art styles.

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

- Resolution is fixed at 1K. If the user needs 2K/4K output or extremely
  dense text (complex infographics), switch to `--model pro`.
- Iterate instead of over-engineering: a good-enough prompt now plus one
  refinement round usually beats a single perfect prompt.
