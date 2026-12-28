"""Typography: painted-on-the-world hooks, punchy captions, stamps and watermark."""
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .config import CREAM, FONTS, GOLD, H, INK, RED, W
from .fx import back_out, clamp

COLORS = {"*": GOLD, "!": RED, "": CREAM}


@lru_cache(maxsize=None)
def font(name, size):
    f = ImageFont.truetype(str(FONTS / name), size)
    if name.startswith("Montserrat"):
        f.set_variation_by_axes([700])
    return f


def _prem(img):
    a = np.asarray(img).astype(np.float32) / 255.0
    return np.dstack([a[..., :3] * a[..., 3:4], a[..., 3:4]]).astype(np.float32)


def _paste(canvas, layer, x, y, opacity=1.0):
    h, w = layer.shape[:2]
    x, y = int(x), int(y)
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + w, canvas.shape[1]), min(y + h, canvas.shape[0])
    if x1 <= x0 or y1 <= y0:
        return
    part = layer[y0 - y:y1 - y, x0 - x:x1 - x]
    roi = canvas[y0:y1, x0:x1]
    roi[:] = part[..., :3] * (255 * opacity) + roi * (1 - part[..., 3:4] * opacity)


@lru_cache(maxsize=256)
def word_image(word, size, color):
    f = font("Anton-Regular.ttf", size)
    stroke = max(4, size // 13)
    box = f.getbbox(word, stroke_width=stroke)
    pad = 24
    img = Image.new("RGBA", (box[2] - box[0] + pad * 2, box[3] - box[1] + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    org = (pad - box[0], pad - box[1])
    d.text((org[0] + 3, org[1] + size // 14), word, font=f, fill=INK + (190,), stroke_width=stroke, stroke_fill=INK + (190,))
    d.text(org, word, font=f, fill=color + (255,), stroke_width=stroke, stroke_fill=INK + (255,))
    return _prem(img)


def _parse(token):
    mark = token[0] if token[0] in "*!" else ""
    return token[len(mark):], COLORS[mark]


def caption(canvas, text, t, y=330, size=118, stagger=0.13):
    """'LINE ONE|*GOLD !RED' -> words pop in one after another."""
    if not text:
        return
    index = 0
    for row, line in enumerate(text.split("|")):
        words = [_parse(w) for w in line.split()]
        fs = size
        while True:
            images = [word_image(w, fs, c) for w, c in words]
            gap = -int(fs * 0.16)
            total = sum(i.shape[1] for i in images) + gap * (len(images) - 1)
            if total <= W - 70 or fs < 50:
                break
            fs = int(fs * 0.92)
        x = (W - total) / 2
        cy = y + row * size * 1.18
        for img in images:
            p = clamp((t - index * stagger) / 0.22)
            if p > 0:
                s = 0.45 + 0.55 * back_out(p)
                layer = img if abs(s - 1) < 0.005 else cv2.resize(img, None, fx=s, fy=s)
                _paste(canvas, layer, x + img.shape[1] / 2 - layer.shape[1] / 2, cy - layer.shape[0] / 2, clamp(p * 2))
            x += img.shape[1] + gap
            index += 1


@lru_cache(maxsize=16)
def _painted(text, width):
    """Big weathered lettering, later laid flat on the ground in perspective."""
    lines = text.split("|")
    rendered = []
    for line in lines:
        word, color = _parse(line) if line[0] in "*!" else (line, CREAM)
        size = 300
        f = font("Anton-Regular.ttf", size)
        while f.getlength(word) > width:
            size -= 6
            f = font("Anton-Regular.ttf", size)
        rendered.append((word, color, f, size))
    height = int(sum(s * 1.22 for *_, s in rendered)) + 60
    img = Image.new("RGBA", (width + 60, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    y = 20
    for word, color, f, size in rendered:
        x = (width + 60 - f.getlength(word)) / 2
        d.text((x + 8, y + 14), word, font=f, fill=INK + (215,), stroke_width=10, stroke_fill=INK + (215,))
        d.text((x, y), word, font=f, fill=color + (255,), stroke_width=6, stroke_fill=INK + (255,))
        y += int(size * 1.22)
    a = np.asarray(img).copy()
    rng = np.random.default_rng(5)
    wear = cv2.GaussianBlur(rng.random(a.shape[:2]).astype(np.float32), (0, 0), 2.2)
    a[..., 3] = np.where(wear > 0.555, (a[..., 3] * 0.45).astype(np.uint8), a[..., 3])
    return _prem(Image.fromarray(a))


def painted_hook(canvas, text, t, top=330, bottom=1230, top_w=720, bottom_w=1040):
    layer = _painted(text, 900)
    h, w = layer.shape[:2]
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    dst = np.float32([[(W - top_w) / 2, top], [(W + top_w) / 2, top], [(W + bottom_w) / 2, bottom], [(W - bottom_w) / 2, bottom]])
    M = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(layer, M, (W, H), flags=cv2.INTER_LINEAR)
    op = 0.9 + 0.1 * clamp(t * 4)  # readable on frame 0: the first frame IS the thumbnail
    canvas[:] = warped[..., :3] * (255 * op) + canvas * (1 - warped[..., 3:4] * op)


def stamp(canvas, text, t, y, color=RED, size=150, angle=-8):
    if t <= 0:
        return
    f = font("Anton-Regular.ttf", size)
    tw = int(f.getlength(text))
    img = Image.new("RGBA", (tw + 110, int(size * 1.55)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([6, 6, img.width - 6, img.height - 6], 22, fill=INK + (150,), outline=color + (255,), width=13)
    d.text((55, int(size * 0.08)), text, font=f, fill=color + (255,))
    img = img.rotate(-angle, expand=True, resample=Image.BICUBIC)
    s = 1 + 1.6 * (1 - clamp(t / 0.18)) ** 2
    layer = _prem(img)
    if s > 1.005:
        layer = cv2.resize(layer, None, fx=s, fy=s)
    _paste(canvas, layer, (W - layer.shape[1]) / 2, y - layer.shape[0] / 2, clamp(t / 0.1))


def watermark(canvas, handle, y=1690):
    f = font("Montserrat.ttf", 36)
    img = Image.new("RGBA", (int(f.getlength(handle)) + 20, 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text((11, 11), handle, font=f, fill=(0, 0, 0, 150))
    d.text((10, 8), handle, font=f, fill=(255, 255, 255, 215))
    _paste(canvas, _prem(img), (W - img.width) / 2, y)
