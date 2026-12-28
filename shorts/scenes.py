"""Scene templates - the reusable story grammar of the engine.

Every template is `fn(art, t, d, scene) -> (canvas float32 RGB, mood)` where t is the
time inside the scene and d its duration. Templates only know art *slots*, so a new
story needs new art + new words, never new code.
"""
import cv2
import numpy as np

from . import fx, text
from .assets import blit, shadow
from .config import H, W
from .rig import breathe, warp

TEMPLATES = {}


def template(fn):
    TEMPLATES[fn.__name__] = fn
    return fn


def _run_pose(art, t, fps=9.0):
    phase = t * fps
    i = int(phase) % 4
    bob = -abs(np.sin(phase * np.pi / 2)) * 34
    return art.run()[i], bob, phase


def _scrolling_crowd(art, t, speed):
    """Endless crowd pan (mirrored tile), softened for depth of field."""
    wide = art.bg("stands")
    loop = np.concatenate([wide, wide[:, ::-1]], axis=1)
    offset = int(t * speed) % (W * 2)
    frame = np.take(loop, np.arange(offset, offset + W) % (W * 2), axis=1)
    return cv2.GaussianBlur(frame, (0, 0), 4.5).astype(np.float32)


@template
def hook_ground(art, t, d, sc):
    """Frame 0 is the thumbnail: giant question painted on the ground, hero broken far below it."""
    p = t / d
    c = fx.background(art, "track", zoom=1.02 + 0.05 * fx.ease(p), fy=0.6)
    fx.add_light(c, W / 2, 660, 620, (255, 190, 90), 0.55)
    fx.rays(c, W / 2, 660, t)
    text.painted_hook(c, sc["hook"], t, top=560, bottom=1210, top_w=640, bottom_w=1040)
    hero = art.poses()["kneel"]
    shadow(c, W / 2, 1655, 180)
    heave = warp(hero, breathe(t, 0.9, 0.035, 0.38) + [("rot", 0.55, 0.16, 0.2, 0.15, 5 * np.sin(t * 2.4))])
    blit(c, hero, W / 2, 1660, 420, img=heave)
    fx.particles(c, t, "dust", 80)
    return c, "warm"


@template
def flashback(art, t, d, sc):
    """Cold memory: hero alone under one lamp."""
    p = t / d
    z = 1.0 + 0.09 * fx.ease(p)
    c = fx.background(art, "tunnel", zoom=z, fx=0.55, fy=0.55)
    flick = 1.0 if (int(t * 17) % 23) else 0.7
    fx.add_light(c, 740, 330, 900, (255, 214, 150), 0.34 * flick)
    hero = art.poses()["sit"]
    shadow(c, 530, 1615, 330, 0.65)
    sigh = fx.ease(fx.clamp((t - 0.5) / 1.2))
    body = warp(hero, breathe(t, 0.45, 0.028, 0.45) + [("rot", 0.52, 0.17, 0.2, 0.17, -9 * sigh), ("move", 0.5, 0.2, 0.4, 0.25, 0, 0.018 * sigh)])
    blit(c, hero, 530, 1610, 700 * z, img=body, tint=(0.82, 0.9, 1.02))
    fx.particles(c, t, "dust", 55, seed=9)
    return c, "cold"


@template
def montage(art, t, d, sc):
    """Hard cuts on every beat: punch-ins that say 'years of work'."""
    beat = sc.get("beat", 0.63)
    k = int(t / beat)
    u = (t % beat) / beat
    punch = 1.14 - 0.12 * fx.ease_out(u * 2.2)
    shots = k % 3
    if shots == 0:
        c = fx.background(art, "tunnel", zoom=1.5 * punch, fx=0.7, fy=0.4)
        hero = art.poses()["sit"]
        blit(c, hero, 540, 1950, 1350 * punch, img=warp(hero, [("rot", 0.52, 0.17, 0.2, 0.17, -7)]), tint=(0.75, 0.85, 1.05))
        mood = "cold"
    elif shots == 1:
        c = fx.background(art, "track", blur=3, zoom=1.25, fy=0.7)
        pose, bob, _ = _run_pose(art, t, 8)
        shadow(c, 540, 1620, 280)
        blit(c, pose, 540 + 40 * u, 1620 + bob, 850 * punch)
        fx.speed_lines(c, t, 0.6)
        mood = "warm"
    else:
        c = fx.background(art, "stands", blur=6, dim=0.62, zoom=1.2)
        hero = art.poses()["start"]
        shadow(c, 540, 1560, 420)
        blit(c, hero, 540, 1565, 880 * punch, img=warp(hero, breathe(t, 1.2, 0.03, 0.4)))
        mood = "night"
    if u < 0.12:
        c += (0.12 - u) / 0.12 * 110
    fx.particles(c, t, "dust", 45, seed=21 + k)
    return c, mood


