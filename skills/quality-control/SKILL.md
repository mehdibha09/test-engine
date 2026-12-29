---
name: quality-control
description: Prove the video is right by inspecting the file.
---
# quality-control

## When to use
After every render, before publishing.

## Inputs and outputs
- In: video.mp4, timeline.json, research.json.
- Out: qc.json.

## Method
1. `python -m engine qc --project <slug>`; every check must pass.
2. Extract frames: `ffmpeg -i video.mp4 -vf fps=2,scale=180:320,tile=10x6 sheet.jpg` and look at every tile.
3. Listen on phone speaker and headphones.
4. Score 1-10 vs references: hook, pacing, graphics, motion, captions, sound. Fix anything under 7.

## Numbers (from study/STYLE_BIBLE.md)
- 1080x1920 H.264/AAC, 15-60 s, -14 +/-1 LUFS, true peak <= -1 dBTP, no blank frames, freeze <= 1 s, text inside safe area.

## Good
- Finding a title hidden by a head in the sheet and fixing it.

## Bad
- "The render finished, ship it."

## Common mistakes
- QC cannot see characters covering text or bad anatomy: your eyes must.
- Ignoring intentional black (blackout) vs broken black.

## Checklist
- [ ] qc.json passed
- [ ] Contact sheet reviewed
- [ ] Audio listened to
- [ ] Claims re-read
