"""The `stage` scene type: keyframed puppets, a world camera and beat-timed effects, all from short.json.

Times: keyframes use p (0..1 of the scene); effects, shakes and titles use beats since the cut.
Coordinates are world pixels (the frame is 1080x1920 when the camera is [540, 960, 1.0]).

params: set "surface" | "under"; cam [[p,x,y,zoom]]; actors [{who,face,scale,keys:[[p,x,y,pose,{roll,mood}]],
ik, lantern, label, air:[from,to]}]; fx [{type,...}]; red/thin [from,to]; gap; shake [[beat,strength]]; titles.
"""
from __future__ import annotations
import math
from functools import lru_cache

import skia

from . import gfx as g
from . import rig
from . import world as w
from .templates import TEMPLATES, Scene, template

W, H = g.W, g.H


def _seg(keys, p):
    if p <= keys[0][0]:
        return keys[0], keys[0], 0.0
    for a, b in zip(keys, keys[1:]):
        if p <= b[0]:
            return a, b, (p - a[0]) / max(b[0] - a[0], 1e-6)
    return keys[-1], keys[-1], 0.0


def _state(actor, s: Scene, p, t):
    a, b, k = _seg(actor["keys"], p)
    ea, eb = (a[4] if len(a) > 4 else {}), (b[4] if len(b) > 4 else {})
    e = k if ea.get("ease") == "lin" else g.ease_io(k)
    beat = t / s.spb
    pose = rig.blend(rig.pose_of(a[3], t, beat), rig.pose_of(b[3], t, beat), g.ease_io(k))
    return {"x": g.lerp(a[1], b[1], e), "y": g.lerp(a[2], b[2], e), "pose": pose,
            "roll": g.lerp(ea.get("roll", 0), eb.get("roll", ea.get("roll", 0)), e),
            "mood": ea.get("mood", "") if k < .6 else eb.get("mood", ea.get("mood", "")),
            "face": ea.get("face", actor.get("face", 1))}


def _label(c, j, actor, s: Scene, scale, air):
    look = rig.LOOKS[actor["who"]]
    top = min(j["head"][1], j["neck"][1]) - 92 * scale
    x = j["head"][0]
    font = g.font(50)
    name = actor.get("label", actor["who"].upper())
    wd = font.measureText(name)
    c.drawString(name, x - wd / 2, top, font, g.paint(rig.INK, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=10, StrokeJoin=skia.Paint.kRound_Join))
    c.drawString(name, x - wd / 2, top, font, g.paint(look["label"]))
    if air is not None:
        bw, bh, by = 150, 18, top + 18
        c.drawRoundRect(skia.Rect(x - bw / 2 - 5, by - 5, x + bw / 2 + 5, by + bh + 5), 12, 12, g.paint(rig.INK, .85))
        blink = air < .25 and int(s.t * 8) % 2 == 0
        color = "#FF4638" if air < .3 else ("#FFC23D" if air < .6 else "#7CE8FF")
        if air > 0:
            c.drawRoundRect(skia.Rect(x - bw / 2, by, x - bw / 2 + bw * air, by + bh), 8, 8, g.paint("#FFFFFF" if blink else color))


