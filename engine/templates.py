"""Scene templates. One per scene type found in the reference study (study/STYLE_BIBLE.md).

Every template is draw(c, s) where s is a Scene context:
  s.t seconds since the cut, s.dur, s.p progress 0..1, s.beat (beats since the cut), s.theme, s.p_ (params)
"""
from __future__ import annotations
import importlib.util
import math
from dataclasses import dataclass
from functools import lru_cache

import skia

from . import gfx as g
from . import figure as fig
from .config import ROOT

W, H = g.W, g.H
TEMPLATES: dict[str, dict] = {}

def template(name, required=()):
    def deco(fn):
        TEMPLATES[name] = {"draw": fn, "required": list(required), "doc": (fn.__doc__ or "").strip()}
        return fn
    return deco

@dataclass
class Scene:
    t: float
    dur: float
    spb: float
    theme: tuple
    params: dict
    seed: int = 1
    cam: g.Camera | None = None

    @property
    def p(self): return g.clamp(self.t / max(self.dur, 1e-3))
    @property
    def beat(self): return self.t / self.spb
    @property
    def pulse(self):
        """1 on each beat, decaying; drives zoom punches the way the references pulse on the beat."""
        return math.exp(-(self.beat % 1.0) * 6.0)


# ---------- shared layers ----------
def camera(s: Scene, move="push", strength=1.0, fy=H * .55):
    p, e = s.p, g.ease_io(s.p)
    z, dx, dy = 1.04, 0.0, 0.0
    if move == "push":    z = 1.0 + .14 * e * strength
    elif move == "pull":  z = 1.16 - .14 * g.ease_out(p) * strength
    elif move == "pan_up": z, dy = 1.1, g.lerp(-70, 70, e)
    elif move == "drift": z, dx = 1.08, g.lerp(-35, 35, p)
    elif move == "crash": z = 1.0 + .45 * g.ease_in(p) * strength
    elif move == "shake":
        z = 1.08
        k = 18 * strength * (.35 + s.pulse)
        dx, dy = k * math.sin(s.t * 47), k * math.cos(s.t * 61)
    z += .025 * s.pulse * s.params.get("punch", 0.0)
    if every := s.params.get("jumps"):            # reframe on the beat, like the reference cut rhythm
        k = int(s.beat / every) % 3
        z *= (1.0, 1.17, 1.07)[k]
        dx += (0, -26, 30)[k]
    return g.Camera(z, W / 2, fy, dx, dy)

def jump_flash(c, s: Scene):
    if (every := s.params.get("jumps")) and s.beat >= every:
        since = (s.beat % every) * s.spb
        g.overlay(c, "#FFF3DC", .5 * max(0.0, 1 - since / .14))

def backdrop(c, s: Scene, cam, default="road", blur=0.0):
    bg = s.params.get("bg", f"code:{default}")
    if bg.startswith("code:"):
        fig.landscape(c, bg[5:], s.t, s.theme, cam)
    else:
        g.draw_bg(c, bg, cam, blur=s.params.get("blur", blur))
    if tint := s.params.get("grade"):
        g.overlay(c, tint[0], tint[1])

def load_actor(a: dict) -> g.Sprite:
    if "art" in a:
        return g.sprite(a["art"])
    return fig.figure(a.get("figure", "run"), a.get("skin", "#8D5530"), a.get("shirt", "#D9442E"), a.get("shorts", "#1E2230"))

