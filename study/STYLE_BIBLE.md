# Style bible

Measured from the five downloaded files (see `study/<id>.md`). "Estimate" marks what the files cannot prove.

## The five at a glance
| video | length | changes | median segment | LUFS / dBTP | BPM | on beat | views |
|---|---|---|---|---|---|---|---|
| There Was No Way Out | 59.9 s | 49 | 0.62 s | -8.2 / +0.8 | 97.5 | 71% | 359k |
| One Miss Changes Nothing | 38.5 s | 22 | 0.77 s | -6.0 / +1.5 | 99.4 | 64% | 8.9k |
| One Ring and the Pain Stops | 59.9 s | 22 | 1.22 s | -7.3 / -0.3 | 99.4 | 68% | 776k |
| One Round Left | 54.9 s | 14 | 1.98 s | -4.3 / +3.2 | 97.5 | 29% | 436k |
| Never Give Up | 54.9 s | 24 | 0.62 s | -4.3 / +2.8 | 99.4 | 8%* | 2.59M |

\* librosa's beat phase is offset on this track; its word slams are exactly 0.600 s apart (35.35, 35.95, 36.57), which is the beat period.

## Rules (all five)
1. **No narrator, no captions.** Story is told by pictures, music and a few words built into the world. (This corrects the usual assumption for Shorts.)
2. Fan-art true stories about struggle, one hero, one obstacle.
3. Flat 2D vector art, 2-3 tone cel shading, dark ink lines, warm rim light; the hero often has a **warm-white sticker outline + soft glow**.
4. Painterly-flat backgrounds with depth: perspective road/canyon/stadium, soft blur behind close-ups, vignette.
5. **Something moves in 90-97% of frames.** Camera always pushes, pulls or follows; particles (dust, rain, snow, bubbles).
6. White flash pulses on beats in high-energy passages.
7. One watermark, centred, small, ~60% white, at 0.74-0.87 of frame height.
8. 1080x1920 at 60 fps.
9. A structural low point with darkness or near-silence before the climax (black frame, fade, or blink).
10. Titles: 3-6 words, Title Case, a rule or tension, no hero name, no emoji. Hashtags and the name go in the description, with a "fan-made, some scenes imagined" note.
11. Music around 97-100 BPM, slowed phonk/funk character (estimate: genre by ear cannot be done here; tempo is measured).

## Options (where they differ)
| element | variants seen |
|---|---|
| Hook | question painted on ground / hidden face then reveal / peak action first / giant word behind hero |
| Transitions | white flash, eye blink, iris, glove or steam-cloud wipe, hazard-stripe wipe, light morph, black |
| Climax device | silhouette strobe, red-cream speed-line impact frame, word-per-beat slam, counter passing a record |
| Text | painted on terrain, in the sky, on a sign/tape/LED board, or none at all |
| Ending | seamless loop (1 of 5), second-person line, quiet memory, celebration |
| Palette | one mood per video, sometimes a second for flashbacks |

## Measured palettes (k-means over 20 frames each)
- Canyon: #98523A #6B322B #C2835B #28111A #CEDCE4 #363756
- Stadium: #0C2F3B #090A0D #2F3E73 #4858AB #7884DA #5F1721
- Desert run: #0C0B0E #3D261B #73472D #343849 #B16D41 #DB9C6D
- Boxing: #352121 #0F090C #503838 #81442B #725364 #A2704C
- Gym: #04080D #222128 #363F4B #7E4129 #5F646B #9C958F

## Fonts and software (estimates)
- Title capitals look like **Anton** or a near relative (condensed heavy grotesque); hook lettering on terrain looks hand-brushed. Watermark looks like **Poppins**.
- Likely made with a vector animation tool or a custom 2D compositor over illustrated, rigged characters; AI image tools may be involved. The files cannot show which.

## Pacing ranges the engine targets
| parameter | reference | engine |
|---|---|---|
| duration | 38-60 s | 30-55 s |
| visual change | median 0.6-2.0 s | reframe every 2 beats (~1.2 s), scene every 4-9 beats |
| longest held composition | up to 6-20 s with inner motion | 9 beats |
| hook text | visible on frame 0 | frame 0 = painted hook |
| tempo | 97-99 BPM | beat grid of the chosen track |
| loudness | -4 to -8 LUFS, peaks above 0 dBTP (clipping) | **-14 LUFS, <= -1.5 dBTP** |

Why the loudness deviates: the references clip, and YouTube turns loud uploads down to about -14 LUFS anyway (long-standing observed behaviour, not an official published rule).

## Safe zones (our choice, not measurable from the files)
Text inside x 60-960, y 220-1500; captions (narrated mode) at y 1340; watermark y 1540.
