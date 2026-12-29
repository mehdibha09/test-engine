> **Historical guide for the previous engine** (`shorts/`, `stories/`, `output/`). The current engine is described in `../../README.md`.

# THEY GOT BACK UP - shorts engine

Turn one `story.json` and nine illustrations into an animated, beat-synced 1080x1920 Short
with a complete YouTube upload package.

**Sample:** [`output/derek-redmond/derek-redmond.mp4`](../../output/derek-redmond/derek-redmond.mp4) - "He Didn't Finish Alone" (39 s)

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m shorts fetch-music                          # your Google Drive tracks -> music/
python -m shorts render derek-redmond                 # -> output/derek-redmond/derek-redmond.mp4
python -m shorts package derek-redmond                # -> output/derek-redmond/youtube/
python -m shorts brand                                # -> output/brand/ (YouTube + Facebook)
```

## Commands

| Command | What it does |
|---|---|
| `render <story> [--preview]` | animate, mix sound, encode |
| `audio <story>` | export only the soundtrack to listen before rendering |
| `stills <story>` | contact sheet of every scene |
| `package <story>` | title options, description, tags, pinned comment, captions, thumbnails |
| `brand` | avatar, banners, Facebook posts and launch docs from `brand/kit.json` |
| `new <slug>` | scaffold a story and its art prompts |
| `study <urls or files>` | cuts, tempo, drop, contact sheet of reference videos |
| `fetch-music` | download music (not stored in git for copyright reasons) |

## Layout
```
shorts/     assets (green screen, outline) · rig (puppet warp) · scenes (14 templates)
            fx · text · audio · render · package · study · new_story
stories/    derek-redmond/ (story.json + art) · _template/
assets/     fonts
output/     finished video and YouTube package
docs/       STUDY.md · TEMPLATE.md · TOOLS.md · CHANNEL.md
```

## Docs
- [Study of the reference Shorts](STUDY.md)
- [Story template and how to make the next one](TEMPLATE.md)
- [Tools needed and used](TOOLS.md)
- [YouTube channel package](../CHANNEL.md)
- [Facebook package](../FACEBOOK.md)
- [Calendar and launch checklist](../CALENDAR.md)

## Limits
- Movement is 2D cut-out animation (pose swaps and mesh warping), not hand-drawn frame by frame.
- Art comes from an image generator; consistency depends on your prompts.
- No voice-over.
- Music licensing is your responsibility - see `docs/CHANNEL.md`.
