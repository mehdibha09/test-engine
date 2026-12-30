"""Jointed puppet rig: forward kinematics, two-bone IK, named poses, beat-locked cycles,
cel shading, faces and a trailing scarf. Replaces whole-sprite skewing for scenes that need acting.

Angles are degrees: 0 = down, +90 = forward (the way the character faces), 180 = up.
"""
from __future__ import annotations
import math

import skia

from . import gfx as g

UPPER, FORE, THIGH, SHIN, TORSO, HEAD = 74.0, 70.0, 90.0, 86.0, 112.0, 46.0

LOOKS = {
    "calm": {"body": "#DCF3F6", "shade": "#93C3D4", "gear": "#2E8C9E", "scarf": "#FFB547", "label": "#FFD58A"},
    "rage": {"body": "#FBE3DA", "shade": "#D59C97", "gear": "#D92E2B", "scarf": "#E8443A", "label": "#FF6A5C"},
}
INK = "#0A1020"


def P(lean=0, head=0, sf=10, ef=15, sb=-10, eb=15, hf=8, kf=8, hb=-8, kb=8, bob=0):
    return dict(lean=lean, head=head, sf=sf, ef=ef, sb=sb, eb=eb, hf=hf, kf=kf, hb=hb, kb=kb, bob=bob)


POSES = {
    "stand": P(),
    "ready": P(lean=8, sf=30, ef=70, sb=-15, eb=60, hf=22, kf=20, hb=-18, kb=18),
    "lift": P(lean=2, head=-8, sf=105, ef=30, sb=-5, eb=20),              # hold the lantern up
    "look_up": P(lean=-8, head=-26, sf=25, ef=25, sb=-25, eb=20, hf=14, kf=30, hb=-6, kb=22),
    "float": P(lean=8, sf=45, ef=55, sb=-50, eb=30, hf=28, kf=55, hb=-4, kb=40),
    "sink": P(lean=-22, head=20, sf=120, ef=25, sb=150, eb=20, hf=45, kf=40, hb=20, kb=55),
    "limp": P(lean=34, head=38, sf=18, ef=10, sb=-8, eb=8, hf=6, kf=22, hb=-22, kb=30),
    "push_up": P(lean=4, head=-20, sf=158, ef=18, sb=140, eb=30, hf=18, kf=40, hb=-14, kb=30),
    "tumble": P(lean=-45, head=10, sf=140, ef=30, sb=110, eb=45, hf=70, kf=60, hb=10, kb=80),
    "crawl": P(lean=78, head=-42, sf=48, ef=28, sb=28, eb=30, hf=12, kf=104, hb=-28, kb=62),
    "kneel": P(lean=16, head=4, sf=32, ef=40, sb=8, eb=30, hf=78, kf=104, hb=-6, kb=96),
    "kneel_look": P(lean=44, head=18, sf=34, ef=12, sb=22, eb=12, hf=80, kf=112, hb=-8, kb=98),
    "reach_down": P(lean=62, head=6, sf=42, ef=4, sb=-28, eb=40, hf=78, kf=116, hb=-14, kb=92),
    "haul": P(lean=-20, head=10, sf=55, ef=45, sb=40, eb=50, hf=62, kf=62, hb=-4, kb=74),
    "sit": P(lean=-14, head=12, sf=-30, ef=-8, sb=-44, eb=-6, hf=84, kf=36, hb=72, kb=62),
    "lie": P(lean=-88, head=4, sf=-72, ef=14, sb=-60, eb=20, hf=92, kf=12, hb=84, kb=4),
    "dive": P(lean=152, head=-25, sf=14, ef=6, sb=-34, eb=30, hf=196, kf=24, hb=168, kb=34),
    "prone": P(lean=86, head=-20, sf=118, ef=16, sb=96, eb=20, hf=-86, kf=6, hb=-78, kb=18),
}


