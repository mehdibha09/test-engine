"""Code-drawn characters and landscapes: the fallback when a scene has no painted art.
Shaded volumes with ink outline (never stick figures), so a topic renders with zero assets."""
from __future__ import annotations
import math
import random
from functools import lru_cache

import numpy as np
import skia

from . import gfx as g

# joints in a 600x1000 space: head, neck, hip, then (elbow, hand) x2 and (knee, foot) x2
POSES = {
    "run":     ((330, 150), (310, 250), (285, 540), (200, 350), (265, 450), (430, 360), (500, 255), (420, 650), (400, 850), (225, 720), (100, 800)),
    "stand":   ((300, 140), (300, 245), (300, 540), (205, 390), (195, 530), (395, 390), (405, 530), (255, 730), (245, 930), (345, 730), (355, 930)),
    "arms_up": ((300, 230), (300, 335), (300, 590), (185, 260), (140, 100), (415, 260), (460, 100), (250, 760), (210, 940), (350, 760), (390, 940)),
    "kneel":   ((380, 330), (350, 420), (270, 640), (340, 560), (400, 660), (450, 540), (470, 680), (420, 760), (380, 930), (210, 900), (70, 930)),
    "climb":   ((370, 200), (340, 295), (280, 560), (430, 380), (510, 300), (260, 440), (210, 560), (420, 640), (420, 840), (230, 750), (150, 930)),
    "fallen":  ((480, 700), (400, 760), (230, 870), (440, 850), (480, 940), (370, 860), (390, 950), (140, 930), (30, 940), (130, 870), (20, 870)),
}

