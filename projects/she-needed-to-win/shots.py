"""SHE NEEDED TO WIN - hand-directed shots. Original story and drawings.

A father sells his only coat ($60) to buy his daughter running shoes. She wins the $60 prize and buys it back.
"""
from __future__ import annotations
import math
from contextlib import contextmanager
from dataclasses import replace

import skia

from engine import gfx as g
from engine import sets as S
from engine.cast import (DAD, DAD_IN_COAT, GIRL, GIRL_RACE, INK, Figure, coat_item, gait, mix, part, poly,
                         capsule, shade, stand)

W, H = g.W, g.H
RACER = GIRL_RACE
HOME_GIRL = replace(GIRL, shoes="#F0323C", sole="#FFFFFF")
RIVALS = [replace(GIRL_RACE, style="short", hair="#1B1410", skin="#8D5A3B", top="#5E9E6E", bib="3", shoes="#2F62C9"),
          replace(GIRL_RACE, hair="#C98A3A", skin="#F0C29C", top="#7A5BA8", bib="5", shoes="#222833"),
          replace(GIRL_RACE, style="short", hair="#6B3A1E", skin="#C98D63", top="#D96C3D", bib="2", shoes="#F2F2F2", sole="#999999")]
GS = .80                                       # pixel scale of the figures in a wide shot


# ------------------------------------------------------------------ helpers
@contextmanager
def view(c, zoom=1.0, fx=W / 2, fy=H / 2, sx=W / 2, sy=H / 2, rot=0.0):
    """Camera: world point (fx, fy) is shown at screen point (sx, sy)."""
    c.save(); c.translate(sx, sy); c.rotate(rot); c.scale(zoom, zoom); c.translate(-fx, -fy)
    try:
        yield
    finally:
        c.restore()


def cam(c, keys, t, rot=0.0):
    """Camera from keyframes [(time, zoom, fx, fy)], eased between keys and never leaving the set."""
    z, fx, fy = track(keys, t)
    fx = g.clamp(fx, W / 2 / z, W - W / 2 / z) if z >= 1 else W / 2
    fy = g.clamp(fy, H / 2 / z, H - H / 2 / z) if z >= 1 else H / 2
    return view(c, z, fx, fy, rot=rot)


def track(keys, t):
    if t <= keys[0][0]:
        return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            k = g.ease_io((t - a[0]) / max(1e-6, b[0] - a[0]))
            return tuple(g.lerp(x, y, k) for x, y in zip(a[1:], b[1:]))
    return keys[-1][1:]


def poses(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if t <= tb:
            return mix(a, b, g.ease_io((t - ta) / max(1e-6, tb - ta)))
    return keys[-1][1]


def P(look, **kw):
    p = stand(look)
    p.update(kw)
    return p


def u(t, a, b):
    return g.clamp((t - a) / (b - a))


def breathe(pose, t, amp=5.0):
    pose = dict(pose)
    pose["hip"] = (pose["hip"][0], pose["hip"][1] + math.sin(t * 3.1) * amp)
    return pose


def shiver(pose, t, k=1.0):
    pose = dict(pose)
    j = math.sin(t * 61) * 4.5 * k
    pose["hip"] = (pose["hip"][0] + j, pose["hip"][1])
    pose["head"] = pose["head"] + j * .5
    return pose


def puff(c, x, y, t, period=1.2, d=1, s=1.0):
    """Cold breath."""
    k = (t % period) / period
    if k < .75:
        for i in range(3):
            c.drawCircle(x + d * (30 + 110 * k + i * 26) * s, y - 40 * k * s - i * 9, (16 + 34 * k - i * 3) * s,
                         g.paint("#FFFFFF", .42 * (1 - k / .75), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)))


def cold_dad(look=DAD, walking=None):
    """Arms wrapped round himself."""
    base = walking or stand(look)
    p = dict(base)
    p.update(hand_n=(62.0, 118.0), hand_f=(96.0, 70.0), elbow_n=1.0, elbow_f=1.0, lean=base["lean"] + 9, head=9.0)
    return p


def draw_child(c, x, y, pose, look=RACER, s=GS, emo="determined", t=0.0, f=1, **kw):
    return Figure(look, pose, f).draw(c, x, y, s, emo, t, **kw)


