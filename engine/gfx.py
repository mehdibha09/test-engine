"""Skia drawing primitives: easing, camera, sticker cut-outs, particles, text, transitions."""
from __future__ import annotations
import math
import random
from functools import lru_cache

import cv2
import numpy as np
import skia

from . import config as C

W, H = C.W, C.H
SAMPLING = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


# ---------- basics ----------
def col(hex_, a: float = 1.0) -> int:
    h = hex_.lstrip("#")
    return skia.ColorSetARGB(int(255 * clamp(a)), int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))

def lerp(a, b, t):
    return a + (b - a) * t

def ease_out(t):
    t = clamp(t); return 1 - (1 - t) ** 3

def ease_in(t):
    t = clamp(t); return t ** 3

def ease_io(t):
    t = clamp(t); return t * t * (3 - 2 * t)

def ease_back(t, s=1.9):
    t = clamp(t) - 1; return 1 + t * t * ((s + 1) * t + s)

def paint(color, a=1.0, **kw):
    p = skia.Paint(AntiAlias=True, Color=col(color, a))
    for k, v in kw.items():
        getattr(p, "set" + k)(v)
    return p

def linear(c, x0, y0, x1, y1, colors, pos=None, alpha=1.0, rect=None):
    sh = skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [col(k, alpha) if isinstance(k, str) else k for k in colors], pos)
    p = skia.Paint(AntiAlias=True, Shader=sh)
    c.drawRect(rect or skia.Rect(0, 0, W, H), p)

def radial(c, cx, cy, r, colors, pos=None, mode=None):
    sh = skia.GradientShader.MakeRadial((cx, cy), max(1, r), colors, pos)
    p = skia.Paint(AntiAlias=True, Shader=sh)
    if mode is not None:
        p.setBlendMode(mode)
    c.drawCircle(cx, cy, r, p)

def glow(c, cx, cy, r, color, a=0.6):
    radial(c, cx, cy, r, [col(color, a), col(color, 0)], mode=skia.BlendMode.kScreen)

def vignette(c, strength=0.6):
    radial_sh = skia.GradientShader.MakeRadial((W / 2, H * 0.47), H * 0.66,
                                               [col("#000000", 0), col("#000000", 0), col("#000000", strength)], [0, 0.55, 1])
    c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=radial_sh))

def overlay(c, color, a):
    if a > 0.003:
        c.drawRect(skia.Rect(0, 0, W, H), paint(color, a))


# ---------- camera ----------
class Camera:
    """Zoom about a focus point plus offset. parallax < 1 moves less (far layers)."""
    def __init__(self, zoom=1.0, fx=W / 2, fy=H / 2, dx=0.0, dy=0.0, rot=0.0):
        self.zoom, self.fx, self.fy, self.dx, self.dy, self.rot = zoom, fx, fy, dx, dy, rot

    def apply(self, c, parallax=1.0):
        z = 1 + (self.zoom - 1) * parallax
        c.translate(self.fx + self.dx * parallax, self.fy + self.dy * parallax)
        c.rotate(self.rot * parallax)
        c.scale(z, z)
        c.translate(-self.fx, -self.fy)


# ---------- images ----------
def to_image(rgba: np.ndarray) -> skia.Image:
    rgba = np.ascontiguousarray(rgba)
    return skia.Image.fromarray(rgba, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType).withDefaultMipmaps()

@lru_cache(maxsize=64)
def background(name: str, blur: float = 0.0) -> skia.Image:
    """Cover-fit a background painting to 1080x1920 (with 8% bleed for camera moves)."""
    path = next(p for p in (C.ART / f"{name}.jpg", C.ART / f"{name}.png") if p.exists())
    img = cv2.imread(str(path))
    bw, bh = int(W * 1.08), int(H * 1.08)
    s = max(bw / img.shape[1], bh / img.shape[0])
    img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4)
    y, x = (img.shape[0] - bh) // 2, (img.shape[1] - bw) // 2
    img = img[y:y + bh, x:x + bw]
    if name == "bg_stadium_road":        # paint out the trademarked rings in the generated art
        x0, y0, x1, y1 = int(bw * .42), int(bh * .362), int(bw * .575), int(bh * .405)
        mask = np.zeros(img.shape[:2], np.uint8); mask[y0:y1, x0:x1] = 255
        img = cv2.inpaint(img, mask, 9, cv2.INPAINT_TELEA)
    if blur:
        img = cv2.GaussianBlur(img, (0, 0), blur)
    return to_image(cv2.cvtColor(img, cv2.COLOR_BGR2RGBA))

def draw_bg(c, name, cam: Camera, blur=0.0, parallax=0.6):
    img = background(name, blur)
    c.save(); cam.apply(c, parallax)
    c.drawImage(img, -(img.width() - W) / 2, -(img.height() - H) / 2, SAMPLING)
    c.restore()