def _actor(c, s: Scene, actor, joints):
    st = _state(actor, s, s.p, s.t)
    scale, who = actor.get("scale", 1.25), actor["who"]
    j = rig.skeleton(st["x"], st["y"], st["pose"], scale, st["face"], st["roll"])
    for spec in actor.get("ik", []):
        p0, p1 = spec.get("from", 0), spec.get("to", 1)
        if s.p < p0 or s.p > p1:
            continue
        weight = g.ease_io(min(1, (s.p - p0) / spec.get("ramp", .15)))
        target = spec["target"]
        if isinstance(target, str):                      # "who.joint": hold another actor's hand
            other, joint = target.split(".")
            target = joints[other][joint]
        rig.ik(j, spec.get("side", "f"), target, scale, st["face"], weight)
    joints[who] = j
    # the scarf trails against the motion; buoyancy lifts it under water
    prev = _state(actor, s, max(0, s.p - .12 / s.dur), max(0, s.t - .12))
    vx, vy = (st["x"] - prev["x"]) / .12, (st["y"] - prev["y"]) / .12
    base = (-st["face"] * 90, -55) if s.params["set"] == "under" else (-st["face"] * 40, 70)
    rage = g.lerp(*s.params.get("red", [0, 0]), s.p)
    tint = ("#FF2438", .16 * rage) if who == "rage" else ("#12506F" if s.params["set"] == "under" else "#1C2A55", actor.get("dim", .06))
    if s.params["set"] == "under" and who == "rage" and not rage:
        tint = ("#12506F", actor.get("dim", .08))
    alpha = actor.get("alpha", 1.0)
    if alpha == 1.0:
        g.glow(c, j["neck"][0], j["neck"][1] + 30, 260 * scale, "#FF3B30" if who == "rage" and rage else "#8FD8FF", .16 + .2 * rage * (who == "rage"))
    c.save()
    if "waterline" in actor:                          # whatever is below the hole's rim is in the water
        c.clipRect(skia.Rect(w.X0, -900, w.X1, actor["waterline"]), True)
    if "clip_top" in actor:                           # legs still above the ice
        c.clipRect(skia.Rect(w.X0, actor["clip_top"], w.X1, 2600), True)
    rig.draw(c, j, who, s.t, scale=scale, facing=st["face"], tint=tint, alpha=alpha, mood=st["mood"],
             drift=(base[0] - vx * .5, base[1] - vy * .5), beat=s.beat, roll=st["roll"])
    c.restore()
    if actor.get("lantern") and s.p < actor.get("lantern_until", 2):
        hand = j["hand_f"]
        rig.lantern(c, hand, scale * .9, s.t, actor.get("power", 1.0), 8 * math.sin(s.t * 3.3) - vx * .03)
    return j, st, scale