def place_board(c, label, rank_t, t, y=330):
    """Big race position, the retention hook of the race."""
    k = g.ease_back(min(1.0, rank_t / .25))
    gold = label == "1ST"
    c.save(); c.translate(W / 2, y); c.scale(1.5 - .5 * k, 1.5 - .5 * k)
    S.word(c, label, 0, 70, 230 if gold else 190, "#FFD23F" if gold else "#FFFFFF", stroke="#140A1E", stroke_w=34,
           shadow=.5, check=True)
    c.restore()


def speed(c, t, a=.55, seed=2):
    import random
    r = random.Random(seed)
    for i in range(22):
        y = r.uniform(380, 1800)
        x = (r.uniform(0, 2400) - t * r.uniform(2600, 4200)) % 2400 - 600
        c.drawLine(x, y, x + r.uniform(120, 360), y, g.paint("#FFFFFF", a * r.uniform(.25, .7), StrokeWidth=r.uniform(3, 8),
                                                            StrokeCap=skia.Paint.kRound_Cap))


def money(c, x, y, s=1.0, rot=-8):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    for i in (2, 1, 0):
        c.save(); c.translate(i * 9, -i * 11); c.rotate(i * 5)
        S.rrect(c, -86, -44, 86, 44, 8, "#7FCB8A", ink=8)
        c.drawCircle(0, 0, 30, g.paint("#4E9A62"))
        c.restore()
    S.word(c, "$60", 0, 20, 58, "#FFFFFF", stroke="#1D4A2A", stroke_w=8)
    c.restore()