@template
def start_line(art, t, d, sc):
    """Coiled on the blocks, camera creeping in, heart thumping, then the gun."""
    p = t / d
    c = fx.background(art, "track", zoom=1.12 + 0.16 * fx.ease(p), fy=0.55)
    fx.rays(c, W / 2, 660, t, strength=0.1)
    hero = art.poses()["start"]
    go = fx.clamp((t - (d - 0.45)) / 0.45)
    thump = max(0, np.sin(t * 2 * np.pi * 1.6)) ** 8
    rise = fx.ease(fx.clamp((t - d * 0.5) / (d * 0.35)))
    body = warp(hero, breathe(t, 0.7, 0.02, 0.4) + [("move", 0.5, 0.62, 0.3, 0.25, 0, -0.05 * rise),
                                                    ("move", 0.5, 0.2, 0.3, 0.2, 0, -0.03 * rise)])
    size = 760 * (1 + 0.24 * p + 0.012 * thump + 1.3 * go ** 2)
    y = 1540 + 120 * p + 650 * go ** 2
    shadow(c, 540, y - 8, size * 0.5)
    blit(c, hero, 540, y, size, img=body)
    if go > 0:
        fx.speed_lines(c, t, go * 1.6, horizontal=False)
        c += 190 * fx.clamp(1 - (t - (d - 0.45)) / 0.14)  # gun flash
    fx.particles(c, t, "dust", 60, seed=5)
    return c, "warm"


@template
def running(art, t, d, sc):
    """Side-on sprint: scrolling crowd, floor streaks, run-cycle with motion ghosts."""
    p = t / d
    c = fx.camera(_scrolling_crowd(art, t, 620), zoom=1.14, fy=0.62)
    pose, bob, phase = _run_pose(art, t, 10.5)
    x = fx.lerp(330, 660, fx.ease(p))
    ground = 1590
    shadow(c, x, ground, 250, 0.6)
    for ghost in (2, 1):
        prev = art.run()[int(phase - ghost) % 4]
        blit(c, prev, x - ghost * 75, ground + bob, 830, opacity=0.16 / ghost, tint=(1.1, 0.85, 0.6))
    blit(c, pose, x, ground + bob, 830)
    fx.speed_lines(c, t, 0.9)
    fx.particles(c, t, "dust", 50, seed=8)
    return c, "gold"


@template
def injury(art, t, d, sc):
    """The snap: freeze, flash, red shockwave, slow push into the pain."""
    snap = sc.get("snap_at", 0.55)
    after = max(t - snap, 0)
    hit = t >= snap
    c = fx.background(art, "track", blur=2 + (6 if hit else 0), zoom=1.3, fy=0.66, dim=0.55 if hit else 1.0)
    if not hit:
        pose, bob, _ = _run_pose(art, t, 10.5)
        shadow(c, 540, 1600, 260)
        blit(c, pose, 420 + t * 220, 1600 + bob, 900)
        fx.speed_lines(c, t, 1.0)
        return c, "gold"
    hero = art.poses()["hurt"]
    z = 1 + 0.22 * fx.ease(after / (d - snap))
    sx, sy = fx.shake(t, 46 * max(0, 1 - after / 0.7) + 3)
    buckle = fx.ease(fx.clamp((after - 0.55) / 1.3))
    body = warp(hero, [("rot", 0.62, 0.17, 0.22, 0.17, 9 * buckle + 2 * np.sin(t * 9) * (1 - buckle)),
                       ("move", 0.5, 0.3, 0.55, 0.4, 0, 0.05 * buckle)])
    px, py = 540 + sx, 1590 + sy
    size = 870 * z
    shadow(c, px, py, 330, 0.7)
    blit(c, hero, px, py, size, img=body, rot=-5 * buckle)
    # pain point on the hamstring + expanding shockwaves
    hx, hy = px - size * 0.11, py - size * 0.42
    pulse = 0.65 + 0.35 * np.sin(after * 11)
    fx.add_light(c, hx, hy, 260, (255, 40, 20), 1.1 * pulse)
    for k in range(3):
        r = (after * 900 - k * 190)
        if 0 < r < 900:
            ring = np.zeros((H, W), np.uint8)
            cv2.circle(ring, (int(hx), int(hy)), int(r), 255, 9, cv2.LINE_AA)
            a = ring.astype(np.float32)[..., None] / 255 * (1 - r / 900)
            c[:] = c * (1 - a) + a * np.array([255, 235, 215], np.float32)
    if after < 0.1:
        c[:] = 255 - c * 0.6
    elif after < 0.3:
        c += 200 * (1 - (after - 0.1) / 0.2)
    if sc.get("sfx_word") and after < 1.25:
        text.stamp(c, sc["sfx_word"], after - 0.08, sc.get("sfx_word_y", 640), size=270)
    return c, "red"


