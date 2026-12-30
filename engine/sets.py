"""Layered environments for story Shorts. Static layers are painted once, cached and scrolled for parallax."""
from __future__ import annotations
import math
import random
from functools import lru_cache

import skia

from . import gfx as g
from .cast import INK, part, poly, shade

W, H = g.W, g.H
TW = 2160                       # width of a tiling layer


@lru_cache(maxsize=24)
def _layer(fn, w=TW, h=H, args=()):
    s = skia.Surface(w, h)
    c = s.getCanvas(); c.clear(0)
    fn(c, random.Random(11), *args)
    return s.makeImageSnapshot()


def blit(c, img, x=0.0, y=0.0):
    c.drawImage(img, x, y, g.SAMPLING)


def scroll(c, img, offset):
    w = img.width()
    x = -(offset % w)
    while x < W + 300:
        if x + w > -300:
            blit(c, img, x, 0)
        x += w
    blit(c, img, -(offset % w) - w, 0)


def rect(c, x0, y0, x1, y1, color, a=1.0):
    c.drawRect(skia.Rect(x0, y0, x1, y1), g.paint(color, a))


def rrect(c, x0, y0, x1, y1, r, color, a=1.0, ink=0):
    rr = skia.Rect(x0, y0, x1, y1)
    if ink:
        c.drawRoundRect(rr, r, r, g.paint(INK, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=ink))
    c.drawRoundRect(rr, r, r, g.paint(color, a))


def word(c, s, x, y, size, color="#FFFFFF", check=False, **kw):
    """check=True for story text that QC must keep on screen; signs painted in the world are not checked."""
    log = g.TEXT_LOG
    if not check:
        g.TEXT_LOG = None
    g.text(c, s, x, y, size, color, **kw)
    g.TEXT_LOG = log


# ---------------------------------------------------------------- city at night (race)
def _sky_night(c, r):
    g.linear(c, 0, 0, 0, 1300, ["#0B1030", "#25245A", "#6A3F77", "#D9776A"], [0, .45, .75, 1], rect=skia.Rect(0, 0, TW, H))
    for _ in range(260):
        c.drawCircle(r.random() * TW, r.random() ** 2 * 700, r.random() * 2.4 + .6, g.paint("#FFFFFF", r.uniform(.25, .9)))
    g.glow(c, 1700, 260, 260, "#BFD0FF", .45)
    c.drawCircle(1700, 260, 66, g.paint("#F4F1E4"))


def _skyline(c, r, base, lo, hi, color, lit, step):
    x = 0
    while x < TW:
        w = min(r.randint(step, step + 90), TW - x)
        top = base - r.randint(lo, hi)
        rect(c, x, top, x + w - 4, base + 120, color)
        rect(c, x - 3, top - 14, x + w - 1, top + 4, shade(color, -.25))
        for wy in range(int(top) + 34, base - 30, 74):
            for wx in range(x + 22, x + w - 44, 56):
                if r.random() < lit:
                    rect(c, wx, wy, wx + 26, wy + 38, r.choice(["#FFD27A", "#FFC15E", "#FFE9B0"]), .95)
                else:
                    rect(c, wx, wy, wx + 26, wy + 38, shade(color, -.3))
        x += w


def _crowd(c, r, y0):
    skins = ["#E7AE83", "#C98D63", "#8D5A3B", "#F0C29C", "#A86F4A"]
    shirts = ["#C5455A", "#3F78B5", "#E0A53A", "#5E9E6E", "#7A5BA8", "#D96C3D", "#49566E", "#D8D2C4"]
    for row in range(5):
        y = y0 + row * 46
        x = -20 + row * 17
        while x < TW:
            col = shade(r.choice(shirts), -.42 + row * .06)
            sk = shade(r.choice(skins), -.35 + row * .06)
            jy = y + r.uniform(-14, 10)
            c.drawRoundRect(skia.Rect(x - 30, jy + 18, x + 30, jy + 130), 26, 26, g.paint(col))
            if r.random() < .28:
                c.drawLine(x + 18, jy + 40, x + 40 + r.uniform(-20, 14), jy - 26, g.paint(col, 1, StrokeWidth=15, StrokeCap=skia.Paint.kRound_Cap))
                c.drawCircle(x + 40, jy - 28, 9, g.paint(sk))
            c.drawCircle(x, jy, 24, g.paint(sk))
            c.drawArc(skia.Rect(x - 25, jy - 26, x + 25, jy + 16), 175, 190, True, g.paint(shade(r.choice(["#2A1810", "#4A2E1A", "#141018", "#8A5A2A"]), -.1)))
            x += r.randint(50, 66)


