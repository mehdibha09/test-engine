# Sample review against the references

Method: contact sheets of frames pulled from the finished MP4s, plus `qc.json` measurements. **I could not listen to audio**, so the sound score covers only what can be measured (loudness, peak, effects on cues, cuts on beat). Scores are my own judgement.

| | hook | pacing | graphics | motion | captions | sound (measured only) |
|---|---|---|---|---|---|---|
| Akhwari | 7 | 6 | 8 | 5 | n/a | 6 |
| Rudolph | 6 | 7 | 8 | 5 | 7 | 6 |
| Tabei | 7 | 7 | 7 | 5 | n/a | 6 |

## Fixed between render rounds
- Painted hook text and close-up titles outside the safe area (found by QC).
- Cuts drifting off the music on two tracks (44-45% on beat) -> snapped to detected beats (100%).
- Heroes covering sky titles -> characters now sized under the title, including camera zoom.
- Weak motion -> beat reframes with flashes, moving hook, lean and skew on bodies.
- Impact frame used a standing silhouette for a fall; low-contrast titles on light impact frames.
- One intermittent encoder crash -> worker cap by RAM and one retry.

## Still weak
1. **Motion is the biggest gap.** References redraw limbs and move through whole environments; these are rigid cut-outs that slide, lean and reframe. Next step: a jointed or mesh-warp rig, or more poses per action.
2. Only four poses per character, so compositions repeat.
3. No illustrated secondary characters (crowd, rival, helper) and few object inserts.
4. Some scenes hold one composition for 4-5 s.
5. Scores below 7 are not resolved in this pass.
6. Sound mix and narration pronunciation need a human listen.
7. Music licence unverified.

## Zero-input run
`make short TOPIC="Kerri Strug"` finished in 95 s and passed QC. Quality is draft only (about 4/10): simple code-drawn figure, generic headings, extractive narration text. It needs the script and art steps in `skills/`.