def cycle(name: str, t: float, beat: float) -> dict:
    """Looping motion. `beat` is beats since the cut, so footfalls and punches land on the music."""
    if name == "run":
        a = beat * math.pi * 2            # two strides per beat
        s, c = math.sin(a), math.cos(a)
        return P(lean=20, head=-10, sf=-55 * s + 10, ef=82, sb=55 * s + 10, eb=82, hf=46 * s + 8,
                 kf=18 + 80 * max(0, c), hb=-46 * s + 8, kb=18 + 80 * max(0, -c), bob=-18 * abs(c))
    if name == "swim":
        a = beat * math.pi
        s = math.sin(a)
        return P(lean=74, head=-48, sf=122 + 16 * s, ef=12 - 8 * s, sb=62 - 46 * s, eb=38 + 24 * s,
                 hf=-72 + 17 * math.sin(a * 2), kf=18 + 16 * max(0, -math.sin(a * 2)),
                 hb=-72 - 17 * math.sin(a * 2), kb=18 + 16 * max(0, math.sin(a * 2)), bob=8 * math.sin(a))
    if name == "tread":
        a = t * 3.4
        s = math.sin(a)
        return P(lean=6 + 3 * s, head=-6, sf=58 + 14 * s, ef=52, sb=-58 - 14 * s, eb=28,
                 hf=30 + 22 * s, kf=50 + 18 * math.cos(a), hb=-6 - 22 * s, kb=50 - 18 * math.cos(a), bob=9 * math.sin(a))
    if name == "punch":                   # impact exactly on each beat: wind up, snap, recoil
        ph = beat % 1.0
        if ph < .16:       k = 1.0                                   # held at contact
        elif ph < .62:     k = 1.0 - g.ease_io((ph - .16) / .46)     # recoil / wind up
        else:              k = g.ease_in((ph - .62) / .38)           # snap back in
        arm_s, arm_e = g.lerp(18, 158, k), g.lerp(128, 4, k)
        return P(lean=g.lerp(-20, 16, k), head=g.lerp(-14, -26, k), sf=arm_s, ef=arm_e, sb=g.lerp(80, -34, k), eb=70,
                 hf=g.lerp(52, 6, k), kf=g.lerp(84, 24, k), hb=g.lerp(-6, -28, k), kb=44, bob=g.lerp(16, -14, k))
    if name == "drag":                    # crawling out: arms reach in turn, the body heaves
        a = beat * math.pi
        s = math.sin(a)
        return P(lean=74 + 6 * s, head=-40 + 8 * s, sf=62 + 40 * s, ef=30 - 14 * s, sb=50 - 40 * s, eb=30 + 14 * s,
                 hf=14 + 20 * s, kf=98 - 14 * s, hb=-24 - 18 * s, kb=56 + 14 * s, bob=10 * abs(math.cos(a)))
    if name == "shiver":
        j = 3 * math.sin(t * 38)
        return P(lean=26 + j * .4, head=14, sf=42 + j, ef=118, sb=30 - j, eb=120, hf=80, kf=108, hb=-6, kb=96)
    if name == "breathe":                 # lying on the back, chest rising
        s = math.sin(t * 3.2)
        p = dict(POSES["lie"])
        p.update(head=4 + 7 * s, sf=-72 + 5 * s, bob=-3 * s)
        return p
    raise ValueError(f"unknown cycle: {name}")


def pose_of(name: str, t: float, beat: float) -> dict:
    return dict(POSES[name]) if name in POSES else cycle(name, t, beat)


def blend(a: dict, b: dict, k: float) -> dict:
    return {key: g.lerp(a[key], b[key], k) for key in a}


def _vec(deg, facing):
    r = math.radians(deg)
    return facing * math.sin(r), math.cos(r)


def skeleton(x, y, pose, scale=1.0, facing=1, roll=0.0) -> dict:
    """Joint positions from the hip. `roll` rotates the whole body about the hip."""
    s = scale
    hip = (x, y + pose["bob"] * s)

    def along(o, deg, length):
        vx, vy = _vec(deg + roll, facing)
        return o[0] + vx * length * s, o[1] + vy * length * s

    lean = pose["lean"]
    neck = along(hip, 180 - lean, TORSO)
    sh = along(hip, 180 - lean, TORSO * .88)
    head = along(neck, 180 - lean - pose["head"], HEAD * .92)
    j = {"hip": hip, "neck": neck, "shoulder": sh, "head": head}
    for side, sa, ea, ha, ka in (("f", "sf", "ef", "hf", "kf"), ("b", "sb", "eb", "hb", "kb")):
        j["elbow_" + side] = along(sh, pose[sa], UPPER)
        j["hand_" + side] = along(j["elbow_" + side], pose[sa] + pose[ea], FORE)
        j["knee_" + side] = along(hip, pose[ha], THIGH)
        j["foot_" + side] = along(j["knee_" + side], pose[ha] - pose[ka], SHIN)
    return j


def ik(j: dict, side: str, target, scale: float, facing: int, weight: float = 1.0) -> None:
    """Two-bone IK so a hand really touches what it grabs or hits."""
    sx, sy = j["shoulder"]
    hx, hy = j["hand_" + side]
    tx, ty = g.lerp(hx, target[0], weight), g.lerp(hy, target[1], weight)
    l1, l2 = UPPER * scale, FORE * scale
    d = max(abs(l1 - l2) + 1e-3, min(l1 + l2 - 1e-3, math.hypot(tx - sx, ty - sy)))
    base = math.atan2(ty - sy, tx - sx)
    bend = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    ang = base + bend * facing                  # elbow hangs below / behind
    ex, ey = sx + l1 * math.cos(ang), sy + l1 * math.sin(ang)
    a2 = math.atan2(sy + d * math.sin(base) - ey, sx + d * math.cos(base) - ex)
    j["elbow_" + side] = (ex, ey)
    j["hand_" + side] = (ex + l2 * math.cos(a2), ey + l2 * math.sin(a2))


