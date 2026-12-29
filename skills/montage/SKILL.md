---
name: montage
description: Edit picture to the music.
---
# montage

## When to use
After choosing the track, and when pacing drags.

## Inputs and outputs
- In: short.json, track beat analysis.
- Out: timeline.json (scene times are detected beats).

## Method
1. Choose a track; set `music.start` (storyboard aligns the drop to the `drop` scene).
2. Arrange energy: calm setup, busy pressure, silence/blackout, slam, montage, drop.
3. `python -m engine mix --project <slug>` then `render`.
4. Watch the whole video twice: once muted, once eyes closed.

## Numbers (from study/STYLE_BIBLE.md)
- Every cut on a detected beat (QC reports cuts_on_beat).
- Silence or near silence 1-3 s before the climax.
- First cut before 5 s.

## Good
- Three one-word slams on three beats.

## Bad
- Cuts placed by seconds that ignore the beat.

## Common mistakes
- Editing timeline.json by hand (it is regenerated).
- Drop landing on a low moment.

## Checklist
- [ ] cuts_on_beat >= 0.9
- [ ] Muted watch still tells the story
- [ ] Drop = climax
