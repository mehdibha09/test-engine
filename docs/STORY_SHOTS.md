# Story shots (hand-directed Shorts)

For character stories the topic templates are too coarse. A Short can instead direct every shot itself.

| file | what it gives you |
|---|---|
| `engine/cast.py` | clothed, cel-shaded characters with faces and emotions, two-bone IK, beat-locked walk/run, pose blending, props (coat) |
| `engine/sets.py` | cached parallax sets (night race, shop, pawn shop, home, winter street), speech bubbles, captions, confetti |
| `engine/score.py` | original synthesized score written from each scene's `cue` |
| template `shot` | `params: {script, name}` calls `SHOTS[name](canvas, scene)` in the Short's `shots.py` |
| transitions | `whip`, `zoom` (in addition to `cut`, `flash`, `black`) |
| sounds | `coins`, `shopbell`, `snowstep`, `step`, `thud`, `cloth`, `breath` |

## Make one
```bash
python projects/she-needed-to-win/build_board.py
python -m engine mix    --project she-needed-to-win
python -m engine stills --project she-needed-to-win
python -m engine render --project she-needed-to-win
python -m engine qc     --project she-needed-to-win
```
Scene lengths are whole beats; `gait(look, scene.beat)` puts footfalls on the music grid.