def shoebox(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    part(c, poly([(-100, -55), (100, -55), (94, 55), (-94, 55)]), "#D9434C", ink=10)
    part(c, poly([(-112, -84), (112, -84), (108, -46), (-108, -46)]), "#F0626A", ink=10, shadow=0)
    S.rect(c, -40, -20, 40, 26, "#FFF3D0")
    c.restore()


# ------------------------------------------------------------------ 1  cold open: the race
def hook(c, s):
    t, b = s.t, s.beat
    dist = t * 760
    keys = [(0.0, 2.05, 600, 1110), (.55, 2.0, 600, 1110), (1.5, 1.04, 540, 960), (3.5, 1.14, 540, 1080),
            (4.1, 1.55, 560, 1300), (4.8, 3.3, 560, 1500)]
    shake = 5 * s.pulse
    if 2.4 <= t < 3.0:
        keys = [(2.4, 2.35, 575, 1150), (3.0, 2.6, 575, 1130)]
    with cam(c, keys, t, rot=math.sin(t * 2.2) * .7):
        S.city(c, dist, t)
        S.banner(c, 1560 - dist * .7 * .62, 740, ["1ST PRIZE", "$60"], w=480)
        for i, (lk, x0, v, sc) in enumerate([(RIVALS[0], 880, -18, .70), (RIVALS[1], 60, 34, .72), (RIVALS[2], 330, -6, .66)]):
            draw_child(c, x0 + v * t, 1478, gait(lk, b + .23 * i + .2), lk, sc, "neutral", t)
        g.overlay(c, "#120C30", .16)
        draw_child(c, 548 + math.sin(t * 2) * 18, 1590 + shake, gait(RACER, b), RACER, .90, "determined", t, rim="#FFB86B")
    speed(c, t, .28)
    if t < 3.5 and not 2.4 <= t < 3.0:
        S.caption(c, ["SHE HAS", "*TO WIN."], 340, size=176)
    g.vignette(c, .5)


# ------------------------------------------------------------------ 2  the shoes in the window
def window(c, s):
    t = s.t
    keys = [(0, 2.45, 540, 1120), (.45, 2.3, 540, 1120), (1.15, 1.06, 540, 1000), (1.75, 1.14, 560, 1060),
            (2.05, 1.9, 700, 1140), (2.4, 2.0, 700, 1140)]
    with cam(c, keys, t):
        S.sport_shop(c, t)
        reach = P(GIRL, hand_n=(150.0, -20.0), hand_f=(150.0, 30.0), lean=9.0, head=-4.0)
        draw_child(c, 250, 1600, breathe(reach, t), GIRL, .86, "awe", t)
        k = u(t, .5, 1.45)
        x = g.lerp(1160, 800, g.ease_out(k))
        walk = gait(DAD_IN_COAT, t / 1.0, "walk")
        look_down = P(DAD_IN_COAT, lean=8.0, head=14.0, hand_n=(130.0, 150.0), hand_f=(90.0, 190.0))
        pose = mix(walk, look_down, u(t, 1.3, 1.75))
        dad = Figure(DAD_IN_COAT, pose, -1).draw(c, x, 1610, GS, "sad" if t > 1.55 else "neutral", t)
        if t > 1.7:                     # three coins: all he has
            hx, hy = dad.world(dad.arms["n"][2], x, 1610, GS)
            for i, (dx, dy) in enumerate(((-26, -30), (8, -38), (30, -24))):
                c.drawCircle(hx + dx, hy + dy, 17, g.paint(INK)); c.drawCircle(hx + dx, hy + dy, 13, g.paint("#E9B949"))
    g.vignette(c, .55)


# ------------------------------------------------------------------ 3  he sells the coat
def pawn(c, s):
    t = s.t
    keys = [(0, 1.04, 540, 1000), (1.1, 1.3, 620, 1180), (2.0, 1.22, 590, 1120), (2.75, 1.36, 540, 900),
            (3.25, 1.36, 540, 900), (3.9, 1.5, 730, 1220), (4.2, 1.55, 730, 1220)]
    with cam(c, keys, t):
        S.pawn_shop(c, t, coat=t >= 2.55)
        x = g.lerp(1100, 800, g.ease_out(u(t, 0, .9)))
        coat_on = t < 1.45
        look = DAD_IN_COAT if coat_on else DAD
        idle = P(DAD, lean=4.0, head=-6.0)
        pull = P(DAD, hand_n=(-90.0, -60.0), hand_f=(70.0, 40.0), lean=-5.0, head=-8.0, elbow_n=-1.0)
        offer = P(DAD, hand_n=(230.0, 40.0), hand_f=(200.0, 80.0), lean=10.0, head=2.0)
        walk = gait(DAD, t / 1.0, "walk")
        pose = poses([(0, walk), (.75, walk), (1.0, idle), (1.4, pull), (1.75, offer), (2.15, offer),
                      (2.9, idle), (3.2, cold_dad())], t)
        if t > 3.2:
            pose = shiver(cold_dad(), t)
        emo = "cold" if t > 3.3 else ("warm" if 2.75 < t <= 3.3 else "sad")
        dad = Figure(look, pose, -1).draw(c, x, 1610, GS, emo, t)
        if not coat_on and t < 2.55:                        # the coat travels from his hands into the window
            hx, hy = dad.world(dad.arms["n"][2], x, 1610, GS)
            k = g.ease_io(u(t, 1.95, 2.55))
            coat_item(c, g.lerp(hx - 20, 540, k), g.lerp(hy - 80, 690, k), g.lerp(.82, 1.18, k),
                      sway=g.lerp(-14, 0, k), hanger=k > .5)
        if 2.55 <= t < 2.85:
            g.glow(c, 540, 900, 420, "#FFE7A8", .8 * (1 - u(t, 2.55, 2.85)))
        if t > 3.3:
            puff(c, x - 110, 960, t, 1.0, -1)
    g.vignette(c, .55)


# ------------------------------------------------------------------ 4  the shoes leave the window
def buy(c, s):
    t = s.t
    with cam(c, [(0, 1.3, 520, 1150), (1.8, 1.12, 560, 1130)], t):
        S.sport_shop(c, t, sold=True, shoes=False)
        x = 190 + t * 330
        walk = gait(DAD, t / .9, "walk")
        walk.update(hand_n=(130.0, 130.0), hand_f=(150.0, 140.0), lean=12.0, head=6.0)
        dad = Figure(DAD, shiver(walk, t, .7), 1).draw(c, x, 1620, .84, "soft", t)
        hx, hy = dad.world(dad.arms["n"][2], x, 1620, .84)
        shoebox(c, hx + 40, hy - 36, .95)
        puff(c, x + 110, 950, t, .9, 1)
    g.vignette(c, .55)


# ------------------------------------------------------------------ 5  "Where's your coat?"
def _stool(c, x, y):
    for dx in (-70, 70):
        c.drawLine(x + dx, y - 150, x + dx * 1.25, y, g.paint("#4A2A1A", 1, StrokeWidth=28, StrokeCap=skia.Paint.kRound_Cap))
    S.rrect(c, x - 120, y - 184, x + 120, y - 136, 16, "#8A5230", ink=10)


def home(c, s):
    t = s.t
    keys = [(0, 1.85, 530, 1350), (.9, 1.72, 540, 1330), (1.7, 1.22, 540, 1220), (3.3, 1.32, 540, 1200),
            (3.9, 1.6, 690, 1170), (4.55, 1.6, 690, 1170), (4.8, 2.3, 690, 1110), (5.4, 2.45, 690, 1110)]
    with cam(c, keys, t):
        S.home(c, t)
        gx, gy = 300, 1620
        _stool(c, gx - 14, gy)
        sit = P(HOME_GIRL, hip=(0.0, -200.0), lean=2.0, foot_n=(215.0, -42.0), foot_f=(150.0, -34.0), toe_n=-10.0,
                hand_n=(78.0, 165.0), hand_f=(95.0, 150.0), head=10.0 if t < 1.8 else -3.0)
        draw_child(c, gx, gy, breathe(sit, t, 3), HOME_GIRL, .88, "sad" if 2.0 < t < 3.6 else "soft", t)
        tie = math.sin(t * 13) * 22 * (1 - u(t, 1.6, 2.0))
        kneel = P(DAD, hip=(0.0, -262.0), lean=30.0, head=2.0, foot_n=(150.0, -30.0), foot_f=(-250.0, -40.0),
                  toe_f=55.0, hand_n=(232.0 + tie, 318.0), hand_f=(212.0 - tie, 335.0))
        up = dict(kneel); up.update(lean=14.0, head=-6.0, hand_n=(120.0, 260.0), hand_f=(100.0, 250.0))
        pose = mix(kneel, up, u(t, 2.3, 2.9))
        if t > 4.6:
            pose = shiver(dict(pose, hand_n=(75.0, 130.0), hand_f=(100.0, 100.0), head=10.0), t, .8)
        emo = "cold" if t > 4.7 else ("warm" if t > 3.55 else "soft")
        Figure(DAD, breathe(pose, t, 3), -1).draw(c, 800, 1630, .86, emo, t)
    if 1.9 < t < 3.45:
        S.bubble(c, ["WHERE'S YOUR", "COAT?"], 390, 640, 420, 800, k=u(t, 1.9, 2.15), size=76)
    if 3.55 < t < 4.6:
        S.bubble(c, ["I DON'T", "GET COLD."], 620, 560, 690, 760, k=u(t, 3.55, 3.8), size=84)
    g.vignette(c, .6)


# ------------------------------------------------------------------ 6  he walks her to practice
def snowwalk(c, s):
    t = s.t
    dist = t * 210
    keys = [(0, 1.0, 540, 960), (2.35, 1.14, 560, 1100), (2.4, 2.05, 720, 1020), (4.8, 2.35, 735, 990)]
    z, fx, fy = track(keys, t)
    with view(c, z, g.clamp(fx, 540 / z, W - 540 / z), g.clamp(fy, 960 / z, H - 960 / z)):
        S.winter(c, dist, t)
        walk = gait(HOME_GIRL, t / 1.2 + .25, "walk")
        walk["head"] = -8.0 if 1.2 < t < 2.4 else 2.0
        draw_child(c, 330, 1625, walk, HOME_GIRL, .80, "happy" if t < 2.4 else "soft", t)
        dw = cold_dad(walking=gait(DAD, t / 1.2, "walk"))
        dad = Figure(DAD, shiver(dw, t, .5 + .8 * u(t, 2.4, 4.0)), 1).draw(c, 700, 1640, .86, "cold", t)
        hx, hy = dad.world(dad.head, 700, 1640, .86)
        puff(c, hx + 90, hy + 40, t, 1.2, 1)
        for i in range(int(26 * u(t, 1.0, 4.8))):     # snow settling on his shoulders and cap
            dx = math.sin(i * 7.3) * 80
            c.drawCircle(hx + dx * .8 - 20, hy - 92 + abs(dx) * .35 + (i % 3) * 4, 6 + i % 3 * 2, g.paint("#FFFFFF", .95))
    g.overlay(c, "#27407A", .10 + .14 * u(t, 2.4, 4.8))
    S.snow(c, t, 46, speed=420, seed=21, wind=260)
    if t > 2.9:
        S.caption(c, ["HE FROZE"], 340, k=u(t, 2.9, 3.3), size=170)
    g.vignette(c, .6)


# ------------------------------------------------------------------ 7  the start line
def start(c, s):
    t = s.t
    crouch = P(RACER, hip=(-30.0, -255.0), lean=52.0, head=-34.0, foot_n=(80.0, -30.0), foot_f=(-175.0, -52.0),
               toe_f=38.0, hand_n=(70.0, 190.0), hand_f=(-55.0, 150.0))
    set_ = dict(crouch, hip=(-10.0, -305.0), lean=60.0)
    pose = mix(crouch, set_, u(t, 1.1, 1.45))
    keys = [(0, 2.35, 560, 1490), (.75, 2.1, 560, 1470), (1.35, 1.35, 540, 1280), (1.8, 1.45, 570, 1250)]
    with cam(c, keys, t):
        S.city(c, 260 + t * 8, t)
        for i, lk in enumerate(RIVALS[:2]):
            draw_child(c, 250 + 650 * i, 1490, dict(crouch), lk, .66, "neutral", t)
        S.rect(c, 0, 1622, W, 1644, "#FFFFFF", .9)
        draw_child(c, 520, 1620, breathe(pose, t, 4), RACER, .90, "determined", t, rim="#FFB86B")
    S.caption(c, ["*SO SHE", "*COULD RUN."], 350, k=u(t, .05, .5), size=166)
    g.vignette(c, .55)


# ------------------------------------------------------------------ 8  the race
def race(c, s):
    t, b = s.t, s.beat
    dist = 500 + t * 1150
    lx = g.lerp(330, 560, g.ease_io(u(t, 0, 4.2)))
    rivals = [(RIVALS[2], 560, 1.05), (RIVALS[1], 790, 2.45), (RIVALS[0], 940, 99.0)]   # (look, x at t=0, pass time)
    keys = [(0, 1.02, 540, 1150), (1.7, 1.12, 540, 1200), (1.75, 2.5, 470, 1500), (2.4, 2.35, 490, 1500),
            
            (2.45, 1.0, 540, 960), (4.2, 1.16, 620, 1200)]
    z, fx, fy = track(keys, t)
    kick = 1 + .022 * s.pulse
    with view(c, z * kick, g.clamp(fx, 540 / z, W - 540 / z), g.clamp(fy, 960 / z, H - 960 / z),
              rot=math.sin(t * 3) * .8):
        S.city(c, dist, t)
        for i, (lk, x0, tp) in enumerate(rivals):
            here = g.lerp(330, 560, g.ease_io(u(min(tp, 4.2), 0, 4.2)))
            x = x0 + (here - x0) * (t / tp) if tp < 9 else x0 - 40 * t
            if t > tp:
                x = here - (t - tp) * 420
            draw_child(c, x, 1500 + 20 * (i % 2), gait(lk, b * 1.02 + .31 * i), lk, .74, "pain" if t > tp else "neutral", t)
        draw_child(c, lx, 1600 + 6 * s.pulse, gait(RACER, b * 1.15), RACER, .90, "determined", t, rim="#FFD27A")
    speed(c, t, .6)
    if 1.75 <= t < 2.45:
        pass
    elif t < 1.05:
        place_board(c, "4TH", t, t)
    elif t < 2.45:
        place_board(c, "3RD", t - 1.05, t)
    else:
        place_board(c, "2ND", t - 2.45, t)
    g.vignette(c, .5)


# ------------------------------------------------------------------ 9  the fall
def _memory(c, x, y, r, t):
    """What she sees on the ground: her dad in the snow."""
    k = g.ease_back(u(t, 0, .3))
    c.save(); c.translate(x, y); c.scale(k, k)
    c.drawCircle(0, 0, r + 16, g.paint("#FFFFFF"))
    clip = skia.Path(); clip.addCircle(0, 0, r)
    c.clipPath(clip, True)
    with view(c, 1.5 * r / 340, 705, 800, sx=0, sy=0):
        S.winter(c, 120 + t * 40, t)
        dad = Figure(DAD, shiver(cold_dad(), t), 1)
        dad.draw(c, 680, 1420, .86, "warm" if t > .75 else "cold", t)
        puff(c, 800, 760, t, 1.0, 1)
    c.restore()


def fall(c, s):
    t = s.t
    slow = t * .42
    stumble = P(RACER, hip=(40.0, -285.0), lean=42.0, head=-10.0, foot_n=(-40.0, -90.0), foot_f=(-200.0, -120.0),
                toe_f=40.0, hand_n=(170.0, 50.0), hand_f=(140.0, -20.0))
    down = P(RACER, hip=(-30.0, -88.0), lean=83.0, head=-48.0, foot_n=(-330.0, -34.0), foot_f=(-290.0, -70.0),
             toe_n=62.0, toe_f=50.0, hand_n=(130.0, 70.0), hand_f=(165.0, 50.0), elbow_n=1.0)
    push = P(RACER, hip=(-40.0, -170.0), lean=58.0, head=-36.0, foot_n=(60.0, -30.0), foot_f=(-230.0, -40.0),
             toe_f=60.0, hand_n=(70.0, 190.0), hand_f=(100.0, 175.0))
    rise = P(RACER, hip=(0.0, -330.0), lean=28.0, head=-14.0, foot_n=(90.0, -30.0), foot_f=(-140.0, -50.0), toe_f=35.0,
             hand_n=(-90.0, 90.0), hand_f=(130.0, 60.0))
    pose = poses([(0, gait(RACER, .1)), (.28, stumble), (.6, down), (2.35, down), (2.85, push), (3.6, rise)], t)
    pose = breathe(pose, t * 1.6, 4)
    emo = "surprised" if t < .55 else ("pain" if t < 1.45 else ("sad" if t < 2.3 else "determined"))
    keys = [(0, 1.05, 540, 1200), (.6, 1.2, 540, 1330), (2.2, 1.5, 620, 1340), (3.0, 1.3, 590, 1320), (3.6, 1.95, 640, 1280)]
    hit = max(0.0, 1 - abs(t - .66) / .16)
    with cam(c, keys, t, rot=hit * 2.5 * math.sin(t * 90)):
        S.city(c, 5300 + min(t, .6) * 900 + max(0, t - .6) * 25, slow)
        for i, lk in enumerate((RIVALS[2], RIVALS[0])):
            x = -260 + (t - .5 - i * .55) * 560
            draw_child(c, x, 1470, gait(lk, slow * 1.7 + i * .4), lk, .70, "determined", t, shadow=.2)
        g.overlay(c, "#0A1440", .38 * u(t, .5, 1.0) * (1 - u(t, 2.5, 3.2)))
        draw_child(c, 540, 1600 + hit * 18, pose, RACER, .92, emo, t, rim="#9FB8FF" if t < 2.4 else "#FF9A4A")
        if .55 < t < 1.3:                              # dust on impact
            k = u(t, .55, 1.3)
            for i in range(9):
                c.drawCircle(560 + (i - 4) * 70 * (.6 + k), 1595 - abs(math.sin(i * 2.1)) * 60 * k, 18 + 34 * k,
                             g.paint("#C9BFD8", .5 * (1 - k), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8)))
    if 1.3 < t < 2.75:
        _memory(c, 540, 600, 340, t - 1.3)
    if t > .9 and not 1.3 < t < 2.75 and t < 3.0:
        place_board(c, "4TH", t - .9, t)
    if t > 3.0:
        S.caption(c, ["*GET UP."], 350, k=u(t, 3.0, 3.25), size=210)
    g.vignette(c, .65)


