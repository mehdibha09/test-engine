# The `stage` scene type

Keyframed puppet acting on a procedural set. Use it when characters must *do* something (run, fall, swim,
punch, grab, pull). The cut-out templates in `engine/templates.py` are unchanged.

| file | role |
|---|---|
| `engine/rig.py` | skeleton, named poses, beat-locked cycles (run, swim, tread, punch), two-bone IK, faces, scarf, lantern |
| `engine/world.py` | night lake, ice cross-section with water below, holes, slabs, cracks, bubbles, shards, snow |
| `engine/stage.py` | the template: camera keys, actors, effects, air meters, titles, bloom |

Working example: `projects/under-the-ice/build_board.py`, which writes `short.json`.

## Scene params
- `set`: `surface` or `under`.
- `cam`: `[[p, x, y, zoom], ...]`, `p` = 0..1 of the scene.
- `actors`: `{who: "calm"|"rage", scale, keys: [[p, x, y, pose, {roll, mood, face}]]}` plus optional `air [from, to]`,
  `lantern`, `lantern_until`, `ik [{side, from, ramp, target: [x, y] | "rage.hand_f"}]`, `waterline`, `clip_top`, `tag`.
- `fx`: `trail`, `hole`, `slab`, `crack`, `hits` (one impact every N beats, damage accumulates), `bubbles`,
  `shards`, `ice_over`, `lantern_drop`, `flash`. Their times (`at`, `from`, `every`) are in beats.
- `titles`: `{lines, from, to, y, size}`; a line starting with `*` takes the accent colour.
- also `shake [[beat, strength]]`, `red [from, to]`, `gap [x, half_width, open]`, `ghosts`, `dim`, `draw_order`.

Scene-level `muffle: true` low-passes the music (under water).
New sounds: `crack`, `splash`, `bubbles`, `punch`, `gasp`.

## Commands
```bash
python projects/under-the-ice/build_board.py
python -m engine stills --project under-the-ice
python -m engine mix    --project under-the-ice
SHORTS_WORKERS=2 python -m engine render --project under-the-ice   # run only one render at a time on 2 GB RAM
python -m engine qc     --project under-the-ice
```
Without the music file in `music/`, the engine uses its own synthesized bed; rebuild the mix to get that version.

## Adding a character or pose
Add colours to `LOOKS` and a pose to `POSES` (angles in degrees: 0 down, 90 forward, 180 up).