class Sprite:
    """A character cut-out with cached sticker-outline, silhouette and shadow versions."""
    def __init__(self, rgba: np.ndarray):
        self.pad = 40
        rgba = cv2.copyMakeBorder(rgba, self.pad, self.pad, self.pad, self.pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
        self.rgba = rgba
        self.h, self.w = rgba.shape[:2]
        self.plain = to_image(rgba)
        a = rgba[..., 3]
        r = max(3, int(self.h * 0.008))
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
        ring = cv2.GaussianBlur(cv2.dilate(a, k), (0, 0), 0.8)
        halo = cv2.GaussianBlur(cv2.dilate(a, k), (0, 0), r * 2.2)
        self.ring = self._flat(ring, C.STICKER)
        self.halo = self._flat((halo * 0.75).astype(np.uint8), "#FFD9A0")
        self.alpha = a

    def _flat(self, alpha, color):
        h = color.lstrip("#")
        out = np.empty((*alpha.shape, 4), np.uint8)
        out[..., 0], out[..., 1], out[..., 2] = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        out[..., 3] = alpha
        return to_image(out)

    @lru_cache(maxsize=8)
    def silhouette(self, color="#0B0508"):
        return self._flat(self.alpha, color)

    def draw(self, c, cx, foot_y, height, *, flip=False, rot=0.0, sx=1.0, sy=1.0, skew=0.0, sticker=True,
             tint=None, silhouette=None, alpha=1.0, shadow=True):
        s = height / (self.h - 2 * self.pad)
        if shadow and not silhouette:
            c.drawOval(skia.Rect.MakeXYWH(cx - self.w * s * 0.34, foot_y - height * 0.025, self.w * s * 0.68, height * 0.05),
                       paint("#000000", 0.38 * alpha, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14)))
        c.save()
        c.translate(cx, foot_y)
        c.rotate(rot)
        c.skew(skew, 0)
        c.scale(s * sx * (-1 if flip else 1), s * sy)
        c.translate(-self.w / 2, -(self.h - self.pad))
        p = skia.Paint(AntiAlias=True, Alphaf=alpha)
        if silhouette:
            c.drawImage(self.silhouette(silhouette), 0, 0, SAMPLING, p)
        else:
            if sticker:
                c.drawImage(self.halo, 0, 0, SAMPLING, p)
                c.drawImage(self.ring, 0, 0, SAMPLING, p)
            if tint:
                p.setColorFilter(skia.ColorFilters.Blend(col(tint[0], tint[1]), skia.BlendMode.kSrcATop))
            c.drawImage(self.plain, 0, 0, SAMPLING, p)
        c.restore()

@lru_cache(maxsize=64)
def sprite(name: str) -> Sprite:
    img = cv2.imread(str(C.ART / f"{name}.png"), cv2.IMREAD_UNCHANGED)
    if img is None:
        raise FileNotFoundError(f"missing art: assets/art/{name}.png")
    return Sprite(cv2.cvtColor(img, cv2.COLOR_BGRA2RGBA))


# ---------- particles & lines (deterministic in t) ----------
def particles(c, kind: str, t: float, seed=1, n=None, intensity=1.0):
    r = random.Random(seed)
    n = int((n or {"dust": 70, "snow": 240, "rain": 220, "confetti": 110, "embers": 60, "bokeh": 26}[kind]) * intensity)
    for _ in range(n):
        x0, y0, z = r.random() * W, r.random() * H, r.random()
        ph = r.random() * 6.28
        if kind == "snow":
            x = (x0 - t * (120 + 340 * z) + 30 * math.sin(t * 2 + ph)) % W
            y = (y0 + t * (140 + 260 * z)) % H
            c.drawCircle(x, y, 2 + 6 * z * z, paint("#FFFFFF", 0.35 + 0.5 * z))
        elif kind == "rain":
            x = (x0 - t * 260) % W
            y = (y0 + t * (1500 + 900 * z)) % H
            c.drawLine(x, y, x - 9, y + 40 + 40 * z, paint("#CFE0FF", 0.18 + 0.25 * z, StrokeWidth=2 + z))
        elif kind == "confetti":
            x = (x0 + 50 * math.sin(t * 3 + ph)) % W
            y = (y0 + t * (180 + 240 * z)) % H
            c.save(); c.translate(x, y); c.rotate((t * 260 + ph * 57) % 360)
            c.drawRect(skia.Rect.MakeXYWH(-7 - 6 * z, -4, 14 + 12 * z, 8 + 4 * z),
                       paint(r.choice(["#FFC53D", "#FF4D5A", "#FFFFFF", "#4FB3FF", "#7BE28A"]), 0.95))
            c.restore()
        elif kind == "embers":
            y = (y0 - t * (90 + 180 * z)) % H
            x = (x0 + 26 * math.sin(t * 2.4 + ph)) % W
            c.drawCircle(x, y, 1.5 + 4 * z, paint("#FFB347", 0.3 + 0.6 * z, BlendMode=skia.BlendMode.kScreen))
        elif kind == "bokeh":
            y = (y0 - t * 26 * (0.3 + z)) % H
            glow(c, x0, y, 14 + 40 * z, "#FFE2B0", 0.10 + 0.12 * z)
        else:  # dust
            x = (x0 + t * (18 + 40 * z)) % W
            y = (y0 - t * 14 + 12 * math.sin(t + ph)) % H
            c.drawCircle(x, y, 1 + 3 * z, paint("#FFE9C4", 0.12 + 0.3 * z))

