# AGENTS.md

Make one original Short in the reference style. Read `study/STYLE_BIBLE.md` first, then use the skills in this order.

| # | skill | stage command | file you review |
|---|---|---|---|
| 1 | skills/research | `python -m engine research --topic "..."` | research.json |
| 2 | skills/script | `... script --project <slug>` | script.json |
| 3 | skills/visual-design | art prompts, `assets/art/cutout.py` | assets/art/ |
| 4 | skills/music | edit `music` in script.json | - |
| 5 | skills/storyboard | `... storyboard --project <slug>` then `make stills P=<slug>` | short.json, stills.jpg |
| 6 | skills/animation | edit short.json | short.json |
| 7 | skills/voiceover (narrated only) | `... voice --project <slug>` | words.json |
| 8 | skills/captions (narrated only) | part of render | - |
| 9 | skills/sound-design + skills/montage | `... mix --project <slug>` | timeline.json, audio.wav |
| 10 | (render) | `... render --project <slug>` | video.mp4 |
| 11 | skills/quality-control | `... qc --project <slug>` | qc.json + your own eyes |
| 12 | skills/publishing | `... publish --project <slug>` | publish.md |

Rules that never bend: no stickmen; no unsourced claim; no logos or watermarks from others; never commit `.env`, music files or tokens; a finished render is not a finished video until QC passes and you have looked at it.
Code map: `engine/` (templates.py = scene types, gfx.py = drawing, audio.py, voice.py, render.py, qc.py), `schema/`, `projects/<slug>/`, `tests/` (`make test`). `shorts/` is the previous engine, kept for reference.
