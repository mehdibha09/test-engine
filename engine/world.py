"""Procedural low-poly sets (frozen lake at night, under the ice) and their effects.
Everything is drawn in world coordinates with a little margin so the camera can pan, zoom and shake."""
from __future__ import annotations
import math
import random
from functools import lru_cache

import skia

from . import gfx as g
from .rig import mix_hex

X0, X1 = -420.0, 1500.0
HORIZON = 990.0       # surface set: where the lake meets the mountains
ICE_TOP = 560.0       # underwater set: top of the ice slab
CEIL = 790.0          # underwater set: underside of the ice


def tri(c, pts, color, a=1.0):
    p = skia.Path()
    p.moveTo(*pts[0])
    for pt in pts[1:]:
        p.lineTo(*pt)
    p.close()
    c.drawPath(p, g.paint(color, a))


def poly(c, pts, color, a=1.0, ink=None, ink_w=6):
    p = skia.Path()
    p.moveTo(*pts[0])
    for pt in pts[1:]:
        p.lineTo(*pt)
    p.close()
    c.drawPath(p, g.paint(color, a))
    if ink:
        c.drawPath(p, g.paint(ink, a, Style=skia.Paint.kStroke_Style, StrokeWidth=ink_w, StrokeJoin=skia.Paint.kRound_Join))


@lru_cache(maxsize=8)
def mesh(y0, y1, rows, cols, seed, power):
    """Jittered triangle grid. power > 1 packs rows toward y0, < 1 toward y1 (fake perspective)."""
    rnd = random.Random(seed)
    cw = (X1 - X0) / cols
    pts = []
    for r in range(rows + 1):
        k = (r / rows) ** power
        y = y0 + (y1 - y0) * k
        jy = (y1 - y0) / rows * .35
        row = []
        for i in range(cols + 1):
            edge = r in (0, rows)
            row.append((X0 + i * cw + rnd.uniform(-.34, .34) * cw + (r % 2) * cw * .4, y + (0 if edge else rnd.uniform(-jy, jy))))
        pts.append(row)
    tris = []
    for r in range(rows):
        for i in range(cols):
            a, b, cc, d = pts[r][i], pts[r][i + 1], pts[r + 1][i], pts[r + 1][i + 1]
            for t in (((a, b, cc), (b, d, cc)) if (r + i) % 2 else ((a, b, d), (a, d, cc))):
                tris.append((t, sum(p[0] for p in t) / 3, sum(p[1] for p in t) / 3, rnd.random()))
    return tuple(tris)


# ---------- surface ----------
def sky(c, t, moon=(800, 330), aurora=1.0):
    g.linear(c, 0, 0, 0, HORIZON, ["#040818", "#101D45", "#24406A"], [0, .55, 1], rect=skia.Rect(X0, -600, X1, HORIZON + 4))
    rnd = random.Random(5)
    for i in range(110):
        x, y = rnd.uniform(X0, X1), rnd.uniform(-300, HORIZON - 190)
        tw = .55 + .45 * math.sin(t * rnd.uniform(1.5, 4) + i)
        c.drawCircle(x, y, rnd.uniform(1.2, 3.2), g.paint("#DDE9FF", tw * .8))
    for band, (base, color, amp) in enumerate(((300, "#2BE3B0", 80), (430, "#3C9BFF", 62), (210, "#8A6BFF", 46))):
        path = skia.Path()
        xs = [X0 + i * 80 for i in range(int((X1 - X0) / 80) + 2)]
        top = [(x, base + amp * math.sin(x / 260 + t * .45 + band * 2) + 30 * math.sin(x / 90 - t * .7)) for x in xs]
        path.moveTo(*top[0])
        for p in top[1:]:
            path.lineTo(*p)
        for x, y in reversed(top):
            path.lineTo(x, y + 120 + 40 * math.sin(x / 130 + t))
        path.close()
        c.drawPath(path, g.paint(color, .17 * aurora, BlendMode=skia.BlendMode.kScreen,
                                 MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26)))
    mx, my = moon
    g.glow(c, mx, my, 380, "#9DBBFF", .42)
    disc = skia.Path()
    disc.addCircle(mx, my, 80)
    bite = skia.Path()
    bite.addCircle(mx + 36, my - 24, 68)
    crescent = skia.Op(disc, bite, skia.PathOp.kDifference_PathOp)
    c.drawPath(crescent, g.paint("#F3F7FF"))