def draw_actor(c, s: Scene, a: dict, **over):
    """Place a character. Idle motion keeps every frame alive (90-97% of reference frames move)."""
    spr = load_actor(a)
    x, y, h = a.get("x", .5) * W, a.get("y", .82) * H, a.get("h", .5) * H
    anim = a.get("anim", "breathe")
    t, p = s.t, s.p
    rot, sx, sy, skew = 0.0, 1.0, 1.0, 0.0
    if anim == "breathe":
        sy = 1 + .012 * math.sin(t * 3.1)
        skew = .012 * math.sin(t * 2.0)
    elif anim == "run":
        step = s.beat * math.pi * 2
        y -= abs(math.sin(step)) * h * .028
        rot = 2.2 * math.sin(step)
        skew = .035 * math.sin(step + 1.3)
        sy = 1 - .022 * abs(math.cos(step))
    elif anim == "limp":
        step = s.beat * math.pi
        y -= max(0, math.sin(step)) * h * .03
        rot = 4.0 * math.sin(step)
        skew = .05 * math.sin(step + 1.0)
        sy = 1 - .03 * max(0, math.cos(step))
    elif anim == "approach":
        skew = .03 * math.sin(s.beat * math.pi * 2 + 1.3); rot = 1.8 * math.sin(s.beat * math.pi * 2)
        k = g.ease_io(p); h *= g.lerp(.45, 1.12, k); y = g.lerp(y - H * .17, y + H * .03, k)
        y -= abs(math.sin(s.beat * math.pi * 2)) * h * .025
    elif anim == "leave":
        k = g.ease_out(p); h *= g.lerp(1.0, .4, k); y = g.lerp(y, y - H * .2, k)
    elif anim == "rise":
        k = g.ease_back(min(1, t / .55), 1.2); y += (1 - k) * 260; sy = g.lerp(.9, 1, min(1, k))
    elif anim == "dash":
        x = g.lerp(-.25 * W, a.get("x", .5) * W, g.ease_out(min(1, t / .7))) + p * 130
        y -= abs(math.sin(s.beat * math.pi * 2)) * h * .02
    elif anim == "tremble":
        x += 6 * math.sin(t * 41); sy = 1 + .006 * math.sin(t * 37)
    elif anim == "jump":
        y -= math.sin(min(1, p * 1.4) * math.pi) * h * .2
    elif anim == "pop":
        k = g.ease_back(min(1, t / .35)); h *= g.lerp(.82, 1, k)
    if ceiling := text_bottom(s):
        if s.cam:       # the title does not zoom with the world, so convert it into camera space
            ceiling = s.cam.fy + (ceiling - s.cam.fy - s.cam.dy) / s.cam.zoom
        h = min(h, max(260.0, y - ceiling - 16))
    if anim in ("dash",) and not over.get("silhouette"):
        for i in (3, 2, 1):   # motion echo
            spr.draw(c, x - i * 75, y, h, flip=a.get("flip", False), alpha=.14, sticker=False, shadow=False)
    kw = dict(flip=a.get("flip", False), rot=rot + a.get("rot", 0), sx=sx, sy=sy, skew=skew,
              sticker=a.get("sticker", True), shadow=a.get("shadow", True))
    kw.update(over)
    spr.draw(c, x, y, h, **kw)
    if anim in ("run", "approach", "dash", "limp"):
        for i in range(7):    # dust kicked up at the feet
            k = (s.beat * 2 + i / 7) % 1.0
            c.drawCircle(x - 40 - k * 220 + i * 9, y - 8 - k * 45, 10 + k * 34, g.paint("#F1D3A8", .28 * (1 - k)))

def grade(c, s: Scene):
    if part := s.params.get("particles"):
        g.particles(c, part, s.t, seed=s.seed)
    if flare := s.params.get("flare"):
        g.glow(c, flare[0] * W, flare[1] * H, 620 + 40 * s.pulse, "#FFD9A0", .42)
        g.rays(c, flare[0] * W, flare[1] * H, s.t, a=.06)
    g.vignette(c, s.params.get("vignette", .58))

def text_bottom(s: Scene) -> float:
    """Lowest pixel of the sky title, so characters can be sized to stay underneath it."""
    lines = s.params.get("text")
    if not lines:
        return 0.0
    width, max_size = s.params.get("text_w", 840), s.params.get("text_size", 220)
    sizes = [g.fit_size(l.lstrip("*").upper(), width, max_size) for l in lines]
    total = sum(v * 1.08 for v in sizes)
    if total > 560:
        sizes = [v * 560 / total for v in sizes]
    top = s.params.get("text_y", .13) * H
    if top > H * .5:          # title placed low (close-ups): no ceiling needed
        return 0.0
    return top + sum(v * 1.14 for v in sizes) - (sizes[-1] * .08)

