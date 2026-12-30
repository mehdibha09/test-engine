"""Timeline (beat-aligned), frame rendering and encoding."""
from __future__ import annotations
import json
import math
import multiprocessing as mp
import os
import subprocess
from pathlib import Path

import numpy as np
import skia

from . import audio
from . import config as C
from . import gfx as g
from .templates import TEMPLATES, Scene

def beat_grid(music: dict, spb: float):
    """Time (from the start of the video) of beat n: the track's detected beats, or a fixed tempo without music."""
    path = C.MUSIC / (music.get("file") or "_none_")
    if not path.is_file():
        return lambda n: n * spb
    beats = audio.analyze(path)["beats"]
    first = min(range(len(beats)), key=lambda i: abs(beats[i] - music.get("start", 0)))
    def at(n):
        if n == 0:
            return 0.0
        if first + n < len(beats):
            return beats[first + n] - music.get("start", 0)
        return beats[-1] - music.get("start", 0) + (first + n - len(beats) + 1) * spb
    return at

def timeline(board: dict, words: dict) -> dict:
    """Scene lengths are whole beats so every cut lands on the music grid.
    A narrated scene grows (in beats) until its sentence fits."""
    music = board.get("music") or {}
    spb = 60.0 / music.get("tempo", 100.0)
    grid = beat_grid(music, spb)
    scenes, beat = [], 0
    for sc in board["scenes"]:
        beats = sc["beats"]
        voice = words.get(sc["id"]) if board.get("mode") == "narrated" else None
        if voice:
            while grid(beat + beats) - grid(beat) < voice["duration"] + .3:
                beats += 1
        start, end = grid(beat), grid(beat + beats)
        scenes.append({"id": sc["id"], "start": round(start, 4), "end": round(end, 4), "beats": beats, "spb": round((end - start) / beats, 5),
                       "music": sc.get("music", "full"), "cue": sc.get("cue", "soft"), "sounds": sc.get("sounds", []),
                       "voice": voice["file"] if voice else None,
                       "words": [{**w, "start": w["start"] + start + .12, "end": w["end"] + start + .12} for w in voice["words"]] if voice else []})
        beat += beats
    return {"spb": spb, "duration": round(grid(beat), 4), "scenes": scenes}

def caption_chunks(words: list[dict], max_words=3, max_chars=16):
    chunks, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or len(" ".join(x["w"] for x in cur + [w])) > max_chars or cur[-1]["w"][-1] in ".,?!:;"):
            chunks.append(cur); cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    return chunks

def draw_captions(c, chunks, t):
    for i, ch in enumerate(chunks):
        end = min(ch[-1]["end"] + .25, chunks[i + 1][0]["start"] if i + 1 < len(chunks) else 1e9)
        if not ch[0]["start"] <= t < end:
            continue
        texts = [w["w"].upper().strip(".,;:") for w in ch]
        size = min(104, g.fit_size(" ".join(texts), 860, 104))
        f = g.font(size)
        space = f.measureText(" ")
        widths = [f.measureText(x) for x in texts]
        total = sum(widths) + space * (len(texts) - 1)
        pop = .86 + .14 * g.ease_back(min(1, (t - ch[0]["start"]) / .14))
        c.save(); c.translate(g.W / 2, C.CAPTION_Y); c.scale(pop, pop)
        x = -total / 2
        for k, (w, s, wd) in enumerate(zip(ch, texts, widths)):
            nxt = ch[k + 1]["start"] if k + 1 < len(ch) else end
            active = w["start"] <= t < nxt
            g.text(c, s, x, 0, size, "#FFD23F" if active else "#FFFFFF", stroke="#0B0604", stroke_w=14, align="left", shadow=.5)
            x += wd + space
        c.restore()

