# Stage A Consolidated Research Findings

| ID | Finding | Supporting Sources | Confidence / Type |
|---|---|---|---|
| F1 | **Visual style is 2D cel-shaded graphic-novel illustration with dramatic rim lighting and deep multi-plane perspective** | All 5 VictoryPeak thumbnails (`maxresdefault`, `hq1..3`) + `@TheyGotBackUps` Shorts | **Observed (High)** |
| F2 | **Baseline animation weakness is caused by whole-sprite affine skew/scale over single cutouts & flat background JPEGs** | Code inspection (`engine/templates.py:88-137`, `gfx.py:108-112`) + `akhwari`/`rudolph`/`kerri-strug` frames | **Measured & Observed (High)** |
| F3 | **Baseline montage weakness is caused by rigid integer-beat scene locking & repetitive 2-beat zoom flashes** | Code inspection (`engine/render.py:29-48`, `templates.py:181`) + `kerri-strug` (exact 3.0s mean) | **Measured (High)** |
| F4 | **Channel identity was corrupted in baseline (`@NotDoneYetStories`, `@TheyGotBackUp` typo, `brand/new-channel`)** | Direct inspection of `youtube.com/@TheyGotBackUps` vs `engine/config.py:26` & `docs/CHANNEL_STRATEGY.md` | **Measured (High)** |
| F5 | **All 6 Drive music files lack license tags and pose Content ID / demonetization risk if published** | Direct `ffprobe` & `librosa` inspection of all 6 downloaded MP3s | **Measured (High)** |
| F6 | **YouTube's July 15, 2025 Inauthentic Content policy penalizes templated slideshows, directly motivating AI-directed bespoke scene graphs** | Official YouTube Help `answer/1311392` (verified 2026-12-29) | **Verified Official Policy (High)** |