def mountains(c, shift=0.0):
    for k, (color, lit, h, seed, par) in enumerate((("#152650", "#22386A", 210, 11, .35), ("#0B1634", "#132247", 130, 4, .6))):
        rnd = random.Random(seed)
        x = X0 - 100
        while x < X1 + 100:
            w, hh = rnd.uniform(200, 420), rnd.uniform(.4, 1.0) * h
            ox = x + shift * par
            peak = (ox + w * .48, HORIZON - hh)
            tri(c, [(ox - 60, HORIZON + 2), peak, (ox + w + 60, HORIZON + 2)], color)
            tri(c, [peak, (ox + w * .66, HORIZON + 2), (ox + w * .36, HORIZON + 2)], lit, .55)
            x += w * .72


def lake(c, t, moon_x=800, dark_under=0.0):
    g.linear(c, 0, HORIZON, 0, 1920, ["#5B7AB0", "#3D5688", "#1A2949", "#090F20"], [0, .22, .7, 1], rect=skia.Rect(X0, HORIZON, X1, 2500))
    for pts, cx, cy, r in mesh(HORIZON, 2300, 14, 13, 21, 1.7):
        depth = (cy - HORIZON) / 1000
        moonlit = math.exp(-((cx - moon_x + (cy - HORIZON) * .35) / 190) ** 2) * max(0, 1 - depth)
        if r > .5:
            tri(c, pts, "#C5DCFF", (r - .5) * .16 * max(.25, 1 - depth) + moonlit * .28)
        else:
            tri(c, pts, "#050B1C", (.5 - r) * .26)
    for i in range(16):                                   # glints along the moon path
        y = HORIZON + 8 + (i / 16) ** 1.6 * 520
        w = (30 + i * 9) * (.6 + .4 * math.sin(t * 2.6 + i * 1.9))
        c.drawRoundRect(skia.Rect(moon_x - (y - HORIZON) * .35 - w, y, moon_x - (y - HORIZON) * .35 + w, y + 3 + i * .3), 3, 3, g.paint("#E8F1FF", .26 - i * .012))


def surface(c, t, *, moon=(800, 330), shift=0.0, scroll=0.0):
    sky(c, t, moon)
    mountains(c, shift)
    lake(c, t, moon[0])
    if scroll:
        rnd = random.Random(17)
        for _ in range(46):
            depth = rnd.random()
            y = HORIZON + 30 + depth ** 1.3 * 900
            length = 40 + 190 * depth
            x = (rnd.uniform(0, X1 - X0) - t * scroll * (.25 + depth)) % (X1 - X0) + X0
            c.drawLine(x, y, x + length, y, g.paint("#DCEBFF", .2 + .3 * depth, Style=skia.Paint.kStroke_Style, StrokeWidth=3 + 7 * depth, StrokeCap=skia.Paint.kRound_Cap))


def hole(c, x, y, rx, ry, t, rubble=True, glow=0.0):
    rnd = random.Random(int(rx))
    pts = [(x + math.cos(a) * rx * rnd.uniform(.82, 1.16), y + math.sin(a) * ry * rnd.uniform(.82, 1.16))
           for a in (i / 11 * math.tau for i in range(11))]
    poly(c, [(px, py - 16) for px, py in pts], "#C4DCF8", ink="#0A1020")
    poly(c, [(px, py + 2) for px, py in pts], "#061424", ink="#0A1020", ink_w=4)
    for i in range(3):
        w = rx * (.55 - i * .12)
        yy = y + (i - 1) * ry * .34 + math.sin(t * 3 + i) * 3
        c.drawLine(x - w, yy, x + w * .7, yy, g.paint("#7FC4E8", .4, Style=skia.Paint.kStroke_Style, StrokeWidth=4))
    if glow:
        g.glow(c, x, y, rx * 1.6, "#FFB449", glow)
    if rubble:
        for i in range(12):
            a = i / 12 * math.tau + rnd.random()
            bx, by = x + math.cos(a) * rx * rnd.uniform(1.05, 1.4), y + math.sin(a) * ry * rnd.uniform(1.05, 1.55)
            s = rnd.uniform(13, 34)
            poly(c, [(bx - s, by), (bx - s * .3, by - s * .8), (bx + s, by - s * .35), (bx + s * .55, by + s * .25)], "#A9C8EE", ink="#0A1020", ink_w=5)


