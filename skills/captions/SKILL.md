---
name: captions
description: Word-synced captions for narrated videos.
---
# captions

## When to use
`mode: narrated` only.

## Inputs and outputs
- In: words.json.
- Out: burned-in captions.

## Method
1. Captions come from the script text; times from faster-whisper.
2. Groups of up to 3 words / 16 characters, broken at punctuation.
3. Active word yellow #FFD23F, white otherwise, black stroke, pop-in 0.14 s.

## Numbers (from study/STYLE_BIBLE.md)
- Anton up to 104 px, centred at y 1340 (of 1920).
- Music mode: no captions (matches references).

## Good
- AT FIVE, / POLIO WEAKENED / HER LEFT LEG.

## Bad
- A full sentence in small type at the bottom edge.

## Common mistakes
- Painted hook text colliding with captions: move the quad up.
- Not re-running voice after editing narration.

## Checklist
- [ ] Spelling matches script
- [ ] No overlap (QC)
- [ ] Timing checked at 3 points