def _fx(c, s: Scene, fx, front):
    """Effects. Returns nothing; `front` selects the layer drawn over the actors."""
    kind, beat, t = fx["type"], s.beat, s.t
    at = fx.get("at", 0.0)
    age = (beat - at) * s.spb
    if not front:
        if kind == "hole":
            w.hole(c, fx["x"], fx["y"], fx.get("rx", 190), fx.get("ry", 70), t, glow=fx.get("glow", 0))
        elif kind == "slab" and beat >= at:
            k = g.ease_io(min(1, (beat - at) / fx.get("beats", 3)))
            w.slab(c, fx["x"] + fx.get("dx", 0) * k, fx["y"], fx.get("w", 300), fx.get("h", 130), g.lerp(fx.get("a0", 0), fx.get("a1", 18), k), fx.get("sink", 70) * k)
        elif kind == "crack" and beat >= at:
            w.crack(c, fx["x"], fx["y"], fx.get("len", 400), fx.get("seed", 3), g.clamp(age / fx.get("grow", .3)),
                    fx.get("color", "#EAF6FF"), fx.get("width", 8), fx.get("squash", 1.0), fx.get("spread", math.tau), fx.get("base", 0))
        elif kind == "trail":                             # the lake breaking up behind the runners
            front_x = fx["x0"] + (fx["x1"] - fx["x0"]) * s.p
            for i in range(9):
                x = front_x - i * 115
                k = min(1.0, i / 2.5)
                w.slab(c, x, fx["y"] + 26 * math.sin(i * 2.1), 150, 62, (-1) ** i * 20 * k + 3 * math.sin(t * 5 + i), 34 * k)
                w.crack(c, x + 70, fx["y"], 150, 40 + i, 1.0, "#DCEEFF", 5, .35)
        elif kind == "hits":                              # damage that accumulates one punch at a time
            every, first = fx.get("every", 1.0), fx.get("from", 0.0)
            done = int((beat - first) / every) + 1 if beat >= first else 0
            total = fx.get("before", 0) + done
            if total:                                     # one fracture system that lengthens with every hit
                fresh = g.clamp((since_hit := ((beat - first) % every) * s.spb) / .12) if done else 1.0
                c.save()
                c.clipRect(skia.Rect(w.X0, w.ICE_TOP, w.X1, w.CEIL + 24), True)
                for layer, (seed, dx) in enumerate(((19, 0), (23, -44), (31, 52))):
                    needed = (1, 6, 10)[layer]
                    if total >= needed:
                        reach = 80 + 19 * min(total - needed + 1, 11) - (0 if fresh >= 1 else 19 * (1 - fresh))
                        w.crack(c, fx["x"] + dx, fx["y"] + 6, reach, seed, 1.0, "#FFF4F0", 7 - layer, .9,
                                math.pi * .95, math.pi * 1.03, edge="#0B2238", arms=4, forks=.22)
                c.restore()
        return
    if kind == "bubbles":
        w.bubbles(c, fx["x"], fx["y"], t, at * s.spb, n=fx.get("n", 10), spread=fx.get("spread", 50), rise=fx.get("rise", 230),
                  size=fx.get("size", 14), life=fx.get("life", 1.6), seed=fx.get("seed", 1), stream=fx.get("stream", False))
    elif kind == "lantern_drop" and beat >= at:          # let go: it sinks, turning, still lit
        rig.lantern(c, (fx["x"] + 70 * age, fx["y"] + 190 * age + 120 * age * age), 1.1, t, max(.25, .55 - .2 * age), 75 * age)
    elif kind == "breath" and age >= 0:                   # cold breath on the surface
        for i in range(3):
            k = ((age - i * .12) % 1.5) / 1.5 if age >= i * .12 else 0
            if k:
                c.drawCircle(fx["x"] + 34 * k + i * 9, fx["y"] - 110 * k, 14 + 34 * k,
                             g.paint("#E6F2FF", .42 * (1 - k), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)))
    elif kind == "shards":
        w.shards(c, fx["x"], fx["y"], age, n=fx.get("n", 18), speed=fx.get("speed", 700), size=fx.get("size", 30),
                 gravity=fx.get("gravity", 1500), seed=fx.get("seed", 4))
    elif kind == "hits":
        every, first = fx.get("every", 1.0), fx.get("from", 0.0)
        if beat >= first:
            since = ((beat - first) % every) * s.spb
            n = int((beat - first) / every)
            w.shards(c, fx["x"], fx["y"] + 14, since, n=11, speed=430, size=20, seed=30 + n, gravity=-250, up=False)
            if since < .12:
                k = 1 - since / .12
                g.glow(c, fx["x"], fx["y"], 130 + 70 * k, "#FFF3E0", .75 * k)
                for i in range(10):
                    a = i / 10 * math.tau + n
                    c.drawLine(fx["x"] + math.cos(a) * 55, fx["y"] + math.sin(a) * 55, fx["x"] + math.cos(a) * (110 + 90 * k), fx["y"] + math.sin(a) * (110 + 90 * k),
                               g.paint("#FFFFFF", k, Style=skia.Paint.kStroke_Style, StrokeWidth=9 * k + 2, StrokeCap=skia.Paint.kRound_Cap))
    elif kind == "ice_over" and beat >= at:               # a floe slides shut over the hole
        k = g.ease_io(min(1, age / fx.get("secs", 1.1)))
        dx = 700 * (1 - k)
        w.poly(c, [(px + dx, py) for px, py in w.hole_points(fx["x"], fx["rx"])], "#A9D4EC", ink="#061626", ink_w=9)
        w.crack(c, fx["x"] + dx, w.ICE_TOP + 110, 110, 5, 1.0, "#E8F8FF", 4, .8, arms=4)
    elif kind == "flash" and 0 <= age < fx.get("secs", .3):
        g.overlay(c, fx.get("color", "#FFFFFF"), fx.get("a", .9) * (1 - age / fx.get("secs", .3)))