def _barrier(c, r):
    x = 0
    i = 0
    labels = ["CITY RUN", "10 KM", "KIDS RACE", "CITY RUN"]
    while x < TW:
        col = "#E9EDF6" if i % 2 else "#2B4F9E"
        rrect(c, x + 4, 1228, x + 536, 1340, 8, col, ink=8)
        word(c, labels[i % 4], x + 270, 1308, 66, "#2B4F9E" if i % 2 else "#FFFFFF")
        rect(c, x + 40, 1340, x + 56, 1372, "#141624"); rect(c, x + 484, 1340, x + 500, 1372, "#141624")
        x += 540; i += 1


def _bunting(c, r):
    cols = ["#F0525F", "#F4C430", "#3FA7D6", "#FFFFFF", "#63C07A"]
    for seg in range(4):
        x0 = seg * 540
        for k in range(9):
            u = (k + .5) / 9
            x, y = x0 + u * 540, 560 + math.sin(u * math.pi) * 66
            c.drawPath(poly([(x - 24, y), (x + 24, y), (x, y + 56)]), g.paint(cols[(k + seg) % 5], .92))
        p = skia.Path(); p.moveTo(x0, 560); p.quadTo(x0 + 270, 692, x0 + 540, 560)
        c.drawPath(p, g.paint("#1B1530", 1, Style=skia.Paint.kStroke_Style, StrokeWidth=5))


def _road(c, r, y0):
    g.linear(c, 0, y0, 0, H, ["#4A4466", "#2B2842", "#141323"], rect=skia.Rect(0, y0, TW, H))
    rect(c, 0, y0, TW, y0 + 10, "#8C83B0", .6)
    for _ in range(2600):
        y = r.uniform(y0 + 12, H)
        c.drawCircle(r.random() * TW, y, r.random() * 3, g.paint("#FFFFFF" if r.random() < .4 else "#000000", .12))
    for x in range(0, TW, 360):
        c.drawPath(poly([(x + 60, 1640), (x + 250, 1640), (x + 225, 1668), (x + 35, 1668)]), g.paint("#E9E4FF", .55))
    for x in range(180, TW, 540):        # warm reflections of the street lamps
        g.glow(c, x, y0 + 150, 190, "#FFB56B", .16)


def city(c, dist, t, blur_far=False):
    """Race street. dist = metres run, in pixels; layers move at different speeds."""
    blit(c, _layer(_sky_night, W, H))
    scroll(c, _layer(_skyline, args=(1080, 280, 520, "#2A2455", .28, 130)), dist * .08)
    scroll(c, _layer(_skyline, args=(1140, 120, 400, "#1B183D", .36, 180)), dist * .2)
    scroll(c, _layer(_bunting), dist * .45)
    scroll(c, _layer(_crowd, args=(1062,)), dist * .5 + math.sin(t * 9) * 3)
    r = random.Random(int(t * 9))
    for _ in range(3):                      # phone flashes in the crowd
        x, y = r.uniform(0, W), r.uniform(1040, 1210)
        g.glow(c, x, y, 62, "#FFFFFF", .9); c.drawCircle(x, y, 6, g.paint("#FFFFFF"))
    scroll(c, _layer(_barrier), dist * .7)
    scroll(c, _layer(_road, args=(1372,)), dist)


def banner(c, x, y, lines, w=520, color="#F4C430", ink="#2A1606", poles=True):
    """Race signage (used to plant the prize money the ending pays off)."""
    h = 70 + 112 * len(lines)
    if poles:
        rect(c, x - w / 2 + 22, y, x - w / 2 + 40, 1372, "#2C2A45"); rect(c, x + w / 2 - 40, y, x + w / 2 - 22, 1372, "#2C2A45")
    rrect(c, x - w / 2, y, x + w / 2, y + h, 22, color, ink=12)
    rrect(c, x - w / 2 + 16, y + 16, x + w / 2 - 16, y + h - 16, 14, shade(color, .25))
    for i, s in enumerate(lines):
        size = g.fit_size(s, w - 80, 122 if i else 82)
        word(c, s, x, y + 100 + i * 118, size, ink)


