# AGENTS.md

Instructions for the AI model working in this repository. Make one original Short in the reference style. Read `study/STYLE_BIBLE.md` first, then use the skills in this order.

## Where things live (one authoritative place each)

| what | where |
|---|---|
| Rules for the AI model (this file) | `AGENTS.md` |
| Permanent visual reference | `study/STYLE_BIBLE.md` (analyses in `study/*.md`, per-video measurements in `study/references/`) |
| How to produce a Short | `docs/PRODUCTION_GUIDE.md` |
| Reusable production skills | `skills/<stage>/SKILL.md` |
| Channel identity and YouTube policy | `docs/CHANNEL_STRATEGY.md` |
| Stage A reports (baseline, audit, proposal, roadmap) | `docs/` |
| Directory map | `docs/REPOSITORY_STRUCTURE.md` |
| **One Short** (script, storyboard, plans, assets, renders) | `projects/<slug>/` only |
| Previous engine and its docs | `shorts/`, `stories/`, `output/`, `docs/legacy/` |

Never put one Short's script, storyboard or plans into `AGENTS.md`, `study/`, `skills/` or `docs/`. Never put permanent rules into `projects/`.

## Pipeline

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

## Rules that never bend
- No stickmen; no unsourced claim; no logos or watermarks from others.
- Never commit `.env`, music files, tokens or API keys.
- The YouTube channel name, handle and identity are fixed (`THEY GOT BACK UP`, `@TheyGotBackUps`; see `docs/CHANNEL_STRATEGY.md`). Do not rename or replace them.
- A finished render is not a finished video until QC passes and you have looked at it.
- Keep generated media (renders, voice, stills, audio.wav, model files, downloaded references) out of Git unless it is an intentional sample.
- `main` is the only branch. Commit to `main`; use tags for recovery points. Never force-push.

## Code map
`engine/` (templates.py = scene types, gfx.py = drawing, audio.py, voice.py, render.py, qc.py, config.py = paths), `schema/`, `projects/<slug>/`, `tests/` (`make test`). Paths are resolved from the repository root in `engine/config.py`, so do not move `assets/`, `projects/`, `schema/` or `study/` without updating it. `shorts/` is the previous engine, kept for reference.

## Status of the architecture proposal
`docs/ARCHITECTURE_PROPOSAL.md` describes a possible future design. It is **not implemented**. Do not assume its tools or `short.json` v2 exist.
