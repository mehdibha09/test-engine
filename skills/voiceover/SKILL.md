---
name: voiceover
description: Generate optional narration and word timestamps.
---
# voiceover

## When to use
Only for `mode: narrated`. The references have no voice; narration is a choice to add educational value.

## Inputs and outputs
- In: short.json narration lines.
- Out: voice/<scene>.wav, words.json.

## Method
1. Default: Kokoro am_michael, speed 1.08 (Apache-2.0, local, free).
2. `python -m engine voice --project <slug>`; unchanged lines are cached.
3. Listen to samples/voices/*.mp3 before changing voice.
4. If a name is mispronounced, respell it in narration (the caption will follow the respelling, so check).

## Numbers (from study/STYLE_BIBLE.md)
- Speed 1.0-1.15.
- Line max 14 words.
- Piper ryan voice is CC BY-NC-SA: never use it on a monetized channel.
- ElevenLabs free tier is non-commercial.

## Good
- "Three races. Three gold medals."

## Bad
- A 30-word sentence over a 2-second shot.

## Common mistakes
- Using a non-commercial voice.
- Narrating over the drop.

## Checklist
- [ ] Licence allows use
- [ ] No clipped words
- [ ] words.json regenerated after edits
