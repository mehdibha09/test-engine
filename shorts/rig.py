"""Puppet warp: move parts of a flat illustration with smooth, weighted deformation.

An op acts on an elliptical region given in 0..1 sprite coordinates:
  ("rot",   cx, cy, rx, ry, degrees)        rotate around (cx, cy)
  ("limb",  cx, cy, rx, ry, px, py, deg)    rotate region around pivot (px, py)
  ("move",  cx, cy, rx, ry, dx, dy)         shift (dx, dy as fraction of size)
  ("scale", cx, cy, rx, ry, sx, sy)         inflate / squash (breathing, blinking)
  ("sway",  amount)                         lean the whole figure, feet planted
"""
import cv2
import numpy as np

STEP = 6  # the deformation field is solved on a coarse grid, then upsampled


def _weight(X, Y, cx, cy, rx, ry):
    d = np.sqrt(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2)
    t = np.clip((1.35 - d) / 0.7, 0, 1)
    return t * t * (3 - 2 * t)


def warp(sprite, ops):
    h, w = sprite.h, sprite.w
    gw, gh = w // STEP + 2, h // STEP + 2
    X, Y = np.meshgrid(np.linspace(0, w - 1, gw, dtype=np.float32), np.linspace(0, h - 1, gh, dtype=np.float32))
    MX, MY = X.copy(), Y.copy()
    for op in ops:
        kind = op[0]
        if kind == "sway":
            MX -= op[1] * w * ((h - Y) / h) ** 1.5
            continue
        cx, cy, rx, ry = op[1] * w, op[2] * h, op[3] * w, op[4] * h
        k = _weight(X, Y, cx, cy, rx, ry)
        if kind in ("rot", "limb"):
            px, py, deg = (cx, cy, op[5]) if kind == "rot" else (op[5] * w, op[6] * h, op[7])
            th = -np.radians(deg) * k
            dx, dy = MX - px, MY - py
            MX = px + dx * np.cos(th) - dy * np.sin(th)
            MY = py + dx * np.sin(th) + dy * np.cos(th)
        elif kind == "move":
            MX -= op[5] * w * k
            MY -= op[6] * h * k
        elif kind == "scale":
            MX = MX + (MX - cx) * (1 / op[5] - 1) * k
            MY = MY + (MY - cy) * (1 / op[6] - 1) * k
    full_x = cv2.resize(MX.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    full_y = cv2.resize(MY.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.remap(sprite.img, full_x, full_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


def breathe(t, rate=0.55, amount=0.018, cy=0.45):
    s = np.sin(t * 2 * np.pi * rate)
    return [("scale", 0.5, cy, 0.34, 0.16, 1 + amount * s, 1 + amount * 0.6 * s),
            ("move", 0.5, 0.16, 0.45, 0.24, 0, -amount * 0.25 * s)]

