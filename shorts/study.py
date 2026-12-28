"""Reference analyser: measure cuts, motion, tempo and drop of any Short.

YouTube may block downloads from servers ("Sign in to confirm you're not a bot").
Run this on your own computer, or pass --cookies-from-browser. When the video is
blocked, the public title and cover frames are still collected.
"""
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

import cv2
import numpy as np

from .config import ffmpeg


def _video_id(url):
    m = re.search(r"(?:shorts/|v=|youtu\.be/)([\w-]{11})", url)
    return m.group(1) if m else None


def _get(url):
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return r.read()
    except Exception:
        return None


def _download(url, folder, cookies):
    cmd = [sys.executable, "-m", "yt_dlp", "--write-info-json", "--write-thumbnail", "--write-auto-subs", "--sub-langs", "en",
           "--ffmpeg-location", ffmpeg(), "-f", "bv*[height<=1280]+ba/b", "--merge-output-format", "mp4",
           "-o", str(folder / "video.%(ext)s"), url]
    if cookies:
        cmd[3:3] = ["--cookies-from-browser", cookies]
    subprocess.run(cmd, capture_output=True, text=True)
    return next((p for p in folder.glob("video.mp4")), None)


def _public_only(url, folder):
    vid = _video_id(url)
    out = {"download": "blocked", "url": url}
    meta = _get(f"https://www.youtube.com/oembed?format=json&url={url}")
    if meta:
        m = json.loads(meta)
        out.update(title=m.get("title"), channel=m.get("author_name"))
    for name in ("oar2", "oar1", "oar3"):
        data = vid and _get(f"https://i.ytimg.com/vi/{vid}/{name}.jpg")
        if data:
            (folder / f"{name}.jpg").write_bytes(data)
    return out


def _analyse(video, folder):
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    prev, diffs, frames = None, [], []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        small = cv2.cvtColor(cv2.resize(frame, (90, 160)), cv2.COLOR_BGR2GRAY).astype(np.float32)
        diffs.append(0 if prev is None else float(np.abs(small - prev).mean()))
        prev = small
        if len(diffs) % max(1, int(fps)) == 1:
            frames.append(cv2.resize(frame, (216, 384)))
    d = np.array(diffs)
    cuts, last = [], -99
    for i, v in enumerate(d):
        local = np.median(d[max(0, i - 15):i + 15])
        if v > 22 and v > local * 3 and i - last > fps * 0.4:
            cuts.append(round(i / fps, 2))
            last = i
    duration = len(d) / fps
    shots = np.diff([0, *cuts, duration])
    info = {"duration": round(duration, 2), "fps": round(fps, 2), "cuts": cuts, "shots": len(shots),
            "avg_shot_seconds": round(float(shots.mean()), 2), "first_cut_at": cuts[0] if cuts else None,
            "motion_score": round(float(np.median(d)), 2)}
    wav = folder / "audio.wav"
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(video), "-ac", "1", "-ar", "22050", str(wav)])
    if wav.exists():
        import librosa

        from .audio import beats, find_drop

        y, sr = librosa.load(str(wav), sr=22050)
        tempo, grid = beats(y, sr)
        info["tempo_bpm"] = round(tempo, 1)
        if duration > 12:
            info["loudness_jump_at"] = find_drop(y, sr, min_t=3.5, max_t=duration - 2.5)
        if len(grid) and cuts:
            info["cuts_on_beat_pct"] = round(100 * np.mean([np.min(np.abs(grid - c)) < 0.12 for c in cuts]))
        wav.unlink()
    frames += [np.zeros((384, 216, 3), np.uint8)] * (-len(frames) % 8)
    if frames:
        cv2.imwrite(str(folder / "contact_sheet.jpg"), np.vstack([np.hstack(frames[i:i + 8]) for i in range(0, len(frames), 8)]))
    meta_file = folder / "video.info.json"
    if meta_file.exists():
        m = json.loads(meta_file.read_text(encoding="utf-8"))
        info.update({k: m.get(k) for k in ("title", "channel", "description", "tags", "view_count", "like_count")})
    return info


def study(sources, out, cookies=None):
    out = Path(out)
    report = ["# Reference study", ""]
    for n, src in enumerate(sources):
        folder = out / (_video_id(src) or f"file{n}")
        folder.mkdir(parents=True, exist_ok=True)
        video = Path(src) if Path(src).exists() else _download(src, folder, cookies)
        info = _analyse(video, folder) if video else _public_only(src, folder)
        (folder / "analysis.json").write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8")
        report += [f"## {info.get('title') or src}", ""] + [f"- **{k}**: {v}" for k, v in info.items() if k != "title"] + [""]
        print(f"{'✔' if video else '!'} {src} -> {folder}")
    (out / "REPORT.md").write_text("\n".join(report), encoding="utf-8")
    print(f"Report: {out / 'REPORT.md'}")