def _camera(s: Scene):
    a, b, k = _seg(s.params.get("cam", [[0, 540, 960, 1.0]]), s.p)
    e = g.ease_io(k)
    cx, cy, zoom = (g.lerp(a[i], b[i], e) for i in (1, 2, 3))
    cx += 4 * math.sin(s.t * 1.3 + s.seed)                # handheld drift: no frame is ever static
    cy += 5 * math.sin(s.t * 1.7 + s.seed * 2)
    amp = 0.0
    for beat, strength in s.params.get("shake", []):
        age = (s.beat - beat) * s.spb
        if 0 <= age < .4:
            amp += strength * (1 - age / .4) ** 2
    for fx in s.params.get("fx", []):
        if fx["type"] == "hits" and s.beat >= fx.get("from", 0):
            since = ((s.beat - fx.get("from", 0)) % fx.get("every", 1.0)) * s.spb
            if since < .25:
                amp += fx.get("shake", 22) * (1 - since / .25) ** 2
                zoom *= 1 + .035 * (1 - since / .25)
    cx += amp * math.sin(s.t * 91)
    cy += amp * math.cos(s.t * 77)
    return cx, cy, zoom


def _bloom(c, amount):
    """Highlights only, blurred at 1/8 size (a full-size blur cost more than the rest of the frame)."""
    surface = c.getSurface()
    if surface is None or amount <= 0:
        return
    small = surface.makeImageSnapshot().resize(135, 240, g.SAMPLING)
    soft = skia.Surface(135, 240)
    bright = skia.ColorFilters.Matrix([2.0, 0, 0, 0, -1.0, 0, 2.0, 0, 0, -1.0, 0, 0, 2.0, 0, -1.0, 0, 0, 0, 1, 0])
    soft.getCanvas().drawImage(small, 0, 0, g.SAMPLING, skia.Paint(ColorFilter=bright, ImageFilter=skia.ImageFilters.Blur(4, 4)))
    c.drawImageRect(soft.makeImageSnapshot(), skia.Rect(0, 0, W, H), g.SAMPLING,
                    skia.Paint(BlendMode=skia.BlendMode.kScreen, Alphaf=amount))


@lru_cache(maxsize=4)
def _vignette_image(strength):
    surface = skia.Surface(W, H)
    g.vignette(surface.getCanvas(), strength)
    return surface.makeImageSnapshot()


def _titles(c, s: Scene):
    for title in s.params.get("titles", []):
        first = title.get("from", 0)
        if not first <= s.beat < title.get("to", 1e9):
            continue
        pop = 1.0 if title.get("instant") else .8 + .2 * g.ease_back(min(1, (s.beat - first) * s.spb / .22))
        y = title.get("y", 250)
        c.save()
        c.translate(W / 2, y)
        c.scale(pop, pop)
        c.translate(-W / 2, -y)
        g.text_block(c, title["lines"], W / 2, y, title.get("w", 860), max_size=title.get("size", 170),
                     fill="#FFF8EA", accent=title.get("accent", "#FFB547"), max_height=title.get("max_h", 480), stroke=rig.INK, stroke_w=18)
        c.restore()