def sky_text(c, s: Scene):
    lines = s.params.get("text")
    if not lines:
        return
    speed = s.params.get("reveal_beats", 2.0)
    reveal = 1.0 if speed <= 0 else g.clamp(s.beat / speed)
    top = s.params.get("text_y", .13) * H
    g.text_block(c, lines, W / 2, top, s.params.get("text_w", 840), max_size=s.params.get("text_size", 220),
                 fill=s.params.get("text_fill", "#FFF6E8"), accent=s.theme[4], reveal=reveal, max_height=560,
                 stroke=s.params.get("text_stroke"), stroke_w=20)


# ---------- templates ----------
@template("painted_hook", ["text"])
def painted_hook(c, s: Scene):
    """Frame 0: a question or claim painted onto the ground in perspective, tiny hero walking over it."""
    cam = camera(s, s.params.get("camera", "push"), 1.5, fy=H * .66)
    cam.zoom += .22 * (1 - g.ease_out(s.t / .55)) + .03 * s.pulse
    cam.dx += 7 * math.sin(s.t * 1.7)
    backdrop(c, s, cam, "road")
    c.save(); cam.apply(c, 1.0)
    q = s.params.get("quad", [[.34, .49], [.66, .49], [.85, .77], [.15, .77]])
    quad = [(x * W, y * H) for x, y in q]
    g.glow(c, W / 2, (quad[0][1] + quad[2][1]) / 2, 700, "#000000", 0)
    c.drawRect(skia.Rect(0, quad[0][1] - 60, W, H), g.paint("#000000", .18, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 80)))
    g.painted_text(c, s.params["text"], quad, accent=s.theme[4])
    g.crack(c, W * .12, quad[0][1], 700, 5, g.clamp(s.beat / 3))
    g.crack(c, W * .9, quad[0][1] + 150, 520, 9, g.clamp((s.beat - 1) / 3))
    if a := s.params.get("actor"):
        k = g.ease_in(s.p)
        draw_actor(c, s, {**a, "y": a.get("y", .5) + .16 * k, "h": a.get("h", .17) * (1 + .55 * k)})
    c.restore()
    grade(c, s)

@template("hero", [])
def hero(c, s: Scene):
    """The workhorse: painted world, one sticker-outlined hero, a camera move, optional sky title."""
    s.params.setdefault("jumps", 2)
    cam = camera(s, s.params.get("camera", "push"), s.params.get("strength", 1.0))
    s.cam = cam
    backdrop(c, s, cam)
    if s.params.get("rays"):
        g.rays(c, W / 2, H * .34, s.t, a=.10)
    if s.params.get("text_behind", True):
        sky_text(c, s)
    c.save(); cam.apply(c, 1.0)
    for a in s.params.get("actors", [s.params["actor"]] if "actor" in s.params else []):
        draw_actor(c, s, a)
    c.restore()
    grade(c, s)
    if not s.params.get("text_behind", True):
        sky_text(c, s)
    jump_flash(c, s)

@template("closeup", ["actor"])
def closeup(c, s: Scene):
    """Detail insert (eyes, knee, fist): crop of the character over a blurred world, slow crash zoom."""
    a = s.params["actor"]
    s.params.setdefault("jumps", 2)
    cam = camera(s, s.params.get("camera", "push"), 1.2)
    backdrop(c, s, cam, blur=9)
    spr = load_actor(a)
    fx, fy = s.params.get("focus", [.5, .25])          # point of the sprite to centre on
    zoom = s.params.get("zoom", 2.2) * (1 + .12 * g.ease_io(s.p) + .03 * s.pulse) * (1.0, 1.2, 1.08)[int(s.beat / s.params["jumps"]) % 3]
    height = H * .5 * zoom
    scale = height / (spr.h - 80)
    width = (spr.w - 80) * scale
    cx = W / 2 + (0.5 - fx) * width
    foot = H * .46 + (1 - fy) * height
    if s.params.get("shake"):
        cx += 9 * math.sin(s.t * 43); foot += 7 * math.cos(s.t * 53)
    spr.draw(c, cx, foot, height, flip=a.get("flip", False), shadow=False)
    grade(c, s)
    sky_text(c, s)
    jump_flash(c, s)

