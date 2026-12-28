# test-engine — NEVER ERASED Shorts Engine

Turns a few lines of text into a silent stickman motivation Short:
**1080×1920, 30 fps, H.264 + AAC, -14 LUFS, plus a cover image.**

## Quick start

```bash
npm install
# .env  ->  DATABASE_URL=postgresql://user:password@host:5432/dbname
npx drizzle-kit push      # drizzle.config.json holds the database URL it uses
npm run build && npm start
```

Open http://localhost:3000, pick a template, fill the lines, **Generate short**, edit, **Export MP4**.

### Without the web app

```bash
node scripts/render.ts --template weight -o renders/weight.mp4
node scripts/render.ts stories/bell.json -o renders/bell.mp4
node scripts/render.ts stories/bell.json -o renders/check.mp4 --stills 0,5,12   # quick images
```

## Templates

| id | Name | Idea |
|---|---|---|
| `weight` | Hidden Weight | judgement → hidden burdens → fall → gold rise → question |
| `bell` | The Quit Bell | a bell that ends the pain, and the choice not to ring it |
| `counter` | Day 1 → Day 365 | a number that keeps climbing |
| `door` | Guess Who He Becomes | open loop: who walks out? |

## Story format

A story is JSON (examples in `stories/`, rules in `src/engine/types.ts`):

| Scene field | Values |
|---|---|
| `duration` | 0.4-15 s (whole video max 60 s) |
| `set` | stairs, road, room, gym, summit, void |
| `mood` | cold, night, storm, warm, dawn, dark |
| `action` | stand, walk, run, climb, drag, fall, crawl, kneel, rise, pushup, pullup, sit, punch, celebrate |
| `text`, `textStyle` | `\n` new line, `*word*` accent colour; hook, caption, punch, final |
| `camera` / `transition` | static, push, pull, shake, tilt / cut, flash, black, whip, blink |
| `weather`, `sfx` | snow, rain, embers, dust / boom, whoosh, crack, bell, heartbeat, riser, chain, tick, shine |
| `cracks`, `gold`, `energy` | damage 0-1, gold scars, music intensity 0-1 |
| `burdens`, `counter`, `crowd`, `prop` | labelled blocks, climbing number, watchers, bell or door |

To add a formula, add one entry to `src/engine/templates.ts`.

## Layout

```
src/engine/     renderer, rig, sets, audio, templates (used by browser and export)
src/app/        studio, playbook, API
scripts/        render.ts (export), study.sh (analyse reference videos)
stories/        example stories
docs/           STUDY.md · TOOLS.md · CHANNEL.md
music/          your own tracks (ignored by git)
```

## Before putting it online

The studio has **no login**: anyone with the address can create, delete and render stories, and fetch files
in `music/`. Add authentication before hosting it publicly. It renders one video at a time and needs a
server that can run a child process and write to disk (not a serverless function).
