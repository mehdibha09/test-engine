# Proposed AI-Directed Production Studio Architecture (Stage A Proposal)

## Core Principle
**The AI model is the Creative Brain & Director. The Engine is the Production Studio & Toolset.**
Zero creative choices (story structure, scene count, shot duration, animation method, camera move, transition type, music selection) are hard-coded. Every decision lives in an editable, schema-validated **`short.json` (v2 Scene-Graph Spec)** authored and iteratively refined by the connected AI model.

## 1. Model-Independent Agent Interaction Layer (`engine/tools/` + `mcp_server.py`)
Exposed identically via **MCP (Model Context Protocol)**, **CLI (`python -m engine tool <name>`)**, and **Python/TypeScript typed bindings**, with strict JSON Schema validation and structured outputs:

| Category | Tool Name | Purpose |
|---|---|---|
| **Research & Ref** | `analyze_reference_video`, `extract_video_frames`, `inspect_motion_sequence`, `analyze_audio` | Analyze local/accessible videos, extract dense frame strips & optical-flow motion metrics, inspect audio beats/LUFS |
| **Project & Plan** | `init_project`, `save_script`, `save_storyboard`, `validate_spec` | Manage `projects/<slug>/` state (`research.json`, `script.json`, `short.json` v2) without clobbering manual edits |
| **Visual Assets** | `generate_visual_asset`, `import_visual_asset`, `register_subject_ref`, `separate_visual_layers` | Pluggable image-gen adapter (free/local Flux/SDXL or approved API), character consistency anchors, foreground/midground/limb alpha separation |
| **Animation & Rig** | `create_scene`, `add_layer`, `rig_character`, `animate_object`, `animate_camera` | Multi-plane 2.5D layers, keyframe tracks (Bezier/spring easing), piecewise mesh/bone limb warping, motion paths, particles & volumetric lighting |
| **Montage & Audio** | `create_transition`, `build_timeline`, `generate_voiceover`, `synchronize_captions`, `select_music`, `mix_audio` | Free-time + optional beat-grid timeline, J/L audio cuts, custom graphic wipes, Kokoro/Piper TTS + faster-whisper word alignment, loudness/ducking mix |
| **Render & Inspect** | `render_preview`, `render_video`, `extract_render_frames`, `inspect_render` | Fast draft/dense-motion preview, final 1080x1920 H.264/AAC -14 LUFS render, frame extraction & visual QC inspection loop |

## 2. Animation & Compositing Stack Selection (Free & Open-Source)
Evaluated options against the reference style (2D cel-shaded graphic novel + layered depth + dynamic montage):
- **Selected Primary Compositor: Python + Skia (`skia-python`) + OpenCV (`cv2.remap` / Moving-Least-Squares mesh skinning) + FFmpeg**
  - *Why:* Already proven in baseline (`11/11` tests, 60fps RGBA piping), Apache/BSD/MIT-compatible, zero browser/Node GPU memory spikes, pixel-accurate shader/blend modes, plus adding **true multi-layer parallax (`z` planes)**, **keyframed property curves**, **segmented bone/mesh limb deformation**, and **custom matte/wipe transitions** directly solves the baseline's rigid-cutout problem without throwing away working audio/QC infrastructure.
- **Optional Motion Graphics Companion: TypeScript / Remotion or Motion Canvas** — evaluated in `TOOLS.md` / `FEATURES.md`; not required as primary renderer because Skia+OpenCV already runs headless at 60fps in pure Python and supports real-time mesh warping, whereas Remotion adds Chromium overhead and lacks native OpenCV optical-flow/mesh-warp primitives. (We will provide a clean TypeScript SDK wrapper for agent/studio integration!)

## 3. Recommended Free / Open-Source Software & Costs per Short
| Component | Recommended Tool | License | Cost |
|---|---|---|---|
| Compositor & Mesh Rigging | `skia-python`, `opencv-python-headless`, `numpy` | BSD / MIT / Apache-2.0 | **$0** |
| Layer Separation / Cutout | `rembg` (U2Net/ISNet) + alpha feathering | MIT | **$0** |
| Video / Audio Mastering | `ffmpeg`, `librosa`, `pyloudnorm` | LGPL/GPL / ISC / MIT | **$0** |
| Voiceover (optional narrated mode) | **Kokoro-82M** (`kokoro-onnx`) | Apache-2.0 | **$0** (Note: Piper `ryan` is CC BY-NC-SA non-commercial — avoid for monetized Shorts!) |
| Word Timestamps | `faster-whisper` | MIT | **$0** |
| Image Generation | Pluggable `VisualAssetProvider`: local **Flux.1-schnell / SDXL** or free-tier/user-approved API (e.g., Gemini Imagen / OpenAI / Replicate) | Apache-2.0 / Provider TOS | **$0 local** (or ~$0.05–$0.30/Short if user approves paid image API) |
| Music | **YouTube Audio Library** / verified **CC-BY 4.0** (e.g., Incompetech) / user-licensed tracks | Verified commercial | **$0** |

**Total Estimated Cost per Short:** **$0.00** using local open-source stack + YouTube Audio Library (or **$0.10–$0.40** only if user explicitly approves a paid image/voice API).

## 4. Known Blockers & Uncertainties (Honest Stage A Disclosure)
1. **YouTube Datacenter Bot-Gate:** Direct `yt-dlp` / `/watch` downloads from this cloud sandbox IP return `HTTP 429` / `LOGIN_REQUIRED: Sign in to confirm you're not a bot`. All 5 reference titles, channel `@VictoryPeakAnimate`, and `maxresdefault`/`hq1..3` frames were directly verified here, while full-duration MP4 metrics in `study/references/*.meta.json` & `study/references/*.md` (originally `study/*`) come from the prior repository commit (`b59eade`).
2. **Sandbox `generate_image` Tool Unavailable:** In this sandbox session, the platform `generate_image` endpoint returned `Image generation failed. Try again.`, so our 3 Stage A POC frames (`docs/samples/poc-1..3.png`) were rendered locally with our Skia + OpenCV mesh-warp compositor using existing illustrated assets. For Stage B image generation, we need either user-configured image API credentials in `.env` (with explicit approval if paid) or a local SDXL/Flux model / imported art assets.
3. **Google Drive Music Licensing:** All 6 Drive MP3s lack artist/license metadata and appear to be commercial phonk/funk/hardtekk tracks (`FUNK UNIVERSO`, `MONTAGEM GLORIA`, etc.). Monetized YouTube use requires either proof of license from the owner or switching to verified royalty-free tracks (YouTube Audio Library).
