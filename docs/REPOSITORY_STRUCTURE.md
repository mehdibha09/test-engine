# Repository structure

`main` is the only branch. Recovery points are tags (`git tag -l`, for example `backup-before-main-cleanup-*`).

```
.
├── AGENTS.md              instructions for the AI model
├── README.md              overview, setup, quick start
├── TOOLS.md               tools, versions, licences, why chosen
├── LICENSES.md            licences of code, fonts, models, music and references
├── Makefile               setup, short, stage, stills, test, brand
├── requirements.txt       pinned Python dependencies
├── .env.example           optional settings (copy to .env; never commit .env)
├── channel.json           channel metadata (read by the previous engine, shorts/config.py)
│
├── engine/                current engine (Python, Skia, FFmpeg)
├── skills/                one SKILL.md per production stage
├── schema/                short.schema.json
├── study/                 reference study
│   ├── STYLE_BIBLE.md        permanent visual reference
│   ├── FINDINGS.md, *_ANALYSIS.md, FEATURES.md   Stage A analyses
│   ├── references/           per-video measurements (<video_id>.md / .meta.json)
│   └── analyze.py, asr.py, shots.py              study scripts
├── projects/              one folder per Short (see docs/PRODUCTION_GUIDE.md)
├── assets/                art/, fonts/, brand/ used by the engine
├── brand/                 brand kit generator and channel images
├── docs/
│   ├── BASELINE.md, AUDIT.md, ARCHITECTURE_PROPOSAL.md, ROADMAP.md   Stage A
│   ├── CHANNEL_STRATEGY.md   verified channel identity and policy
│   ├── PRODUCTION_GUIDE.md   how to produce a Short
│   ├── REPOSITORY_STRUCTURE.md   this file
│   ├── CHANGELOG.md
│   ├── REVIEW.md             review of the samples against the references
│   ├── samples/              Stage A proof-of-concept frames (poc-*.png)
│   ├── directions/           visual direction frames
│   ├── CHANNEL.md, FACEBOOK.md, CALENDAR.md   launch packages written by the previous engine
│   └── legacy/               documents of the previous engine and superseded notes
├── tests/                 pytest suite (make test)
│
├── shorts/                previous engine (kept intact)
├── stories/               previous engine input
├── output/                previous engine output (sample + brand images)
├── samples/voices/        voice comparison samples
└── music/README.md        music is not stored in Git
```

## Purpose of each major directory
| directory | purpose | rule |
|---|---|---|
| `engine/` | current engine; reads paths from `engine/config.py` | do not move `assets/`, `projects/`, `schema/`, `study/` without updating `config.py` |
| `skills/` | reusable method for each stage | permanent; no per-Short content |
| `study/` | evidence and permanent style reference | no per-Short content; downloaded videos and frames stay outside Git |
| `projects/` | everything specific to one Short | one folder each |
| `assets/` | art and fonts used by the engine | generated one-off media belongs in the project |
| `docs/` | reports, strategy, guides | one authoritative file per topic |
| `docs/legacy/` | previous engine docs and superseded notes | historical, not maintained |
| `tests/` | automated tests | run before every push |
| `shorts/`, `stories/`, `output/` | previous engine | untouched; guide is `docs/legacy/LEGACY_README.md` |

## Single source of truth
| topic | file |
|---|---|
| AI-model rules | `AGENTS.md` |
| Visual style | `study/STYLE_BIBLE.md` |
| Production process | `docs/PRODUCTION_GUIDE.md` |
| Tools and versions | `TOOLS.md` (the older `docs/TOOLS.md` is `docs/legacy/TOOLS.md`) |
| Channel identity | `docs/CHANNEL_STRATEGY.md` |
| Current state of the code | `docs/BASELINE.md`, `docs/AUDIT.md` |
| Future design (not implemented) | `docs/ARCHITECTURE_PROPOSAL.md`, `docs/ROADMAP.md` |

## Why the engine was not split into subpackages
The engine is a flat package of ten modules with relative imports and a test suite that imports them by name. Splitting it into `core/`, `audio/`, `rendering/` and so on would change every import without changing behaviour, which is outside a cleanup. Skills such as `image-generation` and `cinematography` have no content yet, so no empty directories were created for them.

## Known open items (deliberately not changed during cleanup)
These are listed in `docs/AUDIT.md` as work for the next stage:
- `engine/config.py` defaults `WATERMARK` to `@NotDoneYetStories`, and `channel.json` has the handle `@TheyGotBackUp`. The verified identity is `THEY GOT BACK UP` / `@TheyGotBackUps` (`docs/CHANNEL_STRATEGY.md`).
- `channel.json`, `brand/kit.json`, `docs/CHANNEL.md`, `docs/FACEBOOK.md` and `docs/CALENDAR.md` use the spelling `@TheyGotBackUp` (no final `s`), and `brand/new-channel/` belongs to an earlier "Not Done Yet" channel proposal that Stage A replaced.
- Music tracks used in the sample renders are not licence-verified (`LICENSES.md`).
- `engine/qc.py` can pass renders that look weak (`docs/BASELINE.md`).