@template("word_slam", ["words", "actor"])
def word_slam(c, s: Scene):
    """One giant word per beat slams in behind the hero ("NEVER / GIVE / UP" in the references)."""
    words = s.params["words"]
    per = s.params.get("beats_per_word", 1.0)
    i = min(len(words) - 1, int(s.beat / per))
    since = s.t - i * per * s.spb
    cam = camera(s, "push", .8)
    backdrop(c, s, cam, "spotlight", blur=6)
    g.overlay(c, s.theme[0], .5)
    word = words[i].upper()
    size = g.fit_size(word, 880, 600)
    ghost = g.fit_size(word, 940, 300)
    for row in range(6):      # repeated outline words drifting in the background
        g.text(c, word, W / 2 + (row % 2 * 2 - 1) * s.t * 40, 360 + row * ghost * 1.02 + 120, ghost, "#000000",
               stroke="#FFFFFF", stroke_w=3, alpha=.09)
    k = g.ease_out(since / .18)
    sc = g.lerp(1.9, 1.0, k)
    c.save(); c.translate(W / 2, H * .34); c.scale(sc, sc)
    g.text(c, word, 0, size * .36, size, "#FFF8EE", shadow=.7, alpha=g.clamp(since / .06))
    c.restore()
    draw_actor(c, s, s.params["actor"])
    grade(c, s)
    g.overlay(c, "#FFFFFF", .55 * (1 - g.clamp(since / .14)))

@template("impact", ["actor"])
def impact(c, s: Scene):
    """Manga impact frame: cream field, red speed lines, black silhouette, flying debris."""
    bg, line = s.params.get("colors", ["#F5F0E2", "#B5121B"])
    s.params.setdefault("text_stroke", "#12060A")      # light titles need an edge on the cream field
    c.clear(g.col(bg))
    g.speed_lines(c, W / 2, H * .5, line, s.t)
    z = 1.0 + .18 * g.ease_out(s.p) + .02 * s.pulse
    c.save(); c.translate(W / 2, H * .55); c.scale(z, z); c.translate(-W / 2, -H * .55)
    a = s.params["actor"]
    draw_actor(c, s, {**a, "anim": "pop"}, silhouette="#0B0508", shadow=False)
    c.restore()
    for i in range(26):
        ang = i * 2.399; r = 260 + (i % 7) * 70 + s.t * 900
        c.save(); c.translate(W / 2 + math.cos(ang) * r, H * .52 + math.sin(ang) * r); c.rotate(s.t * 300 + i * 40)
        c.drawRect(skia.Rect(-14, -10, 14, 10), g.paint("#0B0508")); c.restore()
    sky_text(c, s)

@template("strobe", ["actor"])
def strobe(c, s: Scene):
    """Silhouette against colour fields that flip every beat (the montage before the climax)."""
    fields = s.params.get("colors", [["#E0481F", "#F59A45"], ["#F3D9B8", "#FBEBD3"], ["#5A0C10", "#B3261C"], ["#1B1140", "#4858AB"]])
    i = int(s.beat * s.params.get("rate", 1.0))
    top, bot = fields[i % len(fields)]
    g.linear(c, 0, 0, 0, H, [top, bot])
    for k in range(9):
        y = (k * 260 + s.t * 500) % (H + 300) - 150
        p = skia.Path(); p.moveTo(-20, y); p.cubicTo(W * .3, y - 90, W * .6, y + 90, W + 20, y - 20)
        p.lineTo(W + 20, y + 50); p.cubicTo(W * .6, y + 150, W * .3, y - 20, -20, y + 60); p.close()
        c.drawPath(p, g.paint("#FFFFFF", .09))
    actors = s.params.get("actors", [s.params["actor"]])
    a = actors[i % len(actors)]
    c.save(); z = 1 + .06 * s.pulse; c.translate(W / 2, H * .6); c.scale(z, z); c.translate(-W / 2, -H * .6)
    draw_actor(c, s, {**a, "anim": "run"}, silhouette="#12060A", shadow=False)
    c.restore()
    grade(c, s)
    sky_text(c, s)
    g.overlay(c, "#FFF3DC", .5 * s.pulse * (i % 2))

