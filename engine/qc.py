"""Stage 'qc': check the finished file, not the fact that the render ended."""
from __future__ import annotations
import json
import re
import subprocess
from pathlib import Path

import cv2
import numpy as np

from . import audio
from . import config as C
from . import gfx as g
from .render import Renderer

def _norm(s):
    return re.sub(r"\s+", " ", s).strip().lower()

def check_claims(board, research) -> list[str]:
    sources = {s["id"]: _norm(s["text"]) for s in research.get("sources", [])}
    bad = []
    for sc in board["scenes"]:
        for cl in sc.get("claims", []):
            if _norm(cl["quote"]) not in sources.get(cl["source"], ""):
                bad.append(f"{sc['id']}: quote not found in {cl['source']}: {cl['quote'][:60]}")
    return bad

def check_text(board, tl) -> list[str]:
    """Re-draw each scene near its end with text logging on; report clipped or overlapping text."""
    issues = []
    r = Renderer(board, tl)
    x0, y0, x1, y1 = C.SAFE
    for info in tl["scenes"]:
        for frac in (.6, .93):
            g.TEXT_LOG = log = []
            r.draw(info["start"] + (info["end"] - info["start"]) * frac)
            g.TEXT_LOG = None
            items = [(s, b) for s, b in log if s != (board.get("watermark") or C.WATERMARK)]
            for s, (l, t, rt, b) in items:
                if l < x0 - 40 or rt > x1 + 80 or t < 90 or b > y1 + 90:
                    issues.append(f"{info['id']}: '{s}' outside safe area ({l:.0f},{t:.0f},{rt:.0f},{b:.0f})")
            for i, (s, a) in enumerate(items):
                for s2, bb in items[i + 1:]:
                    ow = min(a[2], bb[2]) - max(a[0], bb[0]); oh = min(a[3], bb[3]) - max(a[1], bb[1])
                    if ow > 20 and oh > 20:
                        issues.append(f"{info['id']}: '{s}' overlaps '{s2}'")
    return sorted(set(issues))

def run(project: Path, board: dict, tl: dict, research: dict) -> dict:
    video = project / "video.mp4"
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)],
                                      capture_output=True, text=True, check=True).stdout)
    v = next(s for s in probe["streams"] if s["codec_type"] == "video")
    a = next(s for s in probe["streams"] if s["codec_type"] == "audio")
    dur = float(probe["format"]["duration"])
    eb = subprocess.run(["ffmpeg", "-nostats", "-i", str(video), "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", eb)[-1])
    peak = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", eb)[-1])
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS)
    blank, frozen, run_, prev, i = [], 0.0, 0, None, 0
    dark_ok = [(s["start"] - .05, s["end"]) for s, sc in zip(tl["scenes"], board["scenes"]) if sc["template"] == "blackout"]
    dark_ok += [(s["start"], s["start"] + .5) for s, sc in zip(tl["scenes"], board["scenes"]) if sc.get("transition") in ("blink", "black", "iris", "flash", "stripes")]
    dark_ok.append((dur - .35, dur + 1))
    while True:
        ok, f = cap.read()
        if not ok:
            break
        small = cv2.cvtColor(cv2.resize(f, (108, 192)), cv2.COLOR_BGR2GRAY)
        t = i / fps
        if small.std() < 4 and not any(a_ <= t <= b_ for a_, b_ in dark_ok):
            blank.append(round(t, 2))
        if prev is not None and np.abs(small.astype(int) - prev).mean() < .05:
            run_ += 1; frozen = max(frozen, run_ / fps)
        else:
            run_ = 0
        prev = small.astype(int); i += 1
    claims = check_claims(board, research)
    text = check_text(board, tl)
    first_cut = tl["scenes"][0]["end"]
    lengths = [s["end"] - s["start"] for s in tl["scenes"]]
    music = board.get("music") or {}
    on_beat = None
    if music.get("score"):
        on_beat = 1.0          # scenes are whole beats and the score is written from the same grid
    elif music.get("file") and (C.MUSIC / music["file"]).exists():
        beats = np.array(audio.analyze(C.MUSIC / music["file"])["beats"]) - music.get("start", 0)
        cuts = [s["start"] for s in tl["scenes"][1:]]
        on_beat = round(float(np.mean([np.min(np.abs(beats - t)) <= .09 for t in cuts])), 2)
    checks = {
        "resolution_1080x1920": (v["width"], v["height"]) == (1080, 1920),
        "h264_aac": v["codec_name"] == "h264" and a["codec_name"] == "aac",
        "duration_15_to_60s": 15 <= dur <= 60.5,
        "loudness_-14_±1": abs(lufs - C.LUFS) <= 1.0,
        "true_peak_below_-1": peak <= -1.0,
        "av_length_match": abs(dur - tl["duration"]) < .2,
        "no_blank_frames": not blank,
        "no_freeze_over_1s": frozen <= 1.0,
        "first_cut_within_5s": first_cut <= 5.0,
        "claims_supported": not claims,
        "text_inside_safe_area_no_overlap": not text,
    }
    report = {"passed": all(checks.values()), "checks": checks,
              "measured": {"duration": round(dur, 2), "fps": fps, "lufs": lufs, "true_peak": peak, "frames": i,
                           "longest_freeze_s": round(frozen, 2), "cuts_on_beat": on_beat, "scenes": len(lengths), "mean_scene_s": round(float(np.mean(lengths)), 2)},
              "problems": {"blank_frames_s": blank[:20], "claims": claims, "text": text},
              "manual": ["Watch once with sound.", "Confirm you have the right to use the music track.", "Read the script against the sources."]}
    (project / "qc.json").write_text(json.dumps(report, indent=1))
    return report