@template("stage", ["set", "actors"])
def stage(c, s: Scene):
    """Keyframed puppet scene on a procedural set."""
    p_ = s.params
    cx, cy, zoom = _camera(s)
    c.save()
    c.translate(W / 2, H / 2)
    c.scale(zoom, zoom)
    c.translate(-cx, -cy)
    red = g.lerp(*p_.get("red", [0, 0]), s.p)
    if p_.get("flicker") and red:
        red *= .8 + .2 * math.exp(-(s.beat % 1.0) * 5)
    if p_["set"] == "surface":
        w.surface(c, s.t, moon=tuple(p_.get("moon", [820, 330])), shift=(540 - cx) * .5, scroll=p_.get("scroll", 0))
    else:
        lights = list(p_.get("lights", []))
        if red:
            lights.append([p_.get("red_at", [540, 700])[0], p_.get("red_at", [540, 700])[1], 620, "#FF4636", red])
        thin = p_.get("thin")
        w.under(c, s.t, lights=lights, red=red, gap=p_.get("gap"), thin=thin)
    for fx in p_.get("fx", []):
        _fx(c, s, fx, False)
    for ghost in p_.get("ghosts", []):                    # someone seen through the ice
        x, y = ghost["from_"], ghost["to"]
        gx, gy = g.lerp(x[0], y[0], g.ease_io(s.p)), g.lerp(x[1], y[1], g.ease_io(s.p))
        g.glow(c, gx + 90, gy + 20, 300, "#FFB449", ghost.get("glow", .6) * (1 - .4 * s.p))
        c.saveLayer(None, skia.Paint(Alphaf=ghost.get("alpha", .5), ImageFilter=skia.ImageFilters.Blur(4, 4)))
        j = rig.skeleton(gx, gy, rig.pose_of(ghost.get("pose", "float"), s.t, s.beat), ghost.get("scale", 1.1), 1, ghost.get("roll", 55))
        rig.draw(c, j, ghost["who"], s.t, scale=ghost.get("scale", 1.1), tint=("#123A66", .35), mood="closed", drift=(-1, -.2))
        rig.lantern(c, j["hand_f"], ghost.get("scale", 1.1) * .8, s.t, .8 * (1 - .5 * s.p))
        c.restore()
        c.drawRect(skia.Rect(w.X0, w.HORIZON + 130, w.X1, 2400), g.paint("#9CC0F0", .09))
    if p_["set"] == "under":
        w.motes(c, s.t)
    joints, drawn = {}, []
    if p_.get("draw_order"):                              # solve every skeleton first, then paint back to front
        for actor in p_["actors"][::-1]:
            st = _state(actor, s, s.p, s.t)
            joints[actor["who"]] = rig.skeleton(st["x"], st["y"], st["pose"], actor.get("scale", 1.25), st["face"], st["roll"])
    order = p_.get("draw_order")
    actors = sorted(p_["actors"], key=lambda a: order.index(a["who"])) if order else p_["actors"]
    for actor in actors:
        j, st, scale = _actor(c, s, actor, joints)
        drawn.append((actor, j, scale))
    for fx in p_.get("fx", []):
        _fx(c, s, fx, True)
    if p_["set"] == "under":                              # breath escaping from anyone still conscious
        for actor, j, scale in drawn:
            if actor.get("breath", True):
                w.bubbles(c, j["head"][0] + 30, j["head"][1], s.t, -2.0, n=4, spread=18, rise=150, size=9, life=1.3, seed=len(actor["who"]), stream=True)
    for actor, j, scale in drawn:
        if actor.get("tag", True):
            air = g.lerp(*actor["air"], s.p) if "air" in actor else None
            _label(c, j, actor, s, scale, air)
    c.restore()
    if p_["set"] == "surface":
        w.snow(c, s.t)
    _bloom(c, p_.get("bloom", .55))
    if red:
        g.radial(c, W / 2, H / 2, H * .62, [g.col("#FF1020", 0), g.col("#FF1020", 0), g.col("#B00018", .38 * red)], [0, .55, 1])
    c.drawImage(_vignette_image(p_.get("vignette", .55)), 0, 0)
    for fx in p_.get("screen_fx", []):
        _fx(c, s, fx, True)
    if p_.get("dim"):
        g.overlay(c, "#02040A", g.lerp(*p_["dim"], g.ease_in(s.p)))
    _titles(c, s)
