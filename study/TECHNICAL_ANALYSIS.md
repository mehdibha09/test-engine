# Technical Analysis of the Five Reference Shorts

**Verification Transparency Note (2026-12-29):**
- **Directly Verified in This Sandbox:** All 5 URLs via YouTube `oEmbed` (`title`, `author_name: VictoryPeak`, `author_url: @VictoryPeakAnimate`, 9:16 portrait embed geometry) and all 6 thumbnail tiers (`maxresdefault.jpg`, `sddefault.jpg`, `hqdefault.jpg`, `hq1.jpg`, `hq2.jpg`, `hq3.jpg`) via `i.ytimg.com` HTTP 200 downloads + visual inspection.
- **Blocked in Cloud Sandbox:** Direct `yt-dlp` / `/watch` stream download returned `LOGIN_REQUIRED: Sign in to confirm you're not a bot` / `HTTP 429` from this datacenter IP without cookies.
- **Inherited Repo Measurements (`study/references/*.meta.json`, `study/references/*.md`, originally `study/*` @ `b59eade`):** Technical stream, PySceneDetect, librosa BPM, and loudness measurements recorded in the prior baseline study when MP4s were downloaded locally. Marked `[repo-measured]` below.

| Video ID | Title (Directly Verified) | Author (Directly Verified) | Duration [repo-measured] | Res / FPS [repo-measured] | Detected Changes [repo-measured] | Median Seg [repo-measured] | LUFS / dBTP [repo-measured] | BPM [repo-measured] |
|---|---|---|---|---|---|---|---|---|
| `Sktw77x2T0s` | There Was No Way Out | VictoryPeak (`@VictoryPeakAnimate`) | 59.87 s | 1080x1920 @ 60 fps (H.264/AAC) | 49 | 0.62 s | -8.2 / +0.8 | 97.5 |
| `XMWLmYrZRSA` | One Miss Changes Nothing | VictoryPeak (`@VictoryPeakAnimate`) | 38.45 s | 1080x1920 @ 60 fps (H.264/AAC) | 22 | 0.77 s | -6.0 / +1.5 | 99.4 |
| `dElqN1jWfQ4` | One Ring and the Pain Stops | VictoryPeak (`@VictoryPeakAnimate`) | 59.90 s | 1080x1920 @ 60 fps (H.264/AAC) | 22 | 1.22 s | -7.3 / -0.3 | 99.4 |
| `2tyr42rfzG0` | One Round Left | VictoryPeak (`@VictoryPeakAnimate`) | 54.87 s | 1080x1920 @ 60 fps (H.264/AAC) | 14 | 1.98 s | -4.3 / +3.2 | 97.5 |
| `baMwZD7Tink` | Never Give Up | VictoryPeak (`@VictoryPeakAnimate`) | 54.90 s | 1080x1920 @ 60 fps (H.264/AAC) | 24 | 0.62 s | -4.3 / +2.8 | 99.4 |
