> **Historical (previous engine).** Kept for reference; see `../../README.md` and `../PRODUCTION_GUIDE.md` for the current process.

# The story template: how to make the next Short

## The 5-act skeleton (about 39 s)

| # | Template | Sec | Job | Caption rule | Sound |
|---|---|---|---|---|---|
| 1 | `hook_ground` | 2.2 | Stop the swipe: impossible number or question | 3 short lines, last one red | boom |
| 2 | `flashback` | 2.5 | The first failure | year + fact | whoosh |
| 3 | `montage` | 2.6 | The price paid | 3 words | hit on beats |
| 4 | `start_line` | 3.0 | The big chance | place + year | heartbeat, gun |
| 5 | `running` | 2.4 | Hope: it is working | 4 words | steps |
| 6 | `injury` | 3.2 | Everything breaks | what broke | snap, music ducks |
| 7 | `closeup` | 2.8 | Feel it | what was lost | heartbeat |
| 8 | `get_up` | 3.4 | Refusal | the choice | riser |
| 9 | `stands_watch` | 1.9 | Someone notices | tease, no name | whoosh |
| 10 | `mentor_runs` | 2.3 | **The drop**: who it is | 2 words, huge | boom |
| 11 | `walk_together` | 4.2 | The image people share | one quote | crowd |
| 12 | `embrace` | 2.5 | Let it breathe | 2 short sentences | crowd |
| 13 | `ovation` | 2.3 | The world reacts | a number | cheer |
| 14 | `finish` | 3.6 | Verdict, then the truth | stamp + answer | hit, ting |

## Make one

```bash
python -m shorts new kerri-strug --title "One Jump Left" \
  --hero "young gymnast, small, hair in a bun, white and red leotard" \
  --mentor "big older coach, moustache, blue tracksuit" \
  --place "an indoor gymnastics arena"
```
1. Generate the 9 images from `stories/kerri-strug/PROMPTS.md` into `art/`.
2. Edit `story.json`: captions, facts, sources.
3. `python -m shorts stills kerri-strug` to review every scene in seconds.
4. `python -m shorts render kerri-strug` then `python -m shorts package kerri-strug`.

Templates are built around a runner (run cycle, start line). For another sport, keep the same
slot names and describe the equivalent pose in the prompt, or reorder/drop scenes. A completely
new kind of movement needs a new function in `shorts/scenes.py`.

## story.json reference

| Key | Meaning |
|---|---|
| `seconds` | scene length (cuts then snap to the nearest beat) |
| `transition` | `punch`, `flash`, `whip`, `dip` |
| `caption` | `\|` = new line, `*word` = gold, `!word` = red |
| `caption_at`, `caption_y`, `caption_size` | delay, position, size |
| `drop: true` | this scene starts exactly on the music drop |
| `music_fx` | per-scene music edit: `open_up old_radio pump close_down tape_stop underwater rise stutter drop wide dream echo_out none` (defaults come from the template) |
| `music.edit: false` | use the track untouched |
| `music.drop_at`, `music.offset` | override the automatic drop detection |
| `sfx` | `boom whoosh snap gun heartbeat crowd steps riser ting`, with `at`, `seconds`, `gain`, `duck` |

The `closeup` tear and eye highlights are placed for the sample face. For new art, adjust
`"tear_x"` and `"glints": [[x, y], [x, y]]` (0..1 of the face image).

## Rules that keep it watchable
- Frame 0 must make sense with sound off and no motion.
- One idea per scene, 8 words maximum on screen.
- Do not reveal the rescuer before the drop.
- End on the image that started it (same track, same sunset) so the loop feels natural.
- Every number on screen needs a source in `facts`.