def slab(c, x, y, w, h, angle, sink=0.0):
    c.save()
    c.translate(x, y + sink)
    c.rotate(angle)
    poly(c, [(-w / 2, -h * .35), (-w * .15, -h * .55), (w / 2, -h * .3), (w * .42, h * .3), (-w * .4, h * .36)], "#9CBDE8", ink="#0A1020")
    poly(c, [(-w * .4, h * .36), (w * .42, h * .3), (w * .38, h * .72), (-w * .34, h * .8)], "#47679C", ink="#0A1020")
    tri(c, [(-w * .15, -h * .55), (w * .1, h * .1), (w / 2, -h * .3)], "#D6E8FF", .5)
    c.restore()


def crack(c, x, y, length, seed, progress=1.0, color="#EAF6FF", width=7, squash=1.0, spread=math.tau, base=0.0, edge=None, arms=7, forks=.45):
    """Branching fracture growing from a point; deterministic so it stays put between frames."""
    if progress <= 0:
        return
    rnd = random.Random(seed)
    segs = []
    for k in range(arms):
        a = base + spread * (k / arms) + rnd.uniform(-.3, .3)
        px, py = x, y
        reach = length * rnd.uniform(.55, 1.0)
        steps = 6
        for i in range(steps):
            f = g.clamp(progress * steps - i)
            a2 = a + rnd.uniform(-.75, .75)
            nx, ny = px + math.cos(a2) * reach / steps, py + math.sin(a2) * reach / steps * squash
            fork = rnd.random() < forks
            fa = a2 + rnd.choice((-1, 1)) * rnd.uniform(.6, 1.2)
            if f > 0:
                wd = max(1.5, width * (1 - i / steps))
                segs.append((px, py, g.lerp(px, nx, f), g.lerp(py, ny, f), wd))
                if fork and f >= 1:
                    segs.append((nx, ny, nx + math.cos(fa) * reach / 9, ny + math.sin(fa) * reach / 9 * squash, wd * .5))
            px, py = nx, ny
    for tone, extra in ((edge, 6), (color, 0)):
        if tone:
            for x0, y0, x1, y1, wd in segs:
                c.drawLine(x0, y0, x1, y1, g.paint(tone, .94, Style=skia.Paint.kStroke_Style, StrokeWidth=wd + extra, StrokeCap=skia.Paint.kRound_Cap))


# ---------- under the ice ----------
def _ice_edge(y, amp, seed, step=110):
    rnd = random.Random(seed)
    return [(X0 + i * step, y + rnd.uniform(-amp, amp)) for i in range(int((X1 - X0) / step) + 2)]


def hole_points(gx, rx):
    return [(gx - rx, ICE_TOP - 22), (gx - rx * .4, ICE_TOP - 8), (gx + rx * .35, ICE_TOP - 26), (gx + rx, ICE_TOP - 14),
            (gx + rx * .72, ICE_TOP + 120), (gx + rx * .9, CEIL + 30), (gx + rx * .2, CEIL + 12), (gx - rx * .75, CEIL + 34), (gx - rx * .8, ICE_TOP + 130)]