class Renderer:
    def __init__(self, board: dict, tl: dict):
        self.board, self.tl = board, tl
        self.theme = C.THEMES[board.get("theme", "dusk")]
        self.chunks = [caption_chunks(s["words"]) for s in tl["scenes"]]
        self.surface = skia.Surface(g.W, g.H)

    def scene_index(self, t):
        for i, s in enumerate(self.tl["scenes"]):
            if t < s["end"] - 1e-6:
                return i
        return len(self.tl["scenes"]) - 1

    def draw(self, t: float) -> skia.Surface:
        i = self.scene_index(t)
        sc, info = self.board["scenes"][i], self.tl["scenes"][i]
        local = t - info["start"]
        c = self.surface.getCanvas()
        c.save()
        theme = C.THEMES[sc.get("theme", self.board.get("theme", "dusk"))]
        ctx = Scene(local, info["end"] - info["start"], info.get("spb", self.tl["spb"]), theme, sc.get("params", {}), seed=i + 1)
        kind = sc.get("transition", "cut")
        if kind in ("whip", "zoom") and local < .2:       # moving transitions act on the whole incoming frame
            k = (1 - local / .2) ** 2
            if kind == "whip":
                c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(90 * k + .1, .1, skia.TileMode.kClamp)))
                c.translate(260 * k, 0); c.translate(g.W / 2, g.H / 2); c.scale(1 + .5 * k, 1 + .5 * k)
            else:
                c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(14 * k + .1, 14 * k + .1, skia.TileMode.kClamp)))
                c.translate(g.W / 2, g.H / 2); c.scale(1 + .35 * k, 1 + .35 * k)
            c.translate(-g.W / 2, -g.H / 2)
            TEMPLATES[sc["template"]]["draw"](c, ctx)
            c.restore()
        else:
            TEMPLATES[sc["template"]]["draw"](c, ctx)
        c.restore()
        g.transition(c, sc.get("transition", "cut"), local)
        if self.chunks[i]:
            draw_captions(c, self.chunks[i], t)
        g.watermark(c, self.board.get("watermark"))
        return self.surface

    def frame(self, t: float) -> np.ndarray:
        arr = self.draw(t).toarray(colorType=skia.kRGBA_8888_ColorType)
        end = self.board.get("ending", "fade")
        left = self.tl["duration"] - t
        if end == "loop" and left < .45:        # melt back into frame 0 so the replay is seamless
            k = g.ease_io(1 - left / .45)
            first = self.draw(0.0).toarray(colorType=skia.kRGBA_8888_ColorType)
            arr = (arr * (1 - k) + first * k).astype(np.uint8)
        elif end == "fade" and left < .3:
            arr = (arr * np.array([left / .3] * 3 + [1])).astype(np.uint8)
        return arr

def _worker(args):
    try:
        return _encode(args)
    except (BrokenPipeError, RuntimeError) as exc:      # encoder killed (usually memory): try the chunk once more
        print(f"render chunk failed ({exc}); retrying", flush=True)
        return _encode(args)

def _encode(args):
    board, tl, first, last, fps, out, crf = args
    import cv2
    cv2.setNumThreads(1)
    r = Renderer(board, tl)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{g.W}x{g.H}", "-r", str(fps),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p",
                            "-threads", "2", "-x264-params", "rc-lookahead=20", out], stdin=subprocess.PIPE)
    for n in range(first, last):
        enc.stdin.write(r.frame(n / fps).tobytes())
    enc.stdin.close()
    if enc.wait():
        raise RuntimeError("ffmpeg failed")
    return out

def render(board: dict, tl: dict, project: Path, fps=C.FPS, workers=None, crf=19) -> Path:
    total = int(round(tl["duration"] * fps))
    gb = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9
    workers = workers or int(os.environ.get("SHORTS_WORKERS", 0)) or max(1, min(os.cpu_count() or 2, int(gb // 1.3), 4))
    step = math.ceil(total / workers)
    parts = [(board, tl, a, min(total, a + step), fps, str(project / f".part{k}.mp4"), crf) for k, a in enumerate(range(0, total, step))]
    with mp.get_context("spawn").Pool(len(parts)) as pool:
        files = pool.map(_worker, parts)
    lst = project / ".parts.txt"
    lst.write_text("".join(f"file '{Path(f).name}'\n" for f in files))
    out = project / "video.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(project / "audio.wav"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    for f in files:
        Path(f).unlink()
    lst.unlink()
    import cv2
    cv2.imwrite(str(project / "thumbnail.jpg"), cv2.cvtColor(Renderer(board, tl).frame(0), cv2.COLOR_RGBA2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
    return out

def still(board: dict, tl: dict, t: float) -> np.ndarray:
    return Renderer(board, tl).frame(t)