@template
def closeup(art, t, d, sc):
    """Face fills the frame: breathing, trembling, wet eyes and a tear that keeps falling."""
    p = t / d
    c = fx.background(art, "stands", blur=11, dim=0.5, zoom=1.3 - 0.1 * p, fy=0.4)
    face = art.single("face")
    tremble = 0.5 * np.sin(t * 23) * fx.clamp(p * 1.4)
    ops = breathe(t, 0.8, 0.016, 0.82) + [("rot", 0.5, 0.4, 0.42, 0.34, 1.5 * np.sin(t * 1.3) + tremble * 0.4),
                                          ("move", 0.49, 0.54, 0.16, 0.06, 0, 0.004 * np.sin(t * 17))]
    img = warp(face, ops)
    size = 1500 * (1 + 0.13 * fx.ease(p))
    cy = 1150
    blit(c, face, W / 2, cy, size, img=img, anchor="center")
    s = size / face.body_h
    # wet-eye shimmer
    for k, (ex, ey) in enumerate(sc.get("glints", [(0.383, 0.247), (0.592, 0.243)])):
        glow = 0.35 + 0.3 * np.sin(t * 6 + k)
        fx.add_light(c, W / 2 + (ex - 0.5) * face.w * s, cy + (ey - 0.5) * face.h * s, 30, (255, 250, 240), glow)
    # tear drop travelling down the cheek
    u = (t * 0.55) % 1.0
    tx = W / 2 + (sc.get("tear_x", 0.376) - 0.5 + 0.006 * np.sin(u * 3)) * face.w * s
    ty = cy + (0.285 + 0.2 * u ** 1.6 - 0.5) * face.h * s
    drop = np.zeros((H, W), np.uint8)
    cv2.ellipse(drop, (int(tx), int(ty)), (11, 17), 0, 0, 360, 225, -1, cv2.LINE_AA)
    cv2.line(drop, (int(tx), int(ty - 70 * u - 8)), (int(tx), int(ty - 12)), 110, 5, cv2.LINE_AA)
    cv2.circle(drop, (int(tx - 3), int(ty - 4)), 4, 255, -1, cv2.LINE_AA)
    a = drop.astype(np.float32)[..., None] / 255 * 0.85
    c[:] = c * (1 - a) + a * np.array([215, 236, 255], np.float32)
    fx.add_light(c, 60, 700, 800, (255, 140, 40), 0.35)
    fx.particles(c, t, "dust", 40, seed=15)
    return c, "warm"


