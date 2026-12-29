# Baseline Verification Report (Stage A)

**Baseline Commit Audited:** `db1f942` (preserved on `main` at merge `e533501` after merging and deleting legacy `relentless-ink`).
**Verification Date:** 2026-12-29 (sandbox environment: Ubuntu/Debian Linux, Python 3.11.2, FFmpeg 5.1.9).

## 1. Environment & Dependency Setup
- Installed system packages: `ffmpeg`, `libegl1`, `libgl1`, `libfontconfig1`, `python3-venv`, `python3-pip`.
- Created `.venv` and installed core Python runtime packages (`skia-python`, `numpy`, `scipy`, `opencv-python-headless`, `pillow`, `librosa`, `soundfile`, `pyloudnorm`, `jsonschema`, `requests`, `pytest`, `gdown`).
- **Test suite (`pytest -q tests`):** **11 passed in 3.09s**.

## 2. Existing Sample Renders Verified (`ffprobe`)
| Project | Duration | Resolution / FPS | Video / Audio | File Size | Mode |
|---|---|---|---|---|---|
| `projects/akhwari-last-place/video.mp4` | 54.50 s | 1080x1920 @ 60 fps | H.264 + AAC 48 kHz stereo | 39.26 MB | music |
| `projects/rudolph-leg-brace/video.mp4` | 32.07 s | 1080x1920 @ 60 fps | H.264 + AAC 48 kHz stereo | 24.72 MB | narrated + captions |
| `projects/tabei-buried-everest/video.mp4` | 43.14 s | 1080x1920 @ 60 fps | H.264 + AAC 48 kHz stereo | 37.07 MB | music |
| `output/derek-redmond/derek-redmond.mp4` | 38.90 s | 1080x1920 @ 30 fps | H.264 + AAC 48 kHz stereo | 25.93 MB | legacy narrated |

## 3. Baseline Zero-Input Run (`python -m engine short --topic "Kerri Strug" --fps 30`)
- `[research]` 0.5 s — fetched Wikipedia summary extract.
- `[script]` 0.0 s — extractive sentence slicing into 8 fixed beat kinds.
- `[storyboard]` 0.0 s — mapped each beat via `default_scene()` to hardcoded templates.
- `[voice]` 0.0 s — skipped (default `music` mode).
- `[mix]` 0.7 s — synthesized fallback beat & SFX, mastered to `-14.0 LUFS`, `-2.0 dBTP`.
- `[render]` 54.9 s — rendered 720 frames (24.0 s @ 30 fps) across 8 scenes (exact mean 3.0 s per scene).
- `[qc]` 4.7 s — **`passed: true` (`failed: []`)**.
- `[publish]` 0.0 s — generated draft metadata.

## 4. Critical Baseline Observations & Limitations
1. **False-positive QC pass:** `qc.py` passed `kerri-strug` (`passed: true`) even though visual inspection of extracted contact sheets shows crude geometric code-drawn figures (`engine/figure.py`), flat dark road/snow shapes, generic text (`"WHERE IT STARTED"`, `"THEN IT GOT HARD"`, `"THE LOW POINT"`), and uniform 3.0 s scene pacing.
2. **Rigid cutout slide show in curated samples:** Visual inspection of `akhwari-last-place` and `rudolph-leg-brace` frames confirms that while the generated hero illustrations (`akhwari_0..3.png`, `rudolph_0..3.png`) have good comic linework, **each shot repeats the exact same flat background JPEG and static character pose PNG** with only whole-sprite scale/skew/bounce and 2-beat white-flash zoom jumps.
3. **Channel identity violation in baseline:** `engine/config.py:26` defaults `WATERMARK` to `@NotDoneYetStories`, `channel.json` has typo `@TheyGotBackUp` (missing `s`), and `docs/CHANNEL_STRATEGY.md` proposes abandoning `@TheyGotBackUps`.
4. **Unverified music tracks:** All 6 Drive MP3s lack artist/license ID3 tags (only `Lavf` encoder headers) and were embedded into the 3 sample MP4s without copyright clearance.