# ------------------------------------------------------------------ 10  the sprint and the tape
def sprint(c, s):
    t, b = s.t, s.beat
    cross = 2.35
    dist = 6000 + min(t, cross) * 1500 + max(0, t - cross) * 260
    fx_ = g.lerp(250, 600, g.ease_io(u(t, 0, cross)))
    arch_x = 640 + (cross - t) * 1500 * .7 if t < cross else 640 - (t - cross) * 180
    keys = [(0, 1.15, 500, 1220), (1.5, 1.06, 560, 1150), (cross, 1.22, 590, 1180), (3.6, 1.38, 600, 1150)]
    with cam(c, keys, t, rot=math.sin(t * 4) * (.9 if t < cross else .2)):
        S.city(c, dist, t)
        S.arch(c, arch_x)
        for i, (lk, x0, tp) in enumerate([(RIVALS[1], 560, .7), (RIVALS[0], 800, 1.75)]):
            here = g.lerp(250, 600, g.ease_io(u(tp, 0, cross)))
            x = x0 + (here - x0) * (t / tp) if t < tp else here - (t - tp) * 520
            if t > cross:
                x += (t - cross) * 300
            draw_child(c, x, 1490, gait(lk, b * 1.1 + .4 * i), lk, .72, "surprised" if t > tp else "determined", t)
        run = gait(RACER, b * 1.3)
        cheer = P(RACER, hand_n=(95.0, -185.0), hand_f=(-85.0, -175.0), lean=-7.0, head=-14.0, elbow_n=-1.0,
                  foot_n=(110.0, -30.0), foot_f=(-120.0, -46.0), toe_f=30.0)
        k = u(t, cross, cross + .35)
        hop = math.sin(u(t, cross + .1, cross + .8) * math.pi) * 90
        if t < cross:
            S.rect(c, arch_x - 440, 1218, arch_x - 8, 1244, "#FFFFFF")
            S.rect(c, arch_x - 8, 1218, arch_x + 440, 1244, "#FFFFFF")
        draw_child(c, fx_, 1600 - hop, mix(run, cheer, k), RACER, .92, "happy" if t > cross else "pain" if t > 1.2 else "determined",
                   t, rim="#FFD27A")
        if t >= cross:                                  # broken tape flying off her chest
            d = t - cross
            for side in (-1, 1):
                p = skia.Path(); p.moveTo(fx_ + side * (60 + d * 500), 1230 + d * d * 380)
                p.quadTo(fx_ + side * (260 + d * 420), 1160 + math.sin(t * 20) * 40 + d * 330, fx_ + side * (470 + d * 260), 1240 + d * 520)
                c.drawPath(p, g.paint("#FFFFFF", 1 - u(d, .6, 1.1), Style=skia.Paint.kStroke_Style, StrokeWidth=24))
    if t < cross:
        speed(c, t, .65, seed=8)
        place_board(c, "3RD" if t < .7 else ("2ND" if t < 1.75 else "1ST"), t if t < .7 else (t - .7 if t < 1.75 else t - 1.75), t)
    else:
        S.confetti(c, t - cross + .55, fall=1300)
        place_board(c, "1ST", t - cross, t, y=470)
        g.overlay(c, "#FFF6E0", .8 * (1 - u(t, cross, cross + .25)))
    g.vignette(c, .45)