def under(c, t, *, lights=(), red=0.0, gap=None, thin=None):
    """Cross-section: night sky, a solid slab of lake ice, black water below.
    lights: (x, y, radius, colour, strength). gap: (x, half width, open 0..1) a hole through the slab."""
    g.linear(c, 0, -300, 0, ICE_TOP, ["#030716", "#132650"], rect=skia.Rect(X0, -600, X1, ICE_TOP + 30))
    rnd = random.Random(5)
    for i in range(60):
        c.drawCircle(rnd.uniform(X0, X1), rnd.uniform(-250, ICE_TOP - 90), rnd.uniform(1.2, 3), g.paint("#DDE9FF", .5 + .3 * math.sin(t * 3 + i)))
    g.glow(c, 880, 250, 260, "#9DBBFF", .4)
    disc, bite = skia.Path(), skia.Path()
    disc.addCircle(880, 250, 52)
    bite.addCircle(904, 234, 44)
    c.drawPath(skia.Op(disc, bite, skia.PathOp.kDifference_PathOp), g.paint("#F3F7FF"))
    for x in range(int(X0), int(X1), 210):
        tri(c, [(x - 60, ICE_TOP + 4), (x + 100, ICE_TOP - 70 - (x * 7919 % 90)), (x + 270, ICE_TOP + 4)], "#0C1838")

    # water
    g.linear(c, 0, CEIL - 40, 0, 1920, ["#2B86A8", "#12506F", "#072B43", "#020C17"], [0, .28, .6, 1], rect=skia.Rect(X0, CEIL - 40, X1, 2500))
    for pts, cx, cy, r in mesh(CEIL, 1560, 7, 12, 8, 1.3):
        depth = g.clamp((cy - CEIL) / 700)
        base = mix_hex("#2E86A6", "#061F33", depth)
        color = mix_hex(base, "#9FE0F0" if r > .5 else "#021321", abs(r - .5) * .3)
        for lx, ly, rad, lc, k in lights:
            d = math.hypot(cx - lx, cy - ly) / rad
            if d < 1:
                color = mix_hex(color, lc, (1 - d) ** 1.5 * k * .8)
        if red:
            color = mix_hex(color, "#5C0E1C", red * (.3 + .3 * r) * (1 - depth * .5))
        tri(c, pts, color)

    # the slab
    top, bottom = _ice_edge(ICE_TOP, 12, 31), _ice_edge(CEIL, 26, 3)
    slab_path = skia.Path()
    slab_path.moveTo(*top[0])
    for pt in top[1:] + bottom[::-1]:
        slab_path.lineTo(*pt)
    slab_path.close()
    c.save()
    c.clipPath(slab_path, True)
    g.linear(c, 0, ICE_TOP, 0, CEIL, ["#D5EEFA", "#8FC3DE", "#4B8CB4"], [0, .45, 1], rect=skia.Rect(X0, ICE_TOP - 40, X1, CEIL + 40))
    for pts, cx, cy, r in mesh(ICE_TOP - 30, CEIL + 40, 3, 15, 12, 1.0):
        tri(c, pts, "#FFFFFF" if r > .5 else "#1E5A86", abs(r - .5) * .55)
        for lx, ly, rad, lc, k in lights:
            d = math.hypot(cx - lx, cy - ly) / rad
            if d < 1:
                tri(c, pts, lc, (1 - d) * k * .55)
    if red:
        c.drawRect(skia.Rect(X0, ICE_TOP - 40, X1, CEIL + 40), g.paint("#B3202C", red * .3))
    if thin:
        g.glow(c, thin[0], thin[1], 360, "#E8FBFF", thin[2])
    c.restore()
    c.drawPath(slab_path, g.paint("#061626", 1, Style=skia.Paint.kStroke_Style, StrokeWidth=9))
    for edge, width, a in ((top, 16, .95), (bottom, 5, .55)):
        line = skia.Path()
        line.moveTo(*edge[0])
        for pt in edge[1:]:
            line.lineTo(*pt)
        c.drawPath(line, g.paint("#F2FAFF", a, Style=skia.Paint.kStroke_Style, StrokeWidth=width, StrokeCap=skia.Paint.kRound_Cap))
    if gap:
        gx, rx, opened = gap
        pts = hole_points(gx, rx)
        if opened > .8:
            poly(c, pts, "#132C55", ink="#061626", ink_w=10)
            g.linear(c, 0, ICE_TOP + 80, 0, CEIL + 20, ["#3A93B8", "#2B86A8"], rect=skia.Rect(gx - rx * .72, ICE_TOP + 90, gx + rx * .72, CEIL + 14))
            wave = skia.Path()                            # open water surface inside the hole
            wave.moveTo(gx - rx * .76, ICE_TOP + 92)
            for i in range(1, 13):
                wave.lineTo(gx - rx * .76 + i * rx * .125, ICE_TOP + 92 + 7 * math.sin(t * 5 + i * 1.3))
            c.drawPath(wave, g.paint("#DDF6FF", .9, Style=skia.Paint.kStroke_Style, StrokeWidth=7))
            g.glow(c, gx, CEIL - 60, rx * 1.7, "#BFEAFF", .5)
        else:                                             # refrozen: a thin clear skin with light behind it
            poly(c, pts, "#E4FAFF", .35 + .5 * opened, ink="#0B2C46", ink_w=7)
            g.glow(c, gx, (ICE_TOP + CEIL) / 2, rx * 1.9, "#D6F6FF", .25 + .5 * opened)
            for i in range(4):
                c.drawLine(gx - rx * .5 + i * rx * .24, ICE_TOP + 40 + i * 22, gx - rx * .3 + i * rx * .24, ICE_TOP + 20 + i * 22,
                           g.paint("#FFFFFF", .9, Style=skia.Paint.kStroke_Style, StrokeWidth=7, StrokeCap=skia.Paint.kRound_Cap))
    for i in range(6):                                    # light shafts
        x = X0 + 220 + i * 330 + math.sin(t * .6 + i * 1.7) * 60
        path = skia.Path()
        path.moveTo(x, CEIL + 10)
        path.lineTo(x + 70, CEIL + 10)
        path.lineTo(x - 90, 1800)
        path.lineTo(x - 260, 1800)
        path.close()
        sh = skia.GradientShader.MakeLinear([(0, CEIL), (0, 1700)], [g.col("#A8E4FF", .13 * (1 - red)), g.col("#A8E4FF", 0)])
        c.drawPath(path, skia.Paint(AntiAlias=True, Shader=sh, BlendMode=skia.BlendMode.kScreen))
    lakebed(c, t)