def arch(c, x):
    for s in (-1, 1):
        rrect(c, x + s * 470 - 34, 620, x + s * 470 + 34, 1470, 14, "#C8323F", ink=10)
    rrect(c, x - 520, 540, x + 520, 720, 30, "#C8323F", ink=12)
    word(c, "FINISH", x, 678, 130, "#FFFFFF", shadow=.4)


def confetti(c, t, seed=4, n=170, fall=520.0):
    r = random.Random(seed)
    cols = ["#F4C430", "#F0525F", "#3FA7D6", "#FFFFFF", "#63C07A"]
    for i in range(n):
        x = r.uniform(-60, W + 60) + math.sin(t * 2.3 + i) * 34
        y = r.uniform(-H, 60) + t * fall * r.uniform(.8, 1.5)
        if y > H:
            y = (y % H)
        c.save(); c.translate(x, y); c.rotate((t * 260 + i * 47) % 360); c.scale(1, abs(math.sin(t * 7 + i)) * .8 + .2)
        rect(c, -11, -7, 11, 7, cols[i % 5]); c.restore()


# ---------------------------------------------------------------- shop street and pawn shop (dusk, light snow)
def _bricks(c, r, base):
    rect(c, 0, 0, W + 400, 1520, shade(base, -.35))
    for row in range(0, 1520, 44):
        for x in range(-90 + (row // 44 % 2) * 55, W + 400, 110):
            rrect(c, x + 3, row + 3, x + 107, row + 41, 5, shade(base, r.uniform(-.16, .08)))
    g.linear(c, 0, 0, 0, 1520, [g.col("#120A28", .72), g.col("#120A28", .12), g.col("#120A28", .2)], rect=skia.Rect(0, 0, W + 400, 1520))


def _pavement(c, r, y0):
    g.linear(c, 0, y0, 0, H, ["#8C7F92", "#4A4159", "#211C30"], rect=skia.Rect(0, y0, TW, H))
    rect(c, 0, y0, TW, y0 + 16, "#B9ADC0")
    for x in range(-200, TW, 250):
        c.drawLine(x + 130, y0 + 16, x - 90, H, g.paint("#1D1828", .55, StrokeWidth=5))
    rect(c, 0, y0 + 190, TW, y0 + 196, "#1D1828", .5)
    for _ in range(1500):
        c.drawCircle(r.random() * TW, r.uniform(y0, H), r.random() * 3.4, g.paint("#FFFFFF", r.uniform(.08, .35)))


def _window(c, x0, y0, x1, y1, glass=("#FFF0C4", "#FFC870")):
    g.glow(c, (x0 + x1) / 2, y1, (x1 - x0) * .85, "#FFB24A", .5)
    rrect(c, x0 - 28, y0 - 28, x1 + 28, y1 + 28, 16, "#3A2434", ink=12)
    g.linear(c, 0, y0, 0, y1, list(glass), rect=skia.Rect(x0, y0, x1, y1))


def shoes_pair(c, x, y, s=1.0, color="#F0323C"):
    from .cast import GIRL_RACE, shoe
    from dataclasses import replace
    lk = replace(GIRL_RACE, shoes=color, child=False)
    for dx, dy in ((-34, -14), (22, 0)):
        c.save(); c.translate(x + dx * s, y + dy * s); c.scale(s, s)
        shoe(c, lk, (0, -40), 0, 1, False)
        c.restore()


def price_tag(c, x, y, label, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    part(c, poly([(-110, -52), (110, -52), (110, 52), (-110, 52)]), "#FFF3D0", ink=10, shadow=0)
    word(c, label, 0, 32, 92, "#B3202A")
    c.restore()


def sport_shop(c, t, sold=False, shoes=True):
    blit(c, _layer(_bricks, W + 400, 1520, ("#9B5248",)), -200, 0)
    rrect(c, 250, 250, 830, 420, 18, "#241626", ink=10)
    word(c, "SPORT", 540, 385, 140, "#FFE2A0")
    _window(c, 110, 600, 970, 1240)
    for row, y in enumerate((720, 860)):
        rect(c, 110, y, 970, y + 18, "#C08A4A")
        for i in range(6):
            x = 135 + i * 142
            col = ["#4C7FB8", "#D2694E", "#5F9A74", "#E2B23E", "#8766A8", "#C9CDD6"][(i + row * 2) % 6]
            rrect(c, x, y - 74, x + 112, y, 8, col, ink=6); rect(c, x + 6, y - 60, x + 106, y - 52, "#FFFFFF", .7)
    part(c, poly([(340, 1240), (370, 1090), (710, 1090), (740, 1240)]), "#B77B3E", ink=10)
    g.glow(c, 540, 990, 260, "#FFFFFF", .75)
    if shoes:
        shoes_pair(c, 530, 1090, 1.75)
    price_tag(c, 540, 1176, "SOLD" if sold else "$60")
    c.drawPath(poly([(130, 620), (330, 620), (170, 1220), (130, 1220)]), g.paint("#FFFFFF", .14))
    c.drawPath(poly([(390, 620), (450, 620), (290, 1220), (230, 1220)]), g.paint("#FFFFFF", .09))
    for i in range(10):                     # striped awning
        x = 62 + i * 96
        col = "#D9434C" if i % 2 == 0 else "#F4EAD8"
        part(c, poly([(x, 470), (x + 96, 470), (x + 96, 560), (x, 560)]), col, ink=6, shadow=0)
        c.drawArc(skia.Rect(x, 530, x + 96, 594), 0, 180, True, g.paint(col))
    scroll(c, _layer(_pavement, args=(1430,)), 0)
    snow(c, t, 70)


def pawned_goods(c, t):
    """Other people's things: guitar, wall clock, trumpet, radio."""
    c.save(); c.translate(262, 830); c.rotate(-12)
    rrect(c, -14, -210, 14, 40, 6, "#7A4A28", ink=8); rrect(c, -24, -240, 24, -196, 8, "#3A2416", ink=8)
    body = skia.Path(); body.addOval(skia.Rect(-62, -10, 62, 110))
    low = skia.Path(); low.addOval(skia.Rect(-84, 70, 84, 230))
    part(c, skia.Op(body, low, skia.PathOp.kUnion_PathOp), "#D9933F", ink=10)
    c.drawCircle(0, 110, 30, g.paint("#3A2416")); rect(c, -36, 172, 36, 190, "#3A2416")
    c.restore()
    c.drawCircle(820, 720, 74, g.paint(INK)); c.drawCircle(820, 720, 64, g.paint("#FFF8E6"))
    for ang, ln in ((t * 2.4, 46), (t * .2 + 4, 32)):
        c.drawLine(820, 720, 820 + math.sin(ang) * ln, 720 - math.cos(ang) * ln,
                   g.paint(INK, 1, StrokeWidth=8, StrokeCap=skia.Paint.kRound_Cap))
    part(c, poly([(728, 900), (850, 912), (900, 866), (900, 986), (850, 940), (728, 926)]), "#E3B23C", ink=8)
    for x in (752, 778, 804):
        rrect(c, x, 868, x + 14, 906, 4, "#E3B23C", ink=6)


def pawn_shop(c, t, coat=True, inside=False):
    """Pawn window. The coat hangs here with its price until the ending."""
    from .cast import coat_item
    blit(c, _layer(_bricks, W + 400, 1520, ("#4F6472",)), -200, 0)
    rrect(c, 130, 250, 950, 430, 18, "#1C2A33", ink=10)
    word(c, "PAWN SHOP", 540, 392, 128, "#8CF0C8")
    g.glow(c, 540, 350, 480, "#3CE0A8", .18)
    _window(c, 150, 580, 930, 1270, ("#FFE9B8", "#E8A85C"))
    rect(c, 150, 1190, 930, 1270, "#7A4E2C")
    for x, col in ((230, "#C9A24A"), (330, "#8890A0")):
        c.drawCircle(x, 1150, 40, g.paint(col)); c.drawCircle(x, 1150, 22, g.paint("#FFF5DA"))
    rrect(c, 770, 1080, 880, 1190, 14, "#46506A", ink=8); c.drawCircle(825, 1135, 30, g.paint("#1D2233"))
    pawned_goods(c, t)
    if coat:
        coat_item(c, 540, 690, 1.18, tag="$60", t=t, sway=math.sin(t * 2.2) * 1.2)
    c.drawPath(poly([(170, 600), (320, 600), (200, 1240), (170, 1240)]), g.paint("#FFFFFF", .13))
    scroll(c, _layer(_pavement, args=(1430,)), 0)
    snow(c, t, 70)


# ---------------------------------------------------------------- home
def _home(c, r):
    g.linear(c, 0, 0, 0, 1360, ["#3A2230", "#7A4A3C", "#A96A48"], rect=skia.Rect(0, 0, W, 1360))
    for x in range(0, W, 96):
        rect(c, x, 0, x + 40, 1360, "#FFFFFF", .035)
    rect(c, 0, 1330, W, 1372, "#4A2A22")
    g.linear(c, 0, 1372, 0, H, ["#8A5434", "#3C2119"], rect=skia.Rect(0, 1372, W, H))
    for y in range(1420, H, 92):
        rect(c, 0, y, W, y + 6, "#2A140E", .65)
        for x in range(r.randint(0, 250), W, 380):
            rect(c, x, y - 86, x + 5, y, "#2A140E", .5)
    c.drawOval(skia.Rect(90, 1420, 990, 1640), g.paint("#B8434A", .8))
    c.drawOval(skia.Rect(140, 1448, 940, 1612), g.paint("#E0A36A", .55, Style=skia.Paint.kStroke_Style, StrokeWidth=16))
    for x, y, w, h in ((760, 660, 190, 230), (110, 990, 150, 120)):   # framed photos
        rrect(c, x, y, x + w, y + h, 6, "#5A3522", ink=10); rect(c, x + 16, y + 16, x + w - 16, y + h - 16, "#E9D4AE")
        for i, k in ((0, 1.0), (1, .68)):
            cx = x + w * (.36 + .3 * i)
            c.drawCircle(cx, y + h - 24 - 74 * k, 22 * k, g.paint("#8A5A3B"))
            rrect(c, cx - 24 * k, y + h - 24 - 54 * k, cx + 24 * k, y + h - 18, 14, "#8A5A3B")


def home(c, t):
    blit(c, _layer(_home, W, H))
    rrect(c, 90, 520, 430, 900, 12, "#54321F", ink=12)
    g.linear(c, 0, 540, 0, 880, ["#101A45", "#33457A"], rect=skia.Rect(112, 542, 408, 878))
    c.save(); c.clipRect(skia.Rect(112, 542, 408, 878)); snow(c, t, 130, speed=150); c.restore()
    rect(c, 254, 542, 266, 878, "#54321F"); rect(c, 112, 704, 408, 716, "#54321F")
    sw = math.sin(t * 1.3) * 1.5
    c.save(); c.translate(620, 0); c.rotate(sw)
    rect(c, -4, 0, 4, 470, "#1C1010")
    part(c, poly([(-44, 470), (44, 470), (104, 570), (-104, 570)]), "#E0763C", ink=10)
    c.drawPath(poly([(-100, 572), (100, 572), (430, 1500), (-430, 1500)]),
               g.paint("#FFD58A", .13, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 24), BlendMode=skia.BlendMode.kScreen))
    g.glow(c, 0, 590, 420, "#FFC877", .55)
    c.drawOval(skia.Rect(-60, 552, 60, 588), g.paint("#FFF4CF"))
    c.restore()


# ---------------------------------------------------------------- winter street
def _winter_sky(c, r):
    g.linear(c, 0, 0, 0, 1400, ["#465E8C", "#8FA5C6", "#D5DCE8"], rect=skia.Rect(0, 0, TW, H))
    g.glow(c, 780, 560, 360, "#FFF4DC", .5)


def _winter_houses(c, r):
    x = 30
    while x < TW - 300:
        w, h = r.randint(230, 330), r.randint(200, 330)
        y = 1240 - h
        col = r.choice(["#5B6890", "#6B6488", "#57718A", "#74677F"])
        rect(c, x, y, x + w, 1300, col)
        c.drawPath(poly([(x - 26, y + 6), (x + w / 2, y - 130), (x + w + 26, y + 6)]), g.paint("#EDF1FA"))
        c.drawPath(poly([(x, y + 6), (x + w / 2, y - 96), (x + w, y + 6)]), g.paint(shade(col, -.25)))
        for wx in (x + 36, x + w - 96):
            rect(c, wx, y + 56, wx + 60, y + 134, "#FFD58A"); rect(c, wx + 27, y + 56, wx + 33, y + 134, col)
        x += w + r.randint(50, 130)


def _winter_near(c, r):
    for x in range(160, TW, 540):           # bare trees
        def branch(x0, y0, ang, ln, wd):
            x1, y1 = x0 + math.sin(ang) * ln, y0 - math.cos(ang) * ln
            c.drawLine(x0, y0, x1, y1, g.paint("#3B3048", 1, StrokeWidth=wd, StrokeCap=skia.Paint.kRound_Cap))
            if wd > 6:
                for d in (-.55, .5):
                    branch(x1, y1, ang + d + r.uniform(-.2, .2), ln * .72, wd * .6)
        branch(x + r.randint(-60, 60), 1350, 0, 190, 34)
    for x in range(0, TW, 90):
        rrect(c, x, 1250, x + 34, 1384, 8, "#4B3F57"); rrect(c, x - 2, 1238, x + 36, 1260, 10, "#F1F4FC")
    rect(c, 0, 1282, TW, 1300, "#4B3F57")


def _snow_ground(c, r):
    p = skia.Path(); p.moveTo(0, H); p.lineTo(0, 1360)
    for x in range(0, TW, 270):
        p.quadTo(x + 135, 1330 + (20 if (x // 270) % 2 else 0), x + 270, 1360)
    p.lineTo(TW, H); p.close()
    c.save(); c.clipPath(p, True)
    g.linear(c, 0, 1330, 0, H, ["#F6F8FF", "#C5CFE6", "#7E8BB0"], rect=skia.Rect(0, 1300, TW, H))
    c.restore()
    for x in range(40, TW, 140):
        c.drawOval(skia.Rect(x, 1500 + (x // 140 % 2) * 46, x + 58, 1522 + (x // 140 % 2) * 46), g.paint("#8C98BC", .55))


def snow(c, t, n=160, speed=230.0, seed=9, wind=90.0):
    r = random.Random(seed)
    for _ in range(n):
        d = r.uniform(.35, 1.0)
        x = (r.uniform(0, W * 1.4) - t * wind * d + math.sin(t * 1.5 + r.random() * 6) * 16) % (W * 1.4) - W * .2
        y = (r.uniform(0, H) + t * speed * d * 1.4) % H
        c.drawCircle(x, y, 2 + d * d * 6, g.paint("#FFFFFF", .35 + .55 * d))


def winter(c, dist, t):
    blit(c, _layer(_winter_sky))
    scroll(c, _layer(_winter_houses), dist * .15)
    scroll(c, _layer(_winter_near), dist * .45)
    snow(c, t, 90, seed=3, speed=150)
    scroll(c, _layer(_snow_ground), dist)


# ---------------------------------------------------------------- foreground helpers
def bubble(c, lines, cx, bottom, tail_x, tail_y, k=1.0, size=78):
    """Speech bubble that pops out of the speaker. k = 0..1 entrance."""
    if k <= 0:
        return
    w = max(g.font(size).measureText(s) for s in lines) + 84
    h = len(lines) * size * 1.18 + 52
    s = g.ease_back(min(1.0, k))
    c.save(); c.translate(tail_x, tail_y); c.scale(s, s); c.translate(-tail_x, -tail_y)
    body = skia.Path(); body.addRRect(skia.RRect.MakeRectXY(skia.Rect(cx - w / 2, bottom - h, cx + w / 2, bottom), 46, 46))
    base = min(max(tail_x, cx - w / 2 + 80), cx + w / 2 - 80)
    tail = poly([(base - 34, bottom - 6), (base + 34, bottom - 6), (tail_x, tail_y)])
    out = skia.Op(body, tail, skia.PathOp.kUnion_PathOp)
    c.drawPath(out, g.paint(INK, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=14, StrokeJoin=skia.Paint.kRound_Join))
    c.drawPath(out, g.paint("#FFFDF6"))
    for i, line in enumerate(lines):
        word(c, line, cx, bottom - h + 26 + size * .98 + i * size * 1.18, size, INK, check=True)
    c.restore()


def caption(c, lines, top, k=1.0, size=124, accent="#FFD23F"):
    """Bold outlined caption; a line starting with * is drawn in the accent colour."""
    if k <= 0:
        return
    y = top
    for i, raw in enumerate(lines):
        s = raw.lstrip("*")
        sz = g.fit_size(s, 920, size)
        u = g.clamp(k * 1.5 - i * .5)
        if u > 0:
            c.save(); c.translate(W / 2, y - sz * .35); sc = 1 + .5 * (1 - g.ease_out(u)); c.scale(sc, sc)
            word(c, s, 0, sz * .35, sz, accent if raw.startswith("*") else "#FFFFFF",
                 stroke="#140A1E", stroke_w=sz * .17, shadow=.55, alpha=min(1, u * 3), check=u > .9)
            c.restore()
        y += sz * 1.16
