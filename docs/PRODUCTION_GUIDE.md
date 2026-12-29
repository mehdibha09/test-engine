# Production guide: how to make a Short

This guide describes the process. Permanent rules live elsewhere and are not repeated here:
- AI-model instructions: `AGENTS.md`
- Visual reference: `study/STYLE_BIBLE.md`
- Per-stage method: `skills/<stage>/SKILL.md`
- Channel identity and policy: `docs/CHANNEL_STRATEGY.md`

## Process
1. **Brief.** Choose the story and write `BRIEF.md` in a new `projects/<slug>/` folder (one sentence hook, target length, mode: `music` or `narrated`).
2. **Research** (`skills/research`). Sourced facts only. Output `research.json` and, for people reading it, `RESEARCH.md`.
3. **Script** (`skills/script`). Output `script.json` and `SCRIPT.md`. Every factual line carries an exact-quote claim.
4. **Storyboard and visual direction** (`skills/storyboard`, `skills/visual-design`). Output `short.json`, `STORYBOARD.md`, `VISUAL_DIRECTION.md`; generate art into the project's assets.
5. **Animation plan** (`skills/animation`). `ANIMATION_PLAN.md`; edit `short.json`.
6. **Audio** (`skills/voiceover`, `skills/music`, `skills/sound-design`, `skills/captions`). `AUDIO_PLAN.md`. Only licence-verified music.
7. **Montage** (`skills/montage`). `MONTAGE_PLAN.md`; `python -m engine mix --project <slug>` writes `timeline.json`.
8. **Render** (`python -m engine render --project <slug>`).
9. **QC** (`skills/quality-control`). `qc.json` plus watching the video; write `QA_REPORT.md`.
10. **Publish** (`skills/publishing`). `publish.md`, `publish.json`.

Run everything automatically with `make short TOPIC="..."`, then refine by stage as described in `README.md`.

## Per-Short project layout
Every Short lives in its own folder. Nothing about one Short goes anywhere else.

```
projects/
└── short-name/
    ├── BRIEF.md
    ├── RESEARCH.md
    ├── SCRIPT.md
    ├── STORYBOARD.md
    ├── VISUAL_DIRECTION.md
    ├── ANIMATION_PLAN.md
    ├── MONTAGE_PLAN.md
    ├── AUDIO_PLAN.md
    ├── short.json
    ├── prompts/
    ├── assets/
    ├── audio/
    ├── timeline/
    ├── renders/
    └── QA_REPORT.md
```

| item | content |
|---|---|
| `BRIEF.md` | topic, hook, mode, length, constraints |
| `RESEARCH.md` | sources and verified facts |
| `SCRIPT.md` | beats, on-screen words, narration |
| `STORYBOARD.md` | shot list |
| `VISUAL_DIRECTION.md` | theme, colour accent, art direction for this Short |
| `ANIMATION_PLAN.md` | motion per shot |
| `MONTAGE_PLAN.md` | cut rhythm, transitions |
| `AUDIO_PLAN.md` | voice, music licence, sound effects |
| `short.json` | machine-readable storyboard, validated by `schema/short.schema.json` |
| `prompts/` | image-generation prompts |
| `assets/` | this Short's art |
| `audio/` | voice, music cuts |
| `timeline/` | mix timeline |
| `renders/` | video and thumbnail |
| `QA_REPORT.md` | QC result and reviewer notes |

Create only the files and folders a Short actually needs; do not add empty placeholders.

### What the current engine writes
The engine in `engine/` predates this layout and writes its stage files flat into `projects/<slug>/`: `research.json`, `script.json`, `short.json`, `words.json`, `timeline.json`, `audio.wav`, `voice/`, `video.mp4`, `thumbnail.jpg`, `qc.json`, `publish.md`, `publish.json`. Keep those where the engine puts them; add the human-authored `*.md` plans beside them. Moving engine output into `timeline/` and `renders/` would require engine changes and is out of scope for the repository cleanup.

The three existing sample projects (`akhwari-last-place`, `rudolph-leg-brace`, `tabei-buried-everest`) keep their original engine output. Their art lives in `assets/art/`, where `engine/config.py` looks for it.

## What stays out of Git
Voice files, `audio.wav`, `stills*.jpg`, `*.wav`, `*.beats.json`, music tracks, `models/`, `.venv/`, `refs/`, `analysis/` and `.env` (see `.gitignore`). Rendered `video.mp4` files are committed only for the three intentional samples.