# ------------------------------------------------------------------ 11  she buys it back
def buyback(c, s):
    t = s.t
    taken = t > .85
    with cam(c, [(0, 1.25, 540, 1050), (.8, 1.5, 520, 1100), (1.8, 1.3, 520, 1130)], t):
        S.pawn_shop(c, t, coat=not taken)
        offer = P(HOME_GIRL, hand_n=(130.0, -30.0), hand_f=(40.0, 170.0), lean=7.0, head=-16.0)
        hug = P(HOME_GIRL, hand_n=(112.0, 60.0), hand_f=(150.0, 40.0), head=4.0)
        pose = mix(offer, hug, u(t, .7, 1.1))
        x, y = 300, 1620
        if taken:
            k = g.ease_io(u(t, .85, 1.35))
            coat_item(c, g.lerp(540, x + 110, k), g.lerp(690, 1190, k), g.lerp(1.18, .78, k), sway=g.lerp(0, -10, k),
                      tag="$60", hanger=k < .4, t=t)
            g.glow(c, 540, 900, 380, "#FFE7A8", .7 * (1 - u(t, .85, 1.3)))
        girl = draw_child(c, x, y, breathe(pose, t, 3), HOME_GIRL, .92, "happy", t)
        hx, hy = girl.world(girl.arms["n"][2], x, y, .92)
        if t < .85:
            money(c, hx + 62 + 80 * u(t, .5, .85), hy - 14, .95)
    g.vignette(c, .55)


