# Shorts engine

One command turns a topic into a 1080x1920, 60 fps illustrated Short in the style studied in `study/`: painted hook, sticker-outlined hero, beat-locked cuts, flashes, speed-line impact frames, word slams, counters, synthesized effects, -14 LUFS, QC report and upload sheet.

## Setup (clean machine)
```bash
sudo apt-get install -y ffmpeg libegl1 libgl1 libfontconfig1 python3-venv
git clone https://github.com/mehdibha09/test-engine && cd test-engine
make setup models music      # music is the owner's Drive folder; optional
cp .env.example .env         # optional keys only
make test
```

## Make a Short
```bash
make short TOPIC="Kerri Strug"                 # music-only, like the references
make short TOPIC="Kerri Strug" MODE=narrated   # voice + word-synced captions
```
This runs research → script → storyboard → voice → mix → render → qc → publish into `projects/<slug>/`.

**Be realistic about the one-command result:** without an LLM the script is a rough extract from Wikipedia and the characters are simple code-drawn figures. To reach sample quality:
1. Rewrite `script.json` (`skills/script`).
2. Generate a pose sheet and backgrounds, cut them out (`skills/visual-design`), and point actors at them.
3. `python -m engine short --project <slug> --from storyboard --force`
4. Review `qc.json`, `make stills P=<slug>` and watch the video.

Re-run one stage: `make stage S=render P=<slug>`. Existing research, script and short.json are kept unless you pass `--force`.

## Files per project
| stage | file |
|---|---|
| research | research.json |
| script | script.json |
| storyboard | short.json ([schema](schema/short.schema.json)) |
| voice | voice/, words.json |
| mix | timeline.json, audio.wav |
| render | video.mp4, thumbnail.jpg |
| qc | qc.json |
| publish | publish.md, publish.json |

## Samples
| video | mode | length |
|---|---|---|
| [`projects/akhwari-last-place/video.mp4`](projects/akhwari-last-place/video.mp4) | music | 55 s |
| [`projects/rudolph-leg-brace/video.mp4`](projects/rudolph-leg-brace/video.mp4) | narrated + captions | 32 s |
| [`projects/tabei-buried-everest/video.mp4`](projects/tabei-buried-everest/video.mp4) | music | 43 s |

The music in these files is **not licence-verified** (see `LICENSES.md`). Do not publish them as they are.

## Read next
`AGENTS.md` · `study/STYLE_BIBLE.md` · `docs/CHANNEL_STRATEGY.md` · `docs/REVIEW.md` · `TOOLS.md` · `LICENSES.md`

The previous engine (`shorts/`, `stories/`, `output/`) is untouched; its guide is `docs/LEGACY_README.md`.
