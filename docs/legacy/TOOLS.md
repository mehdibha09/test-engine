> **Historical (previous engine).** Kept for reference; see `../../README.md` and `../PRODUCTION_GUIDE.md` for the current process.

# Tools needed and tools used

## Used to make the sample Short

| Job | Tool |
|---|---|
| Illustrations (3 backgrounds, 6 character sheets) | AI image generation (the coding platform's built-in image tool) |
| Animation and compositing | Custom Python engine: **OpenCV**, **NumPy** (puppet warp, cut-outs, particles, camera) |
| Lettering | **Pillow** with **Anton** and **Montserrat** (SIL Open Font License) |
| Beat and drop detection | **librosa** |
| Sound effects | Synthesized in code with NumPy + **SciPy** (no samples) |
| Encoding, loudness | **FFmpeg** (via `imageio-ffmpeg`) |
| Music | `FUNK UNIVERSO (Instrumental - Super Slowed)` from your Google Drive |
| Drive download | **gdown** |
| Reference study | **yt-dlp** (video was blocked by YouTube; public covers and frames were used) |
| Fact check | Web search: Wikipedia, Olympics.com, The Guardian |

No voice-over, no video-generation model, no paid stock footage.
Shoe logos that appeared in the generated art were painted out with OpenCV inpainting.

## To install

- Python 3.10 or newer
- `pip install -r requirements.txt`
- FFmpeg is optional (a bundled binary is used if it is not installed)
- Node.js or Deno is recommended for yt-dlp's `study` command
- Any AI image generator for new stories (needs to follow "flat green background" instructions)
- About 4 GB RAM. The 39 s sample renders in roughly 2 minutes on 4 CPU cores
