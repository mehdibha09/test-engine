# Audio & Music Library Analysis (Stage A)

## 1. Google Drive Music Library — Direct Measurement (`ffprobe` + `librosa`, 2026-12-29)
All 6 tracks from the provided Google Drive folder were downloaded and inspected directly:

| Track Filename | Duration | Bitrate | Measured BPM (`librosa`) | RMS Level | Embedded License/Artist Tags | Monetized YouTube Status |
|---|---|---|---|---|---|---|
| `ELECTROSOULS_Best_Part_Slowed.mp3` | 101.54 s | 293 kbps | 107.7 BPM | -4.3 dBFS | `{'encoder': 'Lavf62.3.100'}` (None) | **UNVERIFIED — DO NOT PUBLISH** |
| `FUNK UNIVERSO (Instrumental - Super Slowed).mp3` | 126.88 s | 192 kbps | 123.0 BPM | -7.5 dBFS | `{'encoder': 'Lavf58.29.100'}` (None) | **UNVERIFIED — DO NOT PUBLISH** |
| `MONTAGEM_GLORIA_Slowed.mp3` | 336.53 s | 264 kbps | 99.4 BPM | -8.6 dBFS | `{'encoder': 'Lavf62.3.100'}` (None) | **UNVERIFIED — DO NOT PUBLISH** |
| `MONTAGEM_ROYAL_SLOWED.mp3` | 165.86 s | 296 kbps | 117.5 BPM | -6.0 dBFS | `{'encoder': 'Lavf62.3.100'}` (None) | **UNVERIFIED — DO NOT PUBLISH** |
| `Undress_Rehearsal_Hardtekk.mp3` | 94.46 s | 253 kbps | 107.7 BPM | -7.3 dBFS | `{'encoder': 'Lavf62.3.100'}` (None) | **UNVERIFIED — DO NOT PUBLISH** |
| `X-COOL_Instrumental_-_Ultra_Slowed.mp3` | 159.07 s | 274 kbps | 83.4 BPM | -6.9 dBFS | `{'encoder': 'Lavf62.3.100'}` (None) | **UNVERIFIED — DO NOT PUBLISH** |

**Critical Licensing Finding:** None of the 6 Drive files contains license, artist, or Creative Commons tags. Their titles correspond to commercial/streaming Brazilian phonk, funk, and hardtekk tracks (`FUNK UNIVERSO`, `MONTAGEM GLORIA`, etc.). **Never assume Drive files are royalty-free.** Stage B will index them as `unverified_restricted` for internal pacing prototypes only, and default production to **YouTube Audio Library**, **CC-BY 4.0** (e.g., Kevin MacLeod / Incompetech), or **CC0** tracks with full provenance in `LICENSES.md`.

## 2. Voiceover & Loudness Findings
- **Loudness Target:** Keep `-14.0 LUFS` integrated and `<= -1.5 dBTP` true peak (references clip at `+0.8` to `+3.2 dBTP`, which YouTube normalizes down anyway).
- **Voice Engines:** **Kokoro-82M** (`Apache-2.0`, free commercial use) is recommended over **Piper `ryan`** (`CC BY-NC-SA 4.0` non-commercial!). **ElevenLabs** remains optional/paid requiring explicit user approval.
