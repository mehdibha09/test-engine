"""Art loading: chroma key, pose-sheet splitting, sticker outline and placement.

Sprites are premultiplied float32 RGBA so scaling never drags green fringes in.
"""
from functools import lru_cache

import cv2
import numpy as np

from .config import H, W


def load_rgb(path):
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(f"Missing art file: {path}")
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def chroma_key(rgb):
    """Green screen -> straight RGBA with spill removed."""
    f = rgb.astype(np.float32)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    dominance = g - np.maximum(r, b)
    alpha = 1.0 - np.clip((dominance - 35.0) / 90.0, 0, 1)
    alpha = cv2.erode(alpha, np.ones((3, 3), np.uint8))
    alpha = cv2.GaussianBlur(alpha, (3, 3), 0)
    spill = dominance > 0
    g[spill] = np.maximum(r, b)[spill]
    return np.dstack([r, g, b, alpha * 255]).clip(0, 255).astype(np.uint8)


def split_sheet(rgba, count, rows=1):
    """Cut a pose sheet into `count` sprites using connected components (reading order)."""
    mask = (rgba[..., 3] > 60).astype(np.uint8)
    joined = cv2.dilate(mask, np.ones((7, 7), np.uint8))
    n, labels, stats, cent = cv2.connectedComponentsWithStats(joined)
    order = sorted(range(1, n), key=lambda i: -stats[i, cv2.CC_STAT_AREA])[:count]
    if len(order) < count:
        raise ValueError(f"Expected {count} poses, found {len(order)}. Regenerate the sheet with wider gaps.")
    band = rgba.shape[0] / rows
    order.sort(key=lambda i: (int(cent[i][1] // band), cent[i][0]))
    out = []
    for i in order:
        x, y, w, h = stats[i, :4]
        piece = rgba[y:y + h, x:x + w].copy()
        piece[..., 3] = np.where(labels[y:y + h, x:x + w] == i, piece[..., 3], 0)
        out.append(piece)
    return out


class Sprite:
    def __init__(self, rgba, outline=True, ref_height=None):
        h = ref_height or rgba.shape[0]
        width = max(3, int(round(h * 0.0065)))
        pad = width * 5
        img = cv2.copyMakeBorder(rgba, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
        fg = img.astype(np.float32) / 255.0
        a = fg[..., 3:4]
        prem = np.dstack([fg[..., :3] * a, a])
        if outline:
            # The signature look: warm-white "sticker" rim plus a soft amber glow.
            k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (width * 2 + 1, width * 2 + 1))
            ring = cv2.GaussianBlur(cv2.dilate(a[..., 0], k), (3, 3), 0)[..., None]
            glow = cv2.GaussianBlur(ring[..., 0], (0, 0), width * 1.8)[..., None] * 0.55
            under_a = ring + glow * (1 - ring)
            under = np.dstack([
                ring * np.array([1.0, 0.94, 0.82], np.float32)
                + glow * (1 - ring) * np.array([1.0, 0.68, 0.3], np.float32),
                under_a,
            ])
            prem = prem + under * (1 - a)
        self.img = prem.astype(np.float32)
        self.h, self.w = self.img.shape[:2]
        self.pad = pad
        # Horizontal centre of the torso keeps run cycles from jittering.
        alpha = a[: int(a.shape[0] * 0.55), :, 0]
        xs = alpha.sum(axis=0)
        self.cx = float((xs * np.arange(len(xs))).sum() / max(xs.sum(), 1))

    @property
    def body_h(self):
        return self.h - 2 * self.pad


def blit(canvas, sprite, x, y, height, rot=0.0, flip=False, opacity=1.0, anchor="feet",
         img=None, sx=1.0, sy=1.0, tint=None):
    """Draw sprite so its anchor lands at (x, y). `height` is the on-screen body height."""
    src = sprite.img if img is None else img
    s = height / sprite.body_h
    ax = sprite.cx if anchor == "feet" else sprite.w / 2
    ay = {"feet": sprite.h - sprite.pad, "center": sprite.h / 2, "top": sprite.pad}[anchor]
    th = np.radians(rot)
    fx = -1 if flip else 1
    a = np.cos(th) * s * sx * fx
    b = -np.sin(th) * s * sy
    c = np.sin(th) * s * sx * fx
    d = np.cos(th) * s * sy
    M = np.array([[a, b, x - a * ax - b * ay], [c, d, y - c * ax - d * ay]], np.float32)
    corners = np.array([[0, 0, 1], [sprite.w, 0, 1], [0, sprite.h, 1], [sprite.w, sprite.h, 1]], np.float32) @ M.T
    x0, y0 = np.floor(corners.min(0)).astype(int)
    x1, y1 = np.ceil(corners.max(0)).astype(int)
    x0, y0 = max(x0, 0), max(y0, 0)
    x1, y1 = min(x1, canvas.shape[1]), min(y1, canvas.shape[0])
    if x1 <= x0 or y1 <= y0:
        return
    M[0, 2] -= x0
    M[1, 2] -= y0
    warped = cv2.warpAffine(src, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    alpha = warped[..., 3:4] * opacity
    color = warped[..., :3] * (255.0 * opacity)
    if tint is not None:
        color = color * np.array(tint, np.float32)
    roi = canvas[y0:y1, x0:x1]
    roi[:] = color + roi * (1 - alpha)


def shadow(canvas, x, y, width, strength=0.5):
    """Soft contact shadow so cut-outs sit on the ground."""
    w, h = int(width), max(int(width * 0.18), 8)
    x0, y0 = int(x - w), int(y - h)
    yy, xx = np.mgrid[0:h * 2, 0:w * 2].astype(np.float32)
    d = ((xx - w) / w) ** 2 + ((yy - h) / h) ** 2
    m = np.clip(1 - d, 0, 1) * strength
    cx0, cy0 = max(x0, 0), max(y0, 0)
    cx1, cy1 = min(x0 + w * 2, canvas.shape[1]), min(y0 + h * 2, canvas.shape[0])
    if cx1 <= cx0 or cy1 <= cy0:
        return
    sub = m[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]
    canvas[cy0:cy1, cx0:cx1] *= (1 - sub[..., None])


class Art:
    """All art slots of one story. Slot names are the engine's contract."""

    def __init__(self, folder):
        self.dir = folder

    @lru_cache(maxsize=None)
    def bg(self, name):
        rgb = load_rgb(self.dir / f"bg_{name}.png")
        scale = max(W / rgb.shape[1], H / rgb.shape[0])
        rgb = cv2.resize(rgb, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        y = (rgb.shape[0] - H) // 2
        x = (rgb.shape[1] - W) // 2
        return rgb[y:y + H, x:x + W].copy()

    def _sheet(self, name, count, rows=1):
        pieces = split_sheet(chroma_key(load_rgb(self.dir / f"{name}.png")), count, rows)
        ref = max(p.shape[0] for p in pieces)
        return [Sprite(p, ref_height=ref) for p in pieces]

    @lru_cache(maxsize=None)
    def run(self):
        return self._sheet("run", 4)

    @lru_cache(maxsize=None)
    def poses(self):
        start, hurt, kneel, sit = self._sheet("poses", 4, rows=2)
        return {"start": start, "hurt": hurt, "kneel": kneel, "sit": sit}

    @lru_cache(maxsize=None)
    def mentor(self):
        worried, running = self._sheet("dad", 2)
        return {"worried": worried, "run": running}

    @lru_cache(maxsize=None)
    def single(self, name):
        rgba = chroma_key(load_rgb(self.dir / f"{name}.png"))
        ys, xs = np.where(rgba[..., 3] > 60)
        return Sprite(rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