@template("counter", ["label", "to"])
def counter(c, s: Scene):
    """A number that makes effort measurable, on an LED board inside the world."""
    cam = camera(s, "push", .8)
    backdrop(c, s, cam, "stadium")
    g.overlay(c, "#05060C", .35)
    a, b = s.params.get("from", 0), s.params["to"]
    k = g.ease_io(g.clamp(s.t / (s.dur * s.params.get("count_portion", .65))))
    val = a + (b - a) * k
    n = int(round(val))
    fmt = s.params.get("format", "{:,}")
    shown = f"{n // 3600}:{n // 60 % 60:02d}:{n % 60:02d}" if fmt == "time" else fmt.format(n)
    board = skia.Rect(110, 300, W - 110, 760)
    c.drawRoundRect(board, 26, 26, g.paint("#0B0705", .96))
    c.drawRoundRect(board, 26, 26, g.paint("#6B5A45", 1, Style=skia.Paint.kStroke_Style, StrokeWidth=14))
    amber = "#FFB020"
    g.text(c, s.params["label"].upper(), W / 2, 420, g.fit_size(s.params["label"].upper(), 720, 92), amber)
    g.glow(c, W / 2, 590, 420, amber, .25 + .25 * (k >= 1) * s.pulse)
    g.text(c, shown, W / 2, 700, g.fit_size(shown, 700, 260), "#FFD24A")
    for y in range(312, 750, 9):   # LED scan lines
        c.drawRect(skia.Rect(120, y, W - 120, y + 2), g.paint("#000000", .28))
    if act := s.params.get("actor"):
        h_max = act.get("y", .82) * H - 790           # stay below the LED board
        c.save(); cam.apply(c, 1.0); draw_actor(c, s, {**act, "h": min(act.get("h", .3), h_max / H)}); c.restore()
    grade(c, s)

@template("sign", ["object", "sign"])
def sign(c, s: Scene):
    """The temptation to quit made physical: a giant object with a hand-painted sign."""
    cam = camera(s, "push", 1.6, fy=H * .35)
    backdrop(c, s, cam, "night", blur=3)
    g.overlay(c, "#0A1020", .25)
    c.save(); cam.apply(c, .85)
    obj = s.params["object"]
    sw = 5 * math.sin(s.t * 2.2)
    if obj == "bell":
        c.drawRect(skia.Rect(150, 260, 196, 1300), g.paint("#3A2718")); c.drawRect(skia.Rect(884, 260, 930, 1300), g.paint("#3A2718"))
        c.drawRect(skia.Rect(120, 250, 960, 310), g.paint("#4A3220"))
        c.save(); c.translate(W / 2, 310); c.rotate(sw)
        p = skia.Path(); p.moveTo(-90, 120); p.cubicTo(-190, 130, -170, 470, -300, 560); p.lineTo(300, 560); p.cubicTo(170, 470, 190, 130, 90, 120); p.cubicTo(60, 60, -60, 60, -90, 120); p.close()
        sh = skia.GradientShader.MakeLinear([(-300, 0), (300, 0)], [g.col("#6E4A0E"), g.col("#F7D36B"), g.col("#B98518"), g.col("#5A3A08")], [0, .38, .62, 1])
        c.drawPath(p, skia.Paint(AntiAlias=True, Shader=sh))
        c.drawPath(p, g.paint("#1B0F05", 1, Style=skia.Paint.kStroke_Style, StrokeWidth=10))
        c.drawRect(skia.Rect(-12, 30, 12, 110), g.paint("#2A1A08")); c.drawCircle(sw * 6, 610, 44, g.paint("#8A6212"))
        c.restore()
    else:   # stopwatch / clock
        cx, cy, r = W / 2, 700, 330
        c.drawCircle(cx, cy, r + 30, g.paint("#C9A24A")); c.drawCircle(cx, cy, r, g.paint("#F5EEDC"))
        c.drawRect(skia.Rect(cx - 45, cy - r - 100, cx + 45, cy - r - 20), g.paint("#C9A24A"))
        for i in range(60):
            a = i / 60 * 6.2832
            c.drawLine(cx + math.sin(a) * r * .86, cy - math.cos(a) * r * .86, cx + math.sin(a) * r * .95, cy - math.cos(a) * r * .95, g.paint("#20140C", 1, StrokeWidth=10 if i % 5 == 0 else 3))
        a = s.beat * .5236
        c.drawLine(cx, cy, cx + math.sin(a) * r * .75, cy - math.cos(a) * r * .75, g.paint("#C9141F", 1, StrokeWidth=16, StrokeCap=skia.Paint.kRound_Cap))
        c.drawCircle(cx, cy, 26, g.paint("#20140C"))
    lines = s.params["sign"]
    box = skia.Rect(250, 1070, 830, 1070 + 60 + 140 * len(lines))
    c.drawRoundRect(box, 18, 18, g.paint("#3A2718"))
    c.drawRoundRect(box, 18, 18, g.paint("#1B0F05", 1, Style=skia.Paint.kStroke_Style, StrokeWidth=9))
    g.text_block(c, lines, W / 2, 1085, 500, max_size=130, accent=s.theme[4])
    c.restore()
    if act := s.params.get("actor"):
        draw_actor(c, s, act)
    grade(c, s)
    sky_text(c, s)