# ---------- drawing ----------
def capsule(a, b, r0, r1) -> skia.Path:
    """Tapered limb: the convex hull of two circles."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy)
    path = skia.Path()
    if d <= abs(r0 - r1) + 1e-3:
        path.addCircle(a[0], a[1], max(r0, r1))
        return path
    ang = math.degrees(math.atan2(dy, dx))
    off = math.degrees(math.acos((r0 - r1) / d))
    path.arcTo(skia.Rect(a[0] - r0, a[1] - r0, a[0] + r0, a[1] + r0), ang + off, 360 - 2 * off, True)
    path.arcTo(skia.Rect(b[0] - r1, b[1] - r1, b[0] + r1, b[1] + r1), ang - off, 2 * off, False)
    path.close()
    return path


def mix_hex(a: str, b: str, k: float) -> str:
    pa, pb = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(g.lerp(x, y, g.clamp(k))):02X}" for x, y in zip(pa, pb))


def _part(c, path, base, shade, s, alpha, light=(7, -9)):
    """Ink outline, shadow tone, then the lit tone offset toward the light (cel shading)."""
    c.drawPath(path, g.paint(INK, alpha, Style=skia.Paint.kStroke_Style, StrokeWidth=11 * s, StrokeJoin=skia.Paint.kRound_Join))
    c.drawPath(path, g.paint(shade, alpha))
    c.save()
    c.clipPath(path, True)
    c.translate(light[0] * s, light[1] * s)
    c.drawPath(path, g.paint(base, alpha))
    c.restore()


def scarf(c, anchor, drift, t, s, color, alpha, seed=0):
    """Secondary motion: a ribbon that trails behind the movement and ripples."""
    pts = [anchor]
    dx, dy = drift
    n = math.hypot(dx, dy) or 1
    dx, dy = dx / n, dy / n
    x, y = anchor
    for i in range(1, 9):
        wave = math.sin(t * 7.5 - i * .85 + seed) * (3 + i * 1.7)
        x += (dx * 17 - dy * wave * .5) * s
        y += (dy * 17 + dx * wave * .5) * s
        pts.append((x, y))
    for i in range(len(pts) - 1):
        path = capsule(pts[i], pts[i + 1], (13 - i * .9) * s, (12 - i * .9) * s)
        c.drawPath(path, g.paint(INK, alpha, Style=skia.Paint.kStroke_Style, StrokeWidth=7 * s))
    for i in range(len(pts) - 1):
        c.drawPath(capsule(pts[i], pts[i + 1], (13 - i * .9) * s, (12 - i * .9) * s), g.paint(color, alpha))


def draw(c, j, who, t, *, scale=1.0, facing=1, tint=("#000000", 0.0), alpha=1.0, mood="", drift=(-1, .15), beat=0.0, roll=0.0):
    look = LOOKS[who]
    s = scale

    def col(hex_, extra=0.0):
        return mix_hex(hex_, tint[0], tint[1] + extra)

    body, shade, gear = col(look["body"]), col(look["shade"]), col(look["gear"])
    far, far_shade = col(look["body"], .22), col(look["shade"], .22)

    def limb(a, b, d, r0, r1, r2, base, sh):
        _part(c, capsule(a, b, r0 * s, r1 * s), base, sh, s, alpha)
        _part(c, capsule(b, d, r1 * s, r2 * s), base, sh, s, alpha)

    def boot(side, base):
        knee, foot = j["knee_" + side], j["foot_" + side]
        dx, dy = foot[0] - knee[0], foot[1] - knee[1]
        n = math.hypot(dx, dy) or 1
        toe = (foot[0] + facing * dy / n * 24 * s, foot[1] - facing * dx / n * 24 * s)
        _part(c, capsule(foot, toe, 15 * s, 12 * s), base, base, s, alpha)

    # far side first
    limb(j["shoulder"], j["elbow_b"], j["hand_b"], 17, 13.5, 11, far, far_shade)
    limb(j["hip"], j["knee_b"], j["foot_b"], 21, 16, 12, far, far_shade)
    boot("b", col(look["gear"], .28))
    # torso: coat wider at the chest than the waist
    _part(c, capsule(j["hip"], j["shoulder"], 27 * s, 37 * s), body, shade, s, alpha)
    belt = (g.lerp(j["hip"][0], j["shoulder"][0], .16), g.lerp(j["hip"][1], j["shoulder"][1], .16))
    _part(c, capsule(j["hip"], belt, 27 * s, 28 * s), gear, col(look["gear"], .2), s, alpha)
    limb(j["hip"], j["knee_f"], j["foot_f"], 22, 17, 12, body, shade)
    boot("f", gear)
    # head
    hx, hy = j["head"]
    head = skia.Path()
    head.addCircle(hx, hy, HEAD * s)
    _part(c, head, body, shade, s, alpha, (9, -11))
    nx, ny = j["neck"]
    ux, uy = hx - nx, hy - ny
    n = math.hypot(ux, uy) or 1
    ang = math.degrees(math.atan2(ux / n, -uy / n))         # head tilt, clockwise from upright
    c.save()
    c.translate(hx, hy)
    c.rotate(ang)
    c.scale(facing * s, s)
    cap = skia.Path()                                        # knitted cap
    cap.arcTo(skia.Rect(-HEAD, -HEAD, HEAD, HEAD), 180, 180, True)
    cap.quadTo(0, 16 if who == "rage" else -2, -HEAD, 0)
    cap.close()
    _part(c, cap, gear, col(look["gear"], .25), 1.0, alpha, (5, -6))
    if who == "calm":
        c.drawCircle(-4, -HEAD - 7, 13, g.paint(col(look["scarf"]), alpha))
    ink = g.paint(INK, alpha, Style=skia.Paint.kStroke_Style, StrokeWidth=7, StrokeCap=skia.Paint.kRound_Cap)
    closed = mood in ("out", "closed") or (mood == "" and (t * 1.0 + (0 if who == "calm" else 1.7)) % 3.1 < .11)
    for ex in (8, 33):
        if closed:
            c.drawLine(ex - 6, 14, ex + 6, 14, ink)
        else:
            c.drawOval(skia.Rect(ex - 5, 6, ex + 5, 22 if mood != "shock" else 26), g.paint(INK, alpha))
            c.drawCircle(ex + 1.5, 10, 2.2, g.paint("#FFFFFF", alpha))
    if who == "rage" or mood == "angry":                     # brows carry the emotion
        c.drawLine(-2, -3, 17, 6, ink)
        c.drawLine(44, -3, 25, 6, ink)
    elif mood in ("worried", "shock"):
        c.drawLine(-1, 1, 15, -6, ink)
        c.drawLine(43, 1, 27, -6, ink)
    if mood in ("angry", "shock"):
        c.drawOval(skia.Rect(12, 27, 30, 42), g.paint(INK, alpha))
    c.restore()
    # scarf sits over the shoulders, near arm over the scarf
    scarf(c, j["neck"], drift, t, s, col(look["scarf"]), alpha, 0 if who == "calm" else 2.4)
    _part(c, capsule(j["neck"], (g.lerp(nx, hx, .14), g.lerp(ny, hy, .14)), 21 * s, 21 * s), col(look["scarf"]), col(look["scarf"], .2), s, alpha)
    limb(j["shoulder"], j["elbow_f"], j["hand_f"], 19, 15, 12, body, shade)
    for side, base in (("f", gear),):
        glove = skia.Path()
        glove.addCircle(*j["hand_" + side], 16 * s)
        _part(c, glove, base, col(look["gear"], .25), s, alpha, (4, -5))


def lantern(c, hand, s, t, power=1.0, swing=0.0):
    """Calm's lantern: the warm light the whole story hangs on."""
    x, y = hand
    c.save()
    c.translate(x, y)
    c.rotate(swing)
    c.scale(s, s)
    ink = g.paint(INK, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=9)
    c.drawLine(0, 0, 0, 24, ink)
    box = skia.RRect.MakeRectXY(skia.Rect(-23, 22, 23, 80), 14, 14)
    c.drawRRect(box, ink)
    c.drawRRect(box, g.paint(mix_hex("#4A3A28", "#FFCF6B", power)))
    c.drawOval(skia.Rect(-10, 34, 10, 68), g.paint("#FFF8DC", power))
    for yy in (22, 80):
        c.drawRoundRect(skia.Rect(-27, yy - 7, 27, yy + 7), 6, 6, g.paint("#27313F"))
    c.restore()
    flick = 1 + .05 * math.sin(t * 23) + .03 * math.sin(t * 41)
    g.glow(c, x, y + 50 * s, 340 * s * flick, "#FFB449", .55 * power)
    g.glow(c, x, y + 50 * s, 110 * s * flick, "#FFF0C4", .75 * power)