def speed_lines(c, cx, cy, color="#C9141F", t=0.0, n=64, inner=330, seed=3, alpha=1.0):
    r = random.Random(seed + int(t * 12))       # re-jitter 12 times a second
    for i in range(n):
        a = i / n * 6.2832 + r.random() * 0.06
        wdt = 0.008 + r.random() * 0.03
        ri = inner * (0.8 + r.random() * 0.9)
        p = skia.Path()
        p.moveTo(cx + math.cos(a) * ri, cy + math.sin(a) * ri)
        p.lineTo(cx + math.cos(a - wdt) * 2400, cy + math.sin(a - wdt) * 2400)
        p.lineTo(cx + math.cos(a + wdt) * 2400, cy + math.sin(a + wdt) * 2400)
        p.close()
        c.drawPath(p, paint(color, alpha))

def rays(c, cx, cy, t, color="#FFE7B0", a=0.10, n=14):
    for i in range(n):
        ang = i / n * 6.2832 + t * 0.12
        p = skia.Path(); p.moveTo(cx, cy)
        p.lineTo(cx + math.cos(ang - .07) * 2200, cy + math.sin(ang - .07) * 2200)
        p.lineTo(cx + math.cos(ang + .07) * 2200, cy + math.sin(ang + .07) * 2200); p.close()
        c.drawPath(p, paint(color, a, BlendMode=skia.BlendMode.kScreen))


# ---------- text ----------
@lru_cache(maxsize=8)
def typeface(name="Anton-Regular"):
    tf = skia.Typeface.MakeFromFile(str(C.FONTS / f"{name}.ttf"))
    if tf is None:
        raise FileNotFoundError(f"font not found: {name}")
    return tf

def font(size, name="Anton-Regular"):
    f = skia.Font(typeface(name), size)
    f.setEdging(skia.Font.Edging.kAntiAlias); f.setSubpixel(True)
    return f

TEXT_LOG = None      # QC sets this to a list to collect on-screen text rectangles

def fit_size(text, width, max_size, name="Anton-Regular"):
    w = font(100, name).measureText(text)
    return min(max_size, 100 * width / max(1, w))

def text(c, s, cx, y, size, fill="#FFFFFF", *, stroke=None, stroke_w=0, shadow=0.0, alpha=1.0,
         name="Anton-Regular", align="center"):
    f = font(size, name)
    w = f.measureText(s)
    x = cx - w / 2 if align == "center" else cx
    if TEXT_LOG is not None and alpha > .3:
        r = c.getTotalMatrix().mapRect(skia.Rect(x, y - size * .86, x + w, y + size * .06))
        TEXT_LOG.append((s, (r.left(), r.top(), r.right(), r.bottom())))
    if shadow:
        c.drawString(s, x + size * .05, y + size * .08, f, paint("#000000", shadow * alpha,
                     MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1, size * .03))))
    if stroke:
        c.drawString(s, x, y, f, paint(stroke, alpha, Style=skia.Paint.kStroke_Style, StrokeWidth=stroke_w,
                                       StrokeJoin=skia.Paint.kRound_Join))
    c.drawString(s, x, y, f, paint(fill, alpha))
    return w

def text_block(c, lines, cx, top, width, *, max_size=230, fill="#FFFFFF", accent=None, shadow=0.55,
               stroke=None, stroke_w=0, reveal=1.0, gap=0.08, drop=60, max_height=900):
    """Stacked condensed capitals, each line fitted to the width. reveal: 0..1 staggers the lines.
    A line starting with '*' is drawn in the accent colour. Returns bottom y."""
    clean = [l.lstrip("*").upper() for l in lines]
    sizes = [fit_size(l, width, max_size) for l in clean]
    total = sum(s * (1 + gap) for s in sizes)
    if total > max_height:
        sizes = [s * max_height / total for s in sizes]
    y = top
    for i, (raw, line, s) in enumerate(zip(lines, clean, sizes)):
        t = clamp((reveal * (len(lines) + 0.6) - i) / 1.0)
        y += s * 0.98
        if t > 0:
            text(c, line, cx, y - (1 - ease_back(t)) * drop, s, accent if (raw.startswith("*") and accent) else fill,
                 shadow=shadow, alpha=ease_out(t * 2), stroke=stroke, stroke_w=stroke_w)
        y += s * (gap + 0.08)
    return y