@template("tape_finish", ["tape", "actor"])
def tape_finish(c, s: Scene):
    """The runner comes at the camera and breaks a printed finish tape on the beat."""
    cam = camera(s, "pull", .8)
    backdrop(c, s, cam, "stadium")
    brk = s.params.get("break_at", .55)
    a = {**s.params["actor"], "anim": "approach"}
    front = s.p >= brk
    c.save(); cam.apply(c, 1.0)
    if not front:
        draw_actor(c, s, a)
    y = s.params.get("tape_y", .66) * H
    label = s.params["tape"].upper()
    k = g.ease_out(g.clamp((s.p - brk) / .35))
    for side in (-1, 1):
        c.save()
        if front:
            c.translate(side * k * 520, k * 260); c.rotate(side * k * 24, W / 2 + side * 500, y)
        c.clipRect(skia.Rect(-600, 0, W / 2, H) if side < 0 else skia.Rect(W / 2, 0, W + 600, H))
        c.drawRect(skia.Rect(-60, y - 70, W + 60, y + 70), g.paint("#C9141F"))
        for dy in (-56, 56):
            c.drawLine(-60, y + dy, W + 60, y + dy, g.paint("#FFF3DC", .8, StrokeWidth=5))
        log = g.TEXT_LOG
        if front:
            g.TEXT_LOG = None          # the torn halves are meant to fly off screen
        g.text(c, label, W / 2, y + 40, g.fit_size(label, 860, 108), "#FFF8EE")
        g.TEXT_LOG = log
        c.restore()
    if front:
        draw_actor(c, s, a)
    c.restore()
    if front:
        g.particles(c, "confetti", s.t - brk * s.dur, seed=4)
        g.overlay(c, "#FFFFFF", .8 * (1 - g.clamp((s.p - brk) * s.dur / .25)))
    grade(c, s)
    sky_text(c, s)

@template("blackout", [])
def blackout(c, s: Scene):
    """The music drops out: black, a thin heartbeat of light, at most a few words."""
    c.clear(g.col("#020103"))
    a = math.exp(-((s.beat % 1.0)) * 4)
    g.glow(c, W / 2, H * .47, 120 + 340 * a, s.params.get("color", "#8A1F14"), .35 + .3 * a)
    y = H * .47
    p = skia.Path(); p.moveTo(60, y)
    head = s.p * (W + 200)
    for x in range(60, int(min(W - 60, head)), 6):
        d = (x % 420) - 210
        p.lineTo(x, y - 150 * math.exp(-(d / 14) ** 2) + 70 * math.exp(-((d - 30) / 14) ** 2))
    c.drawPath(p, g.paint("#FFF3DC", .85, Style=skia.Paint.kStroke_Style, StrokeWidth=5))
    sky_text(c, s)

@lru_cache(maxsize=8)
def _shot_module(path: str):
    spec = importlib.util.spec_from_file_location("story_shots", ROOT / path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

@template("shot", ["script", "name"])
def shot(c, s: Scene):
    """A hand-directed shot: params.script is the Short's shots.py, params.name a function in its SHOTS table."""
    _shot_module(s.params["script"]).SHOTS[s.params["name"]](c, s)
