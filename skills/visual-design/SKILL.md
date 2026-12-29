---
name: visual-design
description: Make art that matches the reference look and stays legally clean.
---
# visual-design

## When to use
Before storyboarding a new subject, or when art looks off.

## Inputs and outputs
- In: subject description.
- Out: assets/art/<name>_0..3.png cut-outs and bg_<name>.jpg.

## Method
1. Character sheet prompt: flat 2D vector, dark ink outlines, two-tone cel shading, warm rim light, 4 poses in a 2x2 grid, not overlapping, solid #00FF00 background, no green on clothes, no text.
2. `python assets/art/cutout.py sheet.png assets/art/<name> 4`.
3. Background prompt: vertical 9:16, same style, no people, no text, empty lower half.
4. No art available? Use `{"figure": "run"}` actors and `code:road|stadium|mountain|night|spotlight` backgrounds.
5. Record every new file in LICENSES.md.

## Numbers (from study/STYLE_BIBLE.md)
- 4 poses: moving, struggling, down, triumphant (or face close-up).
- Sticker outline #FFF3DC is added by the engine; do not draw it in the art.
- One accent per theme: dusk #FFC53D, ice #FF6B3D, crimson #FFD166.

## Good
- A runner with a bandaged knee, same bib number in all poses.

## Bad
- Stick figures; photographs; logos (Olympic rings, brand stripes).

## Common mistakes
- Text or logos generated inside art.
- Poses touching, so cut-outs merge.
- Likeness that could be taken as a photo of a real person.

## Checklist
- [ ] Same character across poses
- [ ] No logos or text
- [ ] No green spill
- [ ] Licence row added