@lru_cache(maxsize=64)
def figure(pose="run", skin="#8D5530", shirt="#D9442E", shorts="#1E2230") -> g.Sprite:
    W, H = 600, 1000
    head, neck, hip, el1, hd1, el2, hd2, kn1, ft1, kn2, ft2 = POSES[pose]
    surf = skia.Surface(W, H)
    c = surf.getCanvas(); c.clear(0)
    ink = "#1B0F0C"

    def shade(hex_, k):
        h = hex_.lstrip("#")
        return "#%02X%02X%02X" % tuple(int(max(0, min(255, int(h[i:i + 2], 16) * k))) for i in (0, 2, 4))

    def limb(a, b, w0, w1, color):
        ang = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2
        dx, dy = math.cos(ang), math.sin(ang)
        p = skia.Path()
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        wm = max(w0, w1) * 1.12
        p.moveTo(a[0] + dx * w0, a[1] + dy * w0)
        p.quadTo(mid[0] + dx * wm, mid[1] + dy * wm, b[0] + dx * w1, b[1] + dy * w1)
        p.lineTo(b[0] - dx * w1, b[1] - dy * w1)
        p.quadTo(mid[0] - dx * wm, mid[1] - dy * wm, a[0] - dx * w0, a[1] - dy * w0)
        p.close()
        c.drawPath(p, g.paint(ink, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=12))
        sh = skia.GradientShader.MakeLinear([(a[0] - dx * w0, a[1] - dy * w0), (a[0] + dx * w0, a[1] + dy * w0)],
                                            [g.col(shade(color, .68)), g.col(shade(color, .68)), g.col(color), g.col(shade(color, 1.18))], [0, .42, .45, 1])
        c.drawCircle(a[0], a[1], w0, g.paint(color)); c.drawCircle(b[0], b[1], w1, g.paint(color))
        c.drawPath(p, skia.Paint(AntiAlias=True, Shader=sh))

    def shoe(f, k):
        ang = math.degrees(math.atan2(f[1] - k[1], f[0] - k[0])) - 90
        c.save(); c.translate(*f); c.rotate(ang * 0.5)
        r = skia.Rect(-28, -18, 62, 30)
        c.drawRoundRect(r, 22, 22, g.paint(ink, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=12))
        c.drawRoundRect(r, 22, 22, g.paint("#EDEBE6"))
        c.drawRect(skia.Rect(-24, 16, 58, 30), g.paint("#B9402C"))
        c.restore()

    # back limbs first
    limb(neck, el1, 34, 25, shade(skin, .8)); limb(el1, hd1, 25, 17, shade(skin, .8)); c.drawCircle(*hd1, 24, g.paint(shade(skin, .8)))
    limb(hip, kn2, 52, 30, shade(skin, .8)); limb(kn2, ft2, 30, 18, shade(skin, .8)); shoe(ft2, kn2)
    limb(hip, (hip[0] + (kn2[0] - hip[0]) * .55, hip[1] + (kn2[1] - hip[1]) * .55), 62, 42, shade(shorts, .8))
    limb(neck, hip, 82, 54, shirt)
    limb(hip, kn1, 54, 32, skin); limb(kn1, ft1, 32, 19, skin); shoe(ft1, kn1)
    limb(hip, (hip[0] + (kn1[0] - hip[0]) * .55, hip[1] + (kn1[1] - hip[1]) * .55), 64, 44, shorts)
    limb((neck[0], neck[1] - 30), neck, 30, 34, skin)
    # head
    hx, hy = head
    c.drawOval(skia.Rect(hx - 66, hy - 82, hx + 66, hy + 80), g.paint(ink, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=12))
    c.drawOval(skia.Rect(hx - 66, hy - 82, hx + 66, hy + 80), g.paint(skin))
    hair = skia.Path(); hair.moveTo(hx - 70, hy - 8)
    hair.cubicTo(hx - 90, hy - 120, hx + 90, hy - 125, hx + 70, hy - 10)
    hair.cubicTo(hx + 30, hy - 58, hx - 30, hy - 58, hx - 70, hy - 8)
    c.drawPath(hair, g.paint("#171012"))
    for s in (-1, 1):
        ex = hx + s * 26 + 8
        c.drawOval(skia.Rect(ex - 13, hy - 8, ex + 13, hy + 6), g.paint("#FFF6EA"))
        c.drawCircle(ex + 3, hy - 1, 6.5, g.paint(ink))
        c.drawLine(ex - 18, hy - 22 - s * 4, ex + 18, hy - 22 + s * 4, g.paint(ink, 1, StrokeWidth=9, StrokeCap=skia.Paint.kRound_Cap))
    c.drawLine(hx - 8, hy + 40, hx + 34, hy + 38, g.paint(shade(skin, .45), 1, StrokeWidth=8, StrokeCap=skia.Paint.kRound_Cap))
    limb(neck, el2, 37, 26, skin); limb(el2, hd2, 26, 18, skin); c.drawCircle(*hd2, 25, g.paint(skin))
    limb(neck, ((neck[0] * .55 + el2[0] * .45), (neck[1] * .55 + el2[1] * .45)), 40, 31, shirt)

    img = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
    ys, xs = np.nonzero(img[..., 3] > 10)
    return g.Sprite(img[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy())


def _ridge(c, base, amp, color, seed, snow=False):
    r = random.Random(seed)
    pts = [(-100 + i * 140, base - r.random() * amp) for i in range(11)]
    p = skia.Path(); p.moveTo(-100, g.H + 100)
    for x, y in pts:
        p.lineTo(x, y)
    p.lineTo(g.W + 200, g.H + 100); p.close()
    c.drawPath(p, g.paint(color))
    if snow:
        for x, y in pts:
            q = skia.Path(); q.moveTo(x, y); q.lineTo(x + 70, y + 90); q.lineTo(x + 25, y + 70); q.lineTo(x - 5, y + 105); q.lineTo(x - 60, y + 80); q.close()
            c.save(); c.clipPath(p, True); c.drawPath(q, g.paint("#F4F8FF", .92)); c.restore()

def landscape(c, kind: str, t: float, theme, cam: g.Camera):
    """Layered code-drawn environments with parallax: road, stadium, mountain, spotlight, night."""
    top, bottom, ground, ink, accent, paper = theme
    W, H = g.W, g.H
    g.linear(c, 0, 0, 0, H * .62, [top, bottom])
    horizon = H * .52
    c.save(); cam.apply(c, .25)
    if kind != "spotlight":
        g.glow(c, W * .72, H * .2, 560, accent, .55)
        c.drawCircle(W * .72, H * .2, 92, g.paint(paper, .95))
    r = random.Random(11)
    for i in range(7):   # flat stylised clouds
        x = (r.random() * W * 1.4 + t * (6 + i)) % (W * 1.4) - 200
        y = H * .08 + r.random() * H * .3
        for k in range(4):
            c.drawOval(skia.Rect.MakeXYWH(x + k * 55, y - (k % 3) * 18, 170, 52), g.paint(paper, .16))
    c.restore()
    c.save(); cam.apply(c, .5)
    if kind in ("road", "mountain", "night"):
        _ridge(c, horizon, 430 if kind != "road" else 220, g_mix(top, ground, .45), 3, snow=kind != "road")
        _ridge(c, horizon + 90, 200, g_mix(top, ground, .7), 5)
    elif kind == "stadium":
        for row in range(7):
            y = horizon - 260 + row * 44
            c.drawRect(skia.Rect(-100, y, W + 100, y + 30), g.paint(g_mix(ground, top, .4 + row * .05)))
            rr = random.Random(row)
            for i in range(90):
                c.drawCircle(rr.random() * W, y + 12 + rr.random() * 10, 6, g.paint(rr.choice([accent, paper, bottom, "#7884DA"]), .5 + .3 * math.sin(t * 5 + i)))
        for x in (120, W - 120):
            c.drawRect(skia.Rect(x - 7, horizon - 640, x + 7, horizon - 260), g.paint(ink))
            g.glow(c, x, horizon - 650, 260, "#FFFFFF", .8)
    c.restore()
    c.save(); cam.apply(c, 1.0)
    if kind == "spotlight":
        g.linear(c, 0, 0, 0, H, ["#05040A", "#161222"])
        p = skia.Path(); p.moveTo(W * .4, -50); p.lineTo(W * .6, -50); p.lineTo(W * .92, H * .8); p.lineTo(W * .08, H * .8); p.close()
        c.drawPath(p, g.paint(paper, .13))
        c.drawOval(skia.Rect(W * .08, H * .75, W * .92, H * .85), g.paint(paper, .2))
    else:
        base = {"mountain": "#DCE9F7", "night": "#8FA6C9"}.get(kind, ground)
        g.linear(c, 0, horizon, 0, H, [g_mix(base, bottom, .25), g_mix(base, ink, .35)], rect=skia.Rect(-200, horizon, W + 200, H + 200))
        if kind in ("road", "stadium"):
            road = skia.Path(); road.moveTo(W * .46, horizon); road.lineTo(W * .54, horizon); road.lineTo(W * 1.12, H + 40); road.lineTo(-W * .12, H + 40); road.close()
            c.drawPath(road, g.paint("#A33A2C" if kind == "stadium" else "#3B241D"))
            for side in (-1, 1):
                c.drawLine(W / 2 + side * 36, horizon, W / 2 + side * W * .56, H, g.paint(paper, .8, StrokeWidth=9))
            for i in range(9):   # dashes rushing towards the camera
                z = ((i / 9 + t * .55) % 1.0) ** 2.2
                y = horizon + z * (H - horizon)
                c.drawRect(skia.Rect(W / 2 - 3 - 11 * z, y, W / 2 + 3 + 11 * z, y + 8 + 130 * z), g.paint(accent, .9))
        else:
            _ridge(c, H * .84, 130, g_mix(base, "#FFFFFF", .4), 9)
    c.restore()

def g_mix(a, b, k):
    a, b = a.lstrip("#"), b.lstrip("#")
    return "#%02X%02X%02X" % tuple(int(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k) for i in (0, 2, 4))
