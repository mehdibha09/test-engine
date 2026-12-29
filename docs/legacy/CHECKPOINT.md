> **Superseded.** Written before Stage A. Its channel section ("Not Done Yet") was replaced by `../CHANNEL_STRATEGY.md`. Kept as history.

# Phase 1 checkpoint

You asked for approval here, and also asked not to be stopped with questions. I went on with the recommended option each time. Everything below can be changed without redoing the study.

## Findings
- All five references (VictoryPeak) were downloaded and measured: see `study/`.
- **None has narration or captions.** They are music-driven illustrated stories with words built into the world.
- Vector cel-shaded art, sticker-outlined hero, constant motion, beat flashes at about 97-99 BPM, a dark low point before the climax, -4 to -8 LUFS (clipping).

## Visual directions (frames in `docs/directions/`)
| | look | best for |
|---|---|---|
| A Painted dusk (`a.jpg`) | orange-purple, hook painted on the road | endurance stories; closest to the references (**default**) |
| B Warm room to night stadium (`b.jpg`) | intimate interior, then floodlights; captions | narrated biographies |
| C Ice daylight (`c.jpg`) | blue-white with coral accent | mountains, exploration |

## Engine stack
Python + Skia + FFmpeg + librosa, Kokoro and faster-whisper for the optional voice. Reasons and the Remotion / Motion Canvas / Manim comparison: `TOOLS.md`.

## Channel
New channel "Not Done Yet": `docs/CHANNEL_STRATEGY.md`.

## Questions that would change the build (current assumption in brackets)
1. Narration or music-only as the default? [music-only, like the references; narrated supported]
2. Do you have rights to the Drive tracks? [unknown; samples must not be published with them]
3. What is stickmain's analytics and language? [not found; new channel]
4. Real athletes or fictional heroes? [real, historical, stylised]