def painted_text(c, lines, quad, color="#FFF3DC", accent="#FFC53D", alpha=0.96):
    """Text painted onto a surface: the block is warped onto quad (TL,TR,BR,BL) in perspective."""
    bw, bh = 800.0, 1000.0
    m = skia.Matrix()
    m.setPolyToPoly([skia.Point(0, 0), skia.Point(bw, 0), skia.Point(bw, bh), skia.Point(0, bh)],
                    [skia.Point(*p) for p in quad])
    clean = [l.lstrip("*").upper() for l in lines]
    sizes = [fit_size(l, bw, 420) for l in clean]
    scale = min(1.0, bh / sum(s * 0.98 for s in sizes))
    c.save(); c.concat(m)
    y = 0.0
    for line, s in zip(clean, sizes):      # dark underpaint keeps the words legible on snow or sand
        s *= scale
        y += s * 0.9
        f = font(s)
        c.drawString(line, bw / 2 - f.measureText(line) / 2, y + s * .03, f,
                     paint("#150B08", .75, Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=26,
                           MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7)))
        y += s * 0.08
    y = 0.0
    r = random.Random(7)
    c.saveLayer(None, None)
    for raw, line, s in zip(lines, clean, sizes):
        s *= scale
        y += s * 0.9
        text(c, line, bw / 2, y, s, accent if raw.startswith("*") else color, alpha=alpha)
        y += s * 0.08
    for _ in range(1400):   # worn paint
        c.drawCircle(r.random() * bw, r.random() * bh, r.random() * 3.2,
                     skia.Paint(BlendMode=skia.BlendMode.kDstOut, Color=skia.ColorSetARGB(150, 0, 0, 0)))
    c.restore(); c.restore()

def crack(c, x, y, length, seed, progress=1.0, color="#1A0E0A", width=7):
    r = random.Random(seed)
    p = skia.Path(); p.moveTo(x, y)
    for i in range(int(14 * clamp(progress))):
        x += r.uniform(-34, 34); y += length / 14
        p.lineTo(x, y)
    c.drawPath(p, paint(color, 0.85, Style=skia.Paint.kStroke_Style, StrokeWidth=width, StrokeCap=skia.Paint.kRound_Cap))


# ---------- transitions & finishing ----------
def transition(c, kind: str, t: float, color="#000000"):
    """Draw the incoming transition on top of a scene. t = seconds since the cut."""
    if kind == "flash":
        overlay(c, "#FFF6E8", 0.85 * (1 - ease_out(t / 0.22)))
    elif kind == "black":
        overlay(c, "#000000", 1 - ease_out(t / 0.45))
    elif kind == "iris" and t < 0.5:
        r = 40 + ease_io(t / 0.5) * 1500
        p = skia.Path(); p.addRect(skia.Rect(-20, -20, W + 20, H + 20)); p.addCircle(W / 2, H * .46, r, skia.PathDirection.kCCW)
        p.setFillType(skia.PathFillType.kEvenOdd)
        c.drawPath(p, paint("#000000", 1, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 40)))
    elif kind == "blink" and t < 0.75:
        # eyelids open, close a little, then open fully (POV waking up, seen twice in the references)
        k = t / 0.75
        openness = ease_out(k / .35) * .55 if k < .35 else (lerp(.55, .2, (k - .35) / .2) if k < .55 else lerp(.2, 1.6, ease_in((k - .55) / .45)))
        hh = openness * H * .62
        p = skia.Path(); p.addRect(skia.Rect(-200, -200, W + 200, H + 200))
        eye = skia.Path(); eye.addOval(skia.Rect(-420, H * .47 - hh, W + 420, H * .47 + hh), skia.PathDirection.kCCW)
        p.addPath(eye); p.setFillType(skia.PathFillType.kEvenOdd)
        c.drawPath(p, paint("#050102", 1, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 70)))
    elif kind == "stripes" and t < 0.3:
        k = t / 0.3
        x = lerp(-200, W + 500, k)
        for i in range(-2, 12):
            p = skia.Path(); yy = i * 220
            p.moveTo(x, yy); p.lineTo(x + W, yy); p.lineTo(x + W - 320, yy + 220); p.lineTo(x - 320, yy + 220); p.close()
            c.drawPath(p, paint("#C89A22" if i % 2 else "#111522"))

def watermark(c, label=None):
    text(c, label or C.WATERMARK, W / 2, C.WATERMARK_Y, 32, "#FFFFFF", alpha=0.62, shadow=0.5, name="Montserrat")
