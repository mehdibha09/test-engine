"""Camera, atmosphere and grading. Everything is deterministic in (time, seed)."""
from functools import lru_cache

import cv2
import numpy as np

from .config import H, W


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def ease(v):
    v = clamp(v)
    return v * v * (3 - 2 * v)


def ease_out(v):
    return 1 - (1 - clamp(v)) ** 3


def back_out(v):
    v = clamp(v)
    c = 1.9
    return 1 + (c + 1) * (v - 1) ** 3 + c * (v - 1) ** 2


def lerp(a, b, v):
    return a + (b - a) * v


def camera(img, zoom=1.0, fx=0.5, fy=0.5, dx=0.0, dy=0.0, rot=0.0):
    """Zoom into (fx, fy), with optional pan/roll."""
    cx, cy = fx * W, fy * H
    M = cv2.getRotationMatrix2D((cx, cy), rot, zoom)
    M[0, 2] += dx
    M[1, 2] += dy
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def shake(t, strength, speed=31.0):
    return (np.sin(t * speed * 1.7) + np.sin(t * speed * 2.9)) * strength * 0.5, \
           (np.cos(t * speed * 2.3) + np.sin(t * speed * 1.3)) * strength * 0.5


def background(art, name, blur=0.0, dim=1.0, **cam):
    img = art.bg(name)
    if blur:
        img = cv2.GaussianBlur(img, (0, 0), blur)
    img = camera(img, **cam) if cam else img
    return img.astype(np.float32) * dim


def add_light(canvas, x, y, radius, color, strength=1.0):
    """Cheap additive bloom drawn at quarter resolution."""
    s = 4
    yy, xx = np.mgrid[0:H // s, 0:W // s].astype(np.float32)
    d = np.sqrt((xx - x / s) ** 2 + (yy - y / s) ** 2) / (radius / s)
    g = (np.clip(1 - d, 0, 1) ** 2 * strength).astype(np.float32)
    g = cv2.resize(g, (W, H))[..., None]
    canvas += g * np.array(color, np.float32) * (1 - canvas / 330.0)


def rays(canvas, x, y, t, color=(255, 214, 150), strength=0.16):
    s = 4
    yy, xx = np.mgrid[0:H // s, 0:W // s].astype(np.float32)
    ang = np.arctan2(yy - y / s, xx - x / s)
    dist = np.hypot(xx - x / s, yy - y / s) / (H / s)
    m = np.clip(np.sin(ang * 13 + t * 0.6) * np.sin(ang * 7 - t * 0.4), 0, 1) * np.clip(1 - dist, 0, 1)
    m = cv2.resize(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3), (W, H))
    canvas += (m * strength)[..., None] * np.array(color, np.float32)


def particles(canvas, t, kind="dust", count=70, seed=3):
    rng = np.random.default_rng(seed)
    layer = np.zeros((H // 2, W // 2, 3), np.uint8)
    mask = np.zeros((H // 2, W // 2), np.uint8)
    for _ in range(count):
        x, y, sp, ph, r = rng.random(5)
        if kind == "confetti":
            px = (x * W + np.sin(t * 2 + ph * 9) * 60) % W
            py = (y * H + t * (220 + sp * 330)) % H
            col = [(255, 190, 60), (232, 58, 48), (70, 120, 235), (255, 245, 225)][int(ph * 4)]
            box = cv2.boxPoints(((px / 2, py / 2), (5 + r * 8, max(1.5, abs(np.sin(t * 7 + ph * 9)) * 8)), (t * 200 * sp + ph * 360)))
            cv2.fillConvexPoly(layer, box.astype(np.int32), col, cv2.LINE_AA)
            cv2.fillConvexPoly(mask, box.astype(np.int32), 235, cv2.LINE_AA)
        elif kind == "rain":
            px = (x * W * 1.3 - t * 260) % W
            py = (y * H + t * (1500 + sp * 600)) % H
            p1, p2 = (int(px / 2), int(py / 2)), (int(px / 2 - 4), int(py / 2 + 26))
            cv2.line(layer, p1, p2, (190, 210, 240), 1, cv2.LINE_AA)
            cv2.line(mask, p1, p2, 120, 1, cv2.LINE_AA)
        else:
            px = (x * W + np.sin(t * 0.7 + ph * 9) * 45 + t * 14 * (sp - 0.5) * 4) % W
            py = (y * H - t * (18 + sp * 55)) % H
            rad = 1 + int(r * r * 4)
            alpha = int(60 + 150 * (0.5 + 0.5 * np.sin(t * 2.2 + ph * 9)))
            cv2.circle(layer, (int(px / 2), int(py / 2)), rad, (255, 226, 180), -1, cv2.LINE_AA)
            cv2.circle(mask, (int(px / 2), int(py / 2)), rad, alpha, -1, cv2.LINE_AA)
    layer = cv2.resize(layer, (W, H)).astype(np.float32)
    a = cv2.resize(mask, (W, H)).astype(np.float32)[..., None] / 255.0
    canvas[:] = canvas * (1 - a) + layer * a


def speed_lines(canvas, t, strength=1.0, horizontal=True, seed=11):
    rng = np.random.default_rng(seed + int(t * 24))
    mask = np.zeros((H, W), np.uint8)
    for _ in range(int(34 * strength)):
        if horizontal:
            y = int(rng.random() * H)
            x = int(rng.random() * W)
            cv2.line(mask, (x, y), (x + int(180 + rng.random() * 420), y), int(70 + rng.random() * 130), int(2 + rng.random() * 4), cv2.LINE_AA)
        else:
            ang = rng.random() * np.pi * 2
            r0 = 620 + rng.random() * 300
            c = np.array([W / 2, H * 0.48])
            d = np.array([np.cos(ang), np.sin(ang) * 1.5])
            cv2.line(mask, tuple((c + d * r0).astype(int).tolist()), tuple((c + d * 1500).astype(int).tolist()), int(90 + rng.random() * 140), int(3 + rng.random() * 7), cv2.LINE_AA)
    a = mask.astype(np.float32)[..., None] / 255.0
    canvas[:] = canvas * (1 - a) + 255 * a * np.array([1.0, 0.95, 0.85], np.float32)


@lru_cache(maxsize=None)
def _vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H / 2) / (H * 0.66)) ** 2)
    return (1 - np.clip(d - 0.48, 0, 1) * 0.78)[..., None].astype(np.float32)


@lru_cache(maxsize=None)
def _grain():
    rng = np.random.default_rng(7)
    return [cv2.resize(rng.normal(0, 2.6, (H // 2, W // 2)).astype(np.float32), (W, H))[..., None] for _ in range(6)]


def grade(canvas, frame, mood="warm"):
    """Final cinematic pass: tone, vignette, film grain."""
    tone = {"warm": (1.05, 1.0, 0.93), "cold": (0.84, 0.94, 1.12), "red": (1.18, 0.82, 0.78),
            "gold": (1.1, 1.02, 0.86), "night": (0.93, 0.95, 1.07)}[mood]
    canvas *= np.array(tone, np.float32)
    canvas[:] = (canvas - 118) * 1.07 + 118
    canvas *= _vignette()
    canvas += _grain()[frame % 6]
    return np.clip(canvas, 0, 255).astype(np.uint8)
