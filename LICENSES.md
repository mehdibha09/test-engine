# Asset sources and licences

| asset | source | licence / status |
|---|---|---|
| `assets/fonts/Anton-Regular.ttf` | Anton Project Authors (Google Fonts) | SIL OFL 1.1 (`assets/fonts/OFL.txt`) |
| `assets/fonts/Montserrat.ttf` | Montserrat Project Authors (Google Fonts) | SIL OFL 1.1 |
| `assets/art/akhwari_*`, `rudolph_*`, `tabei_*` | AI-generated for this project from original text prompts by the build platform's image model; cut out by `assets/art/cutout.py` | No third-party source. The model's output terms were **not available to verify**; AI output may not be copyrightable. Stylised depictions of real athletes: likeness/publicity rights not cleared. Rudolph's shoes show stripe details resembling a sportswear brand: repaint before commercial use. |
| `assets/art/bg_*.jpg` | same | same. Olympic rings in `bg_stadium_road.jpg` are painted out at render time (the raw file still contains them; do not use it elsewhere) |
| `brand/new-channel/*` | drawn by `brand/make_brand.py` from the art above | same as above |
| sound effects | synthesized at render time by `engine/audio.py` | project's own |
| fallback beat | synthesized by `engine/audio.py` | project's own |
| `samples/voices/kokoro_*` | Kokoro-82M | Apache-2.0 |
| `samples/voices/piper_ryan_high.mp3` | Piper voice trained on RyanSpeech | CC BY-NC-SA 4.0: **non-commercial** |
| research text in `projects/*/research.json` | Wikipedia (URLs inside) | CC BY-SA 4.0 |
| music in `projects/akhwari-last-place/video.mp4` | `MONTAGEM_GLORIA_Slowed.mp3` from the owner's Drive folder | **Unverified. No licence, artist or tags in the file. Assume copyrighted.** |
| music in `projects/rudolph-leg-brace/video.mp4` | `FUNK UNIVERSO (Instrumental - Super Slowed).mp3`, same folder | **Unverified** |
| music in `projects/tabei-buried-everest/video.mp4` | `X-COOL_Instrumental_-_Ultra_Slowed.mp3`, same folder | **Unverified** |
| other Drive tracks (ELECTROSOULS, MONTAGEM ROYAL, Undress Rehearsal) | same folder | unverified, not used in samples |
| reference videos | VictoryPeak (@VictoryPeakAnimate) | studied only; not stored or reused. `study/references/*.md` quotes their titles and descriptions |
| legacy assets (`stories/`, `output/`, `assets/brand/`) | earlier commits of this repository | as documented in `docs/` |

To make a sample free of third-party music: empty `music/`, delete the `music` block's `file` in `short.json`, then `python -m engine short --project <slug> --from mix`.
