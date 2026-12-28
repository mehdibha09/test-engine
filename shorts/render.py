"""Frame compositor + encoder. Frames are independent, so they render in parallel."""
import json
import multiprocessing as mp
import subprocess
import time

import cv2
import numpy as np

from . import audio, fx, text
from .assets import Art
from .config import FPS, H, OUTPUT, STORIES, W, channel, ffmpeg
from .scenes import TEMPLATES

_CTX = {}


def load_story(slug):
    folder = STORIES / slug
    story = json.loads((folder / "story.json").read_text(encoding="utf-8"))
    for i, sc in enumerate(story["scenes"]):
        if sc.get("template") not in TEMPLATES:
            raise ValueError(f"scene {i}: unknown template '{sc.get('template')}'. Options: {sorted(TEMPLATES)}")
        if sc.get("seconds", 0) <= 0:
            raise ValueError(f"scene {i}: 'seconds' must be positive")
    return story, folder


def frame_at(index):
    timeline, art, handle = _CTX["timeline"], _CTX["art"], _CTX["handle"]
    now = index / FPS
    scenes = timeline["scenes"]
    i = max(k for k, s in enumerate(scenes) if s["start"] <= now + 1e-6)
    sc = scenes[i]
    t, d = now - sc["start"], sc["seconds"]
    canvas, mood = TEMPLATES[sc["template"]](art, t, d, sc)

    cut = sc.get("transition", "punch")
    if i > 0 and t < 0.2:
        u = t / 0.2
        if cut == "punch":
            canvas = fx.camera(canvas, zoom=1 + 0.16 * (1 - fx.ease_out(u)))
        elif cut == "flash":
            canvas += 230 * (1 - u)
        elif cut == "whip":
            k = int(160 * (1 - u)) | 1
            canvas = cv2.blur(fx.camera(canvas, dx=420 * (1 - fx.ease_out(u))), (k, 1))
        elif cut == "dip":
            canvas *= u

    out = fx.grade(canvas, index, mood).astype(np.float32)
    if sc.get("caption"):
        text.caption(out, sc["caption"], t - sc.get("caption_at", 0.08), y=sc.get("caption_y", 330), size=sc.get("caption_size", 122))
    text.watermark(out, handle)
    # thin progress bar: a proven retention nudge
    out[H - 9:H, : int(W * (index + 1) / _CTX["frames"])] = (255, 190, 60)
    return np.clip(out, 0, 255).astype(np.uint8)


def setup(slug):
    story, folder = load_story(slug)
    timeline = audio.plan_timeline(story)
    _CTX.update(timeline=timeline, art=Art(folder / "art"), handle=channel()["handle"],
                frames=int(round(timeline["duration"] * FPS)), story=story)
    return story, timeline


def _init():
    cv2.setNumThreads(1)


def render(slug, workers=None, preview=False):
    started = time.time()
    story, timeline = setup(slug)
    out_dir = OUTPUT / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    wav = out_dir / "audio.wav"
    audio.mix(timeline, story, wav)
    frames = _CTX["frames"]
    target = out_dir / f"{slug}.mp4"
    scale = ["-vf", "scale=540:960"] if preview else []
    cmd = [ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", str(wav), *scale, "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-threads", "2", "-maxrate", "6M",
           "-bufsize", "12M", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", "48000",
           "-c:a", "aac", "-b:a", "192k", "-t", f"{frames / FPS:.3f}", "-movflags", "+faststart", str(target)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    workers = workers or max(1, min(mp.cpu_count(), 4))
    ctx = mp.get_context("fork")
    with ctx.Pool(workers, initializer=_init) as pool:
        # small batches: an unbounded imap queues raw frames and runs out of memory on small machines
        batch = workers * 4
        for first in range(0, frames, batch):
            for n, frame in enumerate(pool.map(frame_at, range(first, min(first + batch, frames))), first):
                proc.stdin.write(frame.tobytes())
                if n % 150 == 0:
                    print(f"  frame {n}/{frames}", flush=True)
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError("ffmpeg failed")
    wav.unlink()
    info = {k: v for k, v in timeline.items() if k != "music"}
    (out_dir / "timeline.json").write_text(json.dumps(info, indent=2))
    print(f"✔ {target}  ({timeline['duration']:.1f}s, {time.time() - started:.0f}s to render, music: {timeline['track']})")
    return target


def stills(slug, times, out):
    """Quick contact sheet for reviewing scenes without encoding a video."""
    setup(slug)
    times = times or [s["start"] + s["seconds"] * 0.62 for s in _CTX["timeline"]["scenes"]]
    cells = [cv2.resize(frame_at(min(int(t * FPS), _CTX["frames"] - 1)), (360, 640), interpolation=cv2.INTER_AREA) for t in times]
    cols = 5
    cells += [np.zeros_like(cells[0])] * (-len(cells) % cols)
    sheet = np.vstack([np.hstack(cells[i:i + cols]) for i in range(0, len(cells), cols)])
    cv2.imwrite(str(out), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
    print(out)