# ------------------------------------------------------------------ 12  now you're warm
def warm(c, s):
    t = s.t
    on = t >= 2.0
    keys = [(0, 1.08, 560, 1100), (1.2, 1.2, 560, 1150), (2.0, 1.45, 600, 1240), (2.55, 1.42, 600, 1240),
            (4.0, 1.75, 600, 1250), (4.8, 1.6, 590, 1230)]
    with cam(c, keys, t):
        S.winter(c, 700, t)
        g.overlay(c, "#3A2458", .16)
        if on:
            g.glow(c, 620, 1250, 700, "#FFB066", .5 * u(t, 2.0, 2.8))
        dad_stand = cold_dad()
        kneel = P(DAD, hip=(0.0, -262.0), lean=16.0, head=6.0, foot_n=(150.0, -30.0), foot_f=(-250.0, -40.0),
                  toe_f=55.0, hand_n=(60.0, 210.0), hand_f=(80.0, 180.0))
        embrace = dict(kneel, lean=30.0, head=14.0, hand_n=(232.0, 105.0), hand_f=(215.0, 60.0))
        dpose = poses([(0, dad_stand), (.9, dad_stand), (1.5, kneel), (2.5, kneel), (3.0, embrace)], t)
        if t < 1.3:
            dpose = shiver(dpose, t)
        look = DAD_IN_COAT if on else DAD
        demo = "cold" if t < .9 else ("surprised" if t < 2.0 else "warm")
        girl_x = g.lerp(-60, 385, g.ease_out(u(t, .1, 1.5))) + 40 * u(t, 2.4, 3.0)
        walk = gait(HOME_GIRL, t / .9, "walk")
        walk.update(hand_n=(105.0, -105.0), hand_f=(135.0, -90.0), elbow_n=1.0)
        hold = P(HOME_GIRL, hand_n=(150.0, -90.0), hand_f=(175.0, -70.0), lean=8.0, head=-8.0)
        hugp = P(HOME_GIRL, hand_n=(175.0, -10.0), hand_f=(160.0, 25.0), lean=14.0, head=8.0)
        gpose = poses([(0, walk), (1.25, walk), (1.6, hold), (2.2, hold), (2.9, hugp)], t)
        gemo = "happy" if t < 2.6 else "warm"

        dad = Figure(look, breathe(dpose, t, 3), -1)
        dad.draw(c, 760, 1630, .88, demo, t)
        girl = Figure(HOME_GIRL, breathe(gpose, t, 3), 1).draw(c, girl_x, 1630, .88, gemo, t)
        if not on:
            hx, hy = girl.world(girl.arms["n"][2], girl_x, 1630, .88)
            k = g.ease_io(u(t, 1.55, 2.0))
            sx, sy = dad.world(dad.neck, 760, 1630, .88)
            coat_item(c, g.lerp(hx + 20, sx, k), g.lerp(hy - 80, sy + 40, k) - math.sin(k * math.pi) * 25,
                      .8, sway=g.lerp(-8, 6, k), tag="$60" if k < .2 else None, hanger=False)
        elif t > 2.6:                           # her arm wraps over the coat
            c.save(); c.translate(girl_x, 1630); c.scale(.88, .88); girl._arm(c, "n", False); c.restore()
        if t < 1.2:
            puff(c, 650, 900, t, 1.0, -1)
    S.snow(c, t, 60, speed=200, seed=31)
    if 2.55 < t < 3.85:
        S.caption(c, ["NOW YOU'RE", "*WARM."], 340, k=u(t, 2.55, 3.0), size=168)
    if t >= 3.85:
        S.caption(c, ["WHO WENT COLD", "*FOR YOU?"], 340, k=u(t, 3.85, 4.2), size=124)
    g.vignette(c, .55)


SHOTS = {f.__name__: f for f in (hook, window, pawn, buy, home, snowwalk, start, race, fall, sprint, buyback, warm)}