@template
def get_up(art, t, d, sc):
    """Refusal: from one knee to hobbling forward, one painful hop at a time."""
    split = d * 0.42
    c = fx.background(art, "track", zoom=1.18 + 0.1 * fx.ease(t / d), fy=0.62)
    fx.rays(c, W / 2, 690, t, strength=0.14)
    if t < split:
        hero = art.poses()["kneel"]
        push = fx.ease(t / split)
        body = warp(hero, breathe(t, 1.1, 0.03, 0.38) + [("rot", 0.55, 0.16, 0.22, 0.16, -14 * push),
                                                         ("move", 0.52, 0.3, 0.45, 0.35, 0.01, -0.07 * push)])
        shadow(c, 540, 1580, 300)
        blit(c, hero, 540, 1580, 900 * (1 + 0.04 * push), img=body, sy=1 + 0.05 * push)
    else:
        u = t - split
        hop = (u * 1.55) % 1.0
        lift = np.sin(hop * np.pi) * 80
        x = 430 + u * 95
        hero = art.poses()["hurt"]
        body = warp(hero, [("rot", 0.62, 0.17, 0.22, 0.17, 6 * np.sin(hop * 2 * np.pi)), ("sway", 0.02 * np.sin(u * 4.9))])
        land = max(0.0, 1 - hop / 0.16)
        shadow(c, x, 1610, 250 - lift, 0.6)
        blit(c, hero, x, 1610 - lift, 900, img=body, sy=1 - 0.07 * land, sx=1 + 0.05 * land, rot=-3 * np.sin(hop * np.pi))
        if u < 0.12:
            c += (0.12 - u) / 0.12 * 170
    fx.particles(c, t, "dust", 70, seed=18)
    return c, "gold"


@template
def stands_watch(art, t, d, sc):
    """Cut to the one person who can't just watch."""
    p = t / d
    c = fx.background(art, "stands", blur=3, zoom=1.15 + 0.08 * p, fx=0.4, fy=0.35)
    dad = art.mentor()["worried"]
    shock = fx.ease(fx.clamp((t - 0.35) / 0.3))
    body = warp(dad, breathe(t, 1.1, 0.02, 0.55) + [("rot", 0.5, 0.2, 0.3, 0.2, -5 * shock + 1.2 * np.sin(t * 12) * shock),
                                                    ("move", 0.3, 0.55, 0.2, 0.15, 0, -0.012 * np.sin(t * 9)),
                                                    ("move", 0.7, 0.55, 0.2, 0.15, 0, 0.012 * np.sin(t * 9))])
    size = 1150 * (1 + 0.16 * fx.ease(p))
    blit(c, dad, 540, 1930, size, img=body)
    fx.add_light(c, 900, 260, 700, (190, 210, 255), 0.35)
    fx.particles(c, t, "dust", 40, seed=23)
    return c, "night"


@template
def mentor_runs(art, t, d, sc):
    """Over the barrier: the rescuer sprints across frame with pumping limbs."""
    c = _scrolling_crowd(art, t, 520)
    dad = art.mentor()["run"]
    s = np.sin(t * 2 * np.pi * 2.3)
    body = warp(dad, [("limb", 0.22, 0.84, 0.24, 0.2, 0.45, 0.62, 16 * s),
                      ("limb", 0.8, 0.82, 0.22, 0.2, 0.55, 0.62, -16 * s),
                      ("limb", 0.14, 0.38, 0.17, 0.2, 0.42, 0.25, -12 * s),
                      ("limb", 0.88, 0.24, 0.16, 0.16, 0.6, 0.28, 12 * s),
                      ("rot", 0.62, 0.15, 0.2, 0.15, 2.5 * s)])
    x = fx.lerp(260, 640, fx.ease_out(t / d))
    bob = -abs(s) * 30
    shadow(c, x, 1590, 300, 0.6)
    blit(c, dad, x, 1590 + bob, 900, img=body, rot=3)
    fx.speed_lines(c, t, 1.1)
    fx.particles(c, t, "dust", 60, seed=26)
    return c, "gold"


@template
def walk_together(art, t, d, sc):
    """The money shot: two figures limping toward camera, crowd behind, light in front."""
    p = t / d
    c = fx.background(art, "track", zoom=1.3 - 0.22 * fx.ease(p), fy=0.55)
    fx.add_light(c, W / 2, 640, 720, (255, 196, 90), 0.6)
    fx.rays(c, W / 2, 640, t, strength=0.2)
    pair = art.single("together")
    step = np.sin(t * 2 * np.pi * 0.85)
    left, right = max(step, 0), max(-step, 0)
    body = warp(pair, [("move", 0.22, 0.86, 0.14, 0.17, 0, -0.028 * left),
                       ("move", 0.42, 0.88, 0.13, 0.16, 0, -0.028 * right),
                       ("move", 0.82, 0.86, 0.14, 0.17, 0, -0.012 * left),
                       ("scale", 0.28, 0.33, 0.24, 0.14, 1 + 0.015 * step, 1),
                       ("rot", 0.33, 0.1, 0.19, 0.11, 2.5 * step),
                       ("rot", 0.72, 0.17, 0.2, 0.12, 4 * np.sin(t * 2.1) - 2),
                       ("sway", 0.016 * step)])
    size = fx.lerp(820, 1250, fx.ease(p))
    ground = fx.lerp(1450, 1750, fx.ease(p))
    bob = -abs(step) * 22 - right * 18
    shadow(c, W / 2, ground, size * 0.36, 0.65)
    blit(c, pair, W / 2, ground + bob, size, img=body, rot=1.3 * step)
    fx.particles(c, t, "dust", 90, seed=31)
    return c, "gold"


