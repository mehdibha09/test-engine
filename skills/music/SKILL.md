---
name: music
description: Choose and license the music bed.
---
# music

## When to use
Every video.

## Inputs and outputs
- In: music/ folder (not in git).
- Out: short.json `music` {file, tempo, start}.

## Method
1. `make music` fetches the owner's Drive folder.
2. Set `"music": "<part of filename>"` in script.json.
3. No tracks: the engine synthesizes its own bed (fully yours).
4. Before publishing, confirm rights or replace with a YouTube Audio Library track.

## Numbers (from study/STYLE_BIBLE.md)
- 95-118 BPM (references 97-100).
- Master -14 LUFS, peak <= -1.5 dBTP.

## Good
- Slowed instrumental with a clear drop.

## Bad
- A chart song ripped from a video.

## Common mistakes
- Assuming a free download means free to use.
- Same track on consecutive videos.

## Checklist
- [ ] Licence noted in LICENSES.md
- [ ] Tempo detected sensibly (check cuts by ear)