def lakebed(c, t):
    for k, (y, color, seed) in enumerate(((1500, "#062236", 2), (1600, "#020F1B", 9))):
        rnd = random.Random(seed)
        path = skia.Path()
        path.moveTo(X0, 2500)
        x = X0
        while x <= X1 + 160:
            path.lineTo(x, y + rnd.uniform(-70, 60))
            x += 150
        path.lineTo(X1 + 160, 2500)
        path.close()
        c.drawPath(path, g.paint(color))
        for i in range(34):
            bx = X0 + rnd.uniform(0, X1 - X0)
            h = rnd.uniform(60, 190)
            weed = skia.Path()
            weed.moveTo(bx, y + 80)
            sway = math.sin(t * 1.4 + i) * 22
            weed.quadTo(bx - sway, y + 40 - h * .5, bx + sway, y - h * .5)
            c.drawPath(weed, g.paint(color, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=11, StrokeCap=skia.Paint.kRound_Cap))


def motes(c, t, n=90, seed=2):
    rnd = random.Random(seed)
    for i in range(n):
        x = (rnd.uniform(X0, X1) + t * rnd.uniform(-14, 14)) % (X1 - X0) + X0
        y = CEIL + (rnd.uniform(0, 1100) - t * rnd.uniform(4, 22)) % 1100
        c.drawCircle(x, y, rnd.uniform(1.5, 4.5), g.paint("#CDEFFF", rnd.uniform(.12, .45)))


def bubble(c, x, y, r, a=1.0):
    c.drawCircle(x, y, r, g.paint("#CFF3FF", .16 * a))
    c.drawCircle(x, y, r, g.paint("#E6FBFF", .75 * a, Style=skia.Paint.kStroke_Style, StrokeWidth=max(2, r * .13)))
    c.drawCircle(x - r * .32, y - r * .34, r * .2, g.paint("#FFFFFF", .9 * a))


def bubbles(c, x, y, t, start, *, n=10, spread=50, rise=230, size=14, life=1.6, seed=1, stream=False):
    """A burst (or, with stream=True, a continuous trail) rising from a point."""
    rnd = random.Random(seed)
    for i in range(n):
        delay, vx, vy, r = rnd.uniform(0, life if stream else .25), rnd.uniform(-1, 1), rnd.uniform(.5, 1.3), rnd.uniform(.35, 1.2) * size
        age = t - start - delay
        if stream and age > 0:
            age %= life
        if 0 <= age < life:
            bx = x + vx * spread * (.4 + age) + math.sin(age * 9 + i) * 8
            by = y - rise * vy * age
            if by > CEIL + 22:
                bubble(c, bx, by, r, (1 - (age / life) ** 2) * g.clamp((by - CEIL - 22) / 90))


def shards(c, x, y, age, *, n=18, speed=700, size=30, seed=4, gravity=1500, up=True, color="#CBE6FF"):
    if age < 0 or age > 1.1:
        return
    rnd = random.Random(seed)
    for i in range(n):
        a = rnd.uniform(-math.pi, 0) if up else rnd.uniform(0, math.tau)
        v, s = rnd.uniform(.3, 1.0) * speed, rnd.uniform(.35, 1.0) * size
        px = x + math.cos(a) * v * age
        py = y + math.sin(a) * v * age + .5 * gravity * age * age
        c.save()
        c.translate(px, py)
        c.rotate(age * rnd.uniform(-500, 500))
        poly(c, [(-s, -s * .3), (s * .2, -s * .8), (s * .9, s * .4), (-s * .2, s * .6)], color, 1 - g.clamp((age - .7) / .4), ink="#0A1020", ink_w=4)
        c.restore()


def snow(c, t, n=120, seed=7, wind=120):
    rnd = random.Random(seed)
    for i in range(n):
        depth = rnd.random()
        x = (rnd.uniform(0, 1500) - t * wind * (.4 + depth)) % 1500 - 210
        y = (rnd.uniform(0, 2100) + t * (50 + 90 * depth)) % 2100 - 90
        c.drawCircle(x, y, 1.5 + 3.5 * depth, g.paint("#E9F2FF", .25 + .45 * depth))