@template
def embrace(art, t, d, sc):
    """Stillness after the storm: the hug, breathing together."""
    p = t / d
    c = fx.background(art, "stands", blur=12, dim=0.55, zoom=1.25 + 0.1 * p, fy=0.4)
    hug = art.single("hug")
    sob = np.sin(t * 9) * max(0, np.sin(t * 2.2))
    body = warp(hug, [("move", 0.3, 0.38, 0.2, 0.2, 0, 0.007 * sob),
                      ("scale", 0.68, 0.62, 0.3, 0.24, 1 + 0.018 * np.sin(t * 3.1), 1 + 0.01 * np.sin(t * 3.1)),
                      ("rot", 0.62, 0.2, 0.2, 0.18, -3 * fx.ease(p) + 1),
                      ("rot", 0.38, 0.34, 0.17, 0.17, 2.5 * np.sin(t * 1.7))])
    size = 1220 * (1 + 0.1 * fx.ease(p))
    blit(c, hug, 540, 1960, size, img=body, anchor="feet")
    fx.add_light(c, 1000, 640, 800, (255, 176, 70), 0.45)
    fx.particles(c, t, "dust", 70, seed=37)
    return c, "warm"


@template
def ovation(art, t, d, sc):
    """The whole stadium rises: camera sweeps up the crowd under confetti."""
    p = t / d
    jump = abs(np.sin(t * 2 * np.pi * 1.9))
    c = fx.background(art, "stands", zoom=1.45 - 0.3 * fx.ease(p), fx=fx.lerp(0.3, 0.62, p), fy=fx.lerp(0.62, 0.3, fx.ease(p)), dy=jump * 9)
    rng = np.random.default_rng(int(t * 9))
    for _ in range(7):  # camera flashes
        fx.add_light(c, rng.random() * W, 500 + rng.random() * 700, 90, (255, 255, 255), 0.9)
    fx.add_light(c, 130, 240, 640, (200, 215, 255), 0.4)
    fx.particles(c, t, "confetti", 150, seed=41)
    return c, "gold"


@template
def finish(art, t, d, sc):
    """Verdict vs truth: the official stamp, then the answer that beats it."""
    p = t / d
    c = fx.background(art, "track", zoom=1.05 + 0.08 * p, fy=0.6, dim=0.92)
    fx.add_light(c, W / 2, 660, 700, (255, 196, 90), 0.6)
    fx.rays(c, W / 2, 660, t, strength=0.18)
    pair = art.single("together")
    step = np.sin(t * 2 * np.pi * 0.6)
    body = warp(pair, [("sway", 0.013 * step), ("rot", 0.72, 0.17, 0.2, 0.12, 3 * step),
                       ("move", 0.22, 0.86, 0.14, 0.17, 0, -0.018 * max(step, 0))])
    size = 860 - 120 * fx.ease(p)
    shadow(c, W / 2, 1610, size * 0.36)
    blit(c, pair, W / 2, 1610 - abs(step) * 12, size, img=body)
    first, second = sc.get("stamp_at", 0.3), sc.get("answer_at", 1.7)
    if sc.get("stamp"):
        fade = 1 - fx.clamp((t - second) / 0.2)
        if fade > 0:
            text.stamp(c, sc["stamp"], t - first, 520, size=150)
    text.caption(c, sc.get("answer", ""), t - second, y=450, size=176)
    fx.particles(c, t, "confetti", 70, seed=44)
    return c, "gold"
