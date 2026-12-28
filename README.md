# test-engine: Relentless Ink Shorts Engine

Turn a story file (JSON) plus a few illustrations into a 1080×1920, 30 fps YouTube Short, with cuts on the beat,
parallax, sticker-outline characters, kinetic text, effects and synthesised sound design.

**Sample:** [`samples/cliff-young.mp4`](samples/cliff-young.mp4) (46 s, "He Came In Farm Boots")

## Quick start

```bash
npm install
pip install -r requirements.txt
python3 tools/fetch_music.py                     # downloads your Drive tracks into music/
node render.mjs stories/cliff-young.json         # -> out/cliff-young.mp4
node render.mjs stories/cliff-young.json --stills  # fast layout check, one frame per scene
npm run dev                                      # browser studio: preview, edit, export
```

`npm run build` creates a single file, `dist/index.html`, that works offline (add the MP3 inside the page).

## Make a new Short

1. `python3 tools/new_story.py terry-fox "Terry Fox"`
2. Generate the images listed in `art/terry-fox/PROMPTS.md`.
3. `python3 tools/cutout.py art/terry-fox assets/terry-fox`
4. Edit the text in `stories/terry-fox.json`.
5. `node render.mjs stories/terry-fox.json --stills`, fix, then render without `--stills`.

The browser studio bundles only the pilot's art. For another story, paste its JSON and use "Add your images".

Options: `--music file.mp3`, `--voice narration.mp3` (music is ducked), `--no-music`, `--out file.mp4`.

## Layout

| Path | What it is |
|---|---|
| `engine/core.js` | Renderer shared by the CLI and the browser |
| `engine/audio.js` | Sound effects generated in code |
| `render.mjs` | MP4 exporter |
| `stories/` | One JSON per episode |
| `art/`, `assets/` | Raw images, then engine-ready layers |
| `tools/` | Study, music, cutout, scaffold, banner |
| `src/` | Web studio |
| `brand/` | Channel avatar and banner |

Docs: [TOOLS.md](TOOLS.md) · [STYLE_GUIDE.md](STYLE_GUIDE.md) · [CHANNEL.md](CHANNEL.md)
