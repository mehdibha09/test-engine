"""Illustrated characters: clothed, cel-shaded, expressive people posed with two-bone IK.

A character is drawn with its origin on the ground between the feet; an adult is about 1000 units tall
(scale 0.7 -> 700 px). Poses are plain dicts so any two can be blended with `mix`.
"""
from __future__ import annotations
import math
from dataclasses import dataclass, replace

import skia

from . import gfx as g

INK = "#1A1420"


def P(x, y):
    return skia.Point(float(x), float(y))


def shade(hex_, k):
    """k < 0 darkens, k > 0 lightens."""
    h = hex_.lstrip("#")
    rgb = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    tgt = 255 if k > 0 else 0
    return "#%02x%02x%02x" % tuple(int(v + (tgt - v) * abs(k)) for v in rgb)


def capsule(a, b, ra, rb):
    """Tapered limb segment from a (radius ra) to b (radius rb)."""
    ax, ay, bx, by = *a, *b
    dx, dy = bx - ax, by - ay
    d = math.hypot(dx, dy) or 1e-3
    nx, ny = -dy / d, dx / d
    quad = skia.Path()
    quad.moveTo(ax + nx * ra, ay + ny * ra); quad.lineTo(bx + nx * rb, by + ny * rb)
    quad.lineTo(bx - nx * rb, by - ny * rb); quad.lineTo(ax - nx * ra, ay - ny * ra); quad.close()
    ends = skia.Path(); ends.addCircle(ax, ay, ra)
    out = skia.Op(quad, ends, skia.PathOp.kUnion_PathOp) or quad
    end2 = skia.Path(); end2.addCircle(bx, by, rb)
    return skia.Op(out, end2, skia.PathOp.kUnion_PathOp) or out


def union(*paths):
    out = paths[0]
    for p in paths[1:]:
        out = skia.Op(out, p, skia.PathOp.kUnion_PathOp) or out
    return out


def part(c, path, color, *, ink=11.0, light=(-14, -16), shadow=0.20):
    """Outline, flat fill and one cel shadow on the side away from the light."""
    if ink:
        c.drawPath(path, g.paint(INK, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=ink, StrokeJoin=skia.Paint.kRound_Join))
    c.drawPath(path, g.paint(color))
    if shadow:
        lit = skia.Path(); path.offset(light[0], light[1], lit)
        dark = skia.Op(path, lit, skia.PathOp.kDifference_PathOp)
        if dark:
            c.drawPath(dark, g.paint("#1B0B33", shadow))


def poly(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    return p


def ik(root, target, l1, l2, bend):
    """Middle joint and end point of a two-bone chain reaching for target."""
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = math.hypot(dx, dy) or 1e-3
    reach = min(d, l1 + l2 - 0.5)
    reach = max(reach, abs(l1 - l2) + 0.5)
    ux, uy = dx / d, dy / d
    a = (l1 * l1 - l2 * l2 + reach * reach) / (2 * reach)
    h = math.sqrt(max(0.0, l1 * l1 - a * a))
    mid = (root[0] + ux * a - uy * h * bend, root[1] + uy * a + ux * h * bend)
    return mid, (root[0] + ux * reach, root[1] + uy * reach)


@dataclass
class Look:
    skin: str = "#E7AE83"
    hair: str = "#3A2218"
    style: str = "short"            # short | pony
    top: str = "#8A5A3B"
    pants: str = "#3C4358"
    shoes: str = "#6B4A33"
    sole: str = "#2A1D16"
    shorts: bool = False
    sleeves: bool = True
    coat: str | None = None
    bib: str | None = None
    child: bool = False
    beard: bool = False
    worn: bool = False              # patched knees and a hole in the boot


DAD = Look(skin="#D99E74", hair="#4A3A34", top="#6F8198", pants="#404657", shoes="#6E4C36", beard=True, worn=True)
DAD_COAT = "#B9652F"                # warm rust: the one saturated thing he owns, then gives up
DAD_IN_COAT = replace(DAD, coat=DAD_COAT)
GIRL = Look(skin="#E9B08A", hair="#3B1F16", style="pony", top="#3FA7D6", pants="#2A3150", shoes="#8B8F9C",
            sole="#C9CCD4", child=True)
GIRL_RACE = replace(GIRL, top="#F4C430", pants="#26304F", shorts=True, sleeves=False, bib="7",
                    shoes="#F0323C", sole="#FFFFFF")


def dims(look: Look):
    if look.child:
        return dict(thigh=170, shin=170, torso=215, arm=122, fore=112, head=116, hipw=40, shw=56)
    return dict(thigh=245, shin=240, torso=300, arm=172, fore=158, head=106, hipw=52, shw=78)


def stand(look: Look, facing=1):
    d = dims(look)
    leg = d["thigh"] + d["shin"]
    return dict(hip=(0.0, -(leg - 6) - 30), lean=2.0, head=0.0,
                foot_n=(22.0, -30.0), foot_f=(-34.0, -30.0), toe_n=0.0, toe_f=0.0,
                hand_n=(16.0, d["arm"] + d["fore"] - 14), hand_f=(-8.0, d["arm"] + d["fore"] - 14),
                elbow_n=1.0, elbow_f=1.0, knee_n=-1.0, knee_f=-1.0)


def mix(a: dict, b: dict, k: float) -> dict:
    k = g.clamp(k)
    out = {}
    for key, va in a.items():
        vb = b[key]
        if key.startswith(("elbow", "knee")):
            out[key] = va if k < .5 else vb
        elif isinstance(va, tuple):
            out[key] = tuple(g.lerp(x, y, k) for x, y in zip(va, vb))
        else:
            out[key] = g.lerp(va, vb, k)
    return out


def gait(look: Look, phase: float, kind="run") -> dict:
    """One cycle = two steps. Locked to the beat by passing phase = beats (run) or beats/2 (walk)."""
    d, pose = dims(look), stand(look)
    run = kind == "run"
    duty, stride, lift = (.36, .42, .46) if run else (.6, .28, .12)
    leg = d["thigh"] + d["shin"]
    for side, off in (("n", 0.0), ("f", .5)):
        u = (phase + off) % 1.0
        if u < duty:
            k = u / duty
            x, y, toe = g.lerp(stride, -stride, k) * leg, -30.0, g.lerp(-14, 26 if run else 16, k ** 2)
        else:
            k = (u - duty) / (1 - duty)
            x = g.lerp(-stride, stride, g.ease_io(k)) * leg - (math.sin(k * math.pi) * .10 * leg if run else 0)
            y = -30 - math.sin(min(1, k * 1.18) * math.pi) ** 1.0 * lift * leg * (1.0 if k < .6 else .8)
            toe = g.lerp(55 if run else 18, -18, k)
        pose[f"foot_{side}"], pose[f"toe_{side}"] = (x, y), toe
    bob = abs(math.sin(2 * math.pi * phase + (.5 if run else 0)))
    pose["hip"] = (0.0, pose["hip"][1] + (34 if run else 14) - (34 if run else 14) * bob)
    swing = math.cos(2 * math.pi * phase)
    arm = d["arm"] + d["fore"]
    for side, sgn in (("n", -1), ("f", 1)):
        s = swing * sgn
        if run:
            pose[f"hand_{side}"] = (s * arm * .52 + 26, arm * (.42 - .20 * max(0, s)))
        else:
            pose[f"hand_{side}"] = (s * arm * .28, arm * .93 - abs(s) * 20)
    pose["lean"] = 13.0 if run else 6.0
    pose["head"] = -4.0 if run else 3.0
    return pose


def shoe(c, look: Look, ankle, toe_deg, f, far):
    base = shade(look.shoes, -.28) if far else look.shoes
    k = .84 if look.child else 1.0
    c.save(); c.translate(*ankle); c.scale(f * k, k); c.rotate(toe_deg)
    body = skia.Path()
    body.moveTo(-42, -22); body.cubicTo(-16, -34, 6, -24, 22, -14)
    body.cubicTo(62, -6, 92, -2, 94, 20); body.lineTo(94, 30); body.lineTo(-46, 30)
    body.cubicTo(-58, 4, -54, -14, -42, -22); body.close()
    part(c, body, base, ink=12)
    sole = skia.Path(); sole.addRRect(skia.RRect.MakeRectXY(skia.Rect(-50, 19, 97, 40), 10, 10))
    part(c, sole, shade(look.sole, -.15) if far else look.sole, ink=9, shadow=0)
    if look.sole == "#FFFFFF":            # the new pair: swoosh-free stripe and white laces
        for i in range(3):
            c.drawLine(2 + i * 15, -17 + i * 4, 14 + i * 15, -3 + i * 3, g.paint("#FFFFFF", 1, StrokeWidth=7, StrokeCap=skia.Paint.kRound_Cap))
        c.drawLine(-36, 8, 44, 14, g.paint("#FFFFFF", .9, StrokeWidth=8, StrokeCap=skia.Paint.kRound_Cap))
    elif look.worn:
        c.drawOval(skia.Rect(48, -2, 76, 14), g.paint("#120B08"))
        c.drawCircle(63, 7, 6, g.paint(shade(look.skin, -.1)))
    c.restore()


def hand(c, pos, color, f, r):
    p = skia.Path(); p.addCircle(pos[0], pos[1], r)
    t = skia.Path(); t.addCircle(pos[0] + f * r * .72, pos[1] - r * .45, r * .45)
    part(c, union(p, t), color, ink=10)


class Figure:
    """Solve a pose once, then draw it; `joints` lets props attach to hands and feet."""

    def __init__(self, look: Look, pose: dict, facing=1):
        self.look, self.pose, self.f = look, pose, facing
        d = self.d = dims(look)
        f = facing
        hx, hy = pose["hip"][0] * f, pose["hip"][1]
        lean = math.radians(pose["lean"]) * f
        self.hip = (hx, hy)
        self.neck = (hx + math.sin(lean) * d["torso"], hy - math.cos(lean) * d["torso"])
        self.legs, self.arms = {}, {}
        for side, dx in (("n", -f * 12), ("f", f * 16)):
            root = (hx + dx, hy)
            tx, ty = pose[f"foot_{side}"]
            self.legs[side] = (root, *ik(root, (tx * f, ty), d["thigh"], d["shin"], pose[f"knee_{side}"] * f))
        for side, dx in (("n", -f * 34), ("f", f * 30)):
            root = (hx + math.sin(lean) * d["torso"] * .84 + dx, hy - math.cos(lean) * d["torso"] * .84)
            tx, ty = pose[f"hand_{side}"]
            self.arms[side] = (root, *ik(root, (root[0] + tx * f, root[1] + ty), d["arm"], d["fore"], pose[f"elbow_{side}"] * f))
        ha = lean * .4 + math.radians(pose["head"]) * f
        up = d["head"] * .92
        self.head = (self.neck[0] + math.sin(ha) * up, self.neck[1] - math.cos(ha) * up)
        self.head_deg = math.degrees(ha)

    # ---- body parts ----
    def _leg(self, c, side, far):
        lk, (root, knee, ankle) = self.look, self.legs[side]
        w = .82 if lk.child else 1.0
        pants = shade(lk.pants, -.22) if far else lk.pants
        skin = shade(lk.skin, -.18) if far else lk.skin
        if lk.shorts:
            part(c, union(capsule(root, knee, 40 * w, 29 * w), capsule(knee, ankle, 28 * w, 18 * w)), skin)
            mid = (g.lerp(root[0], knee[0], .66), g.lerp(root[1], knee[1], .66))
            part(c, capsule(root, mid, 52 * w, 39 * w), pants)
            sock = (g.lerp(knee[0], ankle[0], .7), g.lerp(knee[1], ankle[1], .7))
            part(c, capsule(sock, ankle, 22 * w, 20 * w), "#E8E8EE" if not far else "#B9B9C6", ink=8)
        else:
            part(c, union(capsule(root, knee, 46 * w, 34 * w), capsule(knee, ankle, 34 * w, 27 * w)), pants)
            if lk.worn and not far:
                c.save(); c.translate(*knee); c.rotate(14)
                c.drawRect(skia.Rect(-24, -26, 24, 20), g.paint(shade(lk.pants, .22)))
                c.drawRect(skia.Rect(-24, -26, 24, 20), g.paint(INK, .8, Style=skia.Paint.kStroke_Style, StrokeWidth=4,
                                                              PathEffect=skia.DashPathEffect.Make([9, 8], 0)))
                c.restore()
        shoe(c, lk, ankle, self.pose[f"toe_{side}"], self.f, far)

    def _arm(self, c, side, far):
        lk, (root, elbow, wrist) = self.look, self.arms[side]
        w = .8 if lk.child else 1.0
        skin = shade(lk.skin, -.18) if far else lk.skin
        col = lk.coat or lk.top
        col = shade(col, -.22) if far else col
        fat = 1.22 if lk.coat else 1.0
        if lk.coat or lk.sleeves:
            hand(c, wrist, skin, self.f, 29 * w)
            end = (g.lerp(elbow[0], wrist[0], .9), g.lerp(elbow[1], wrist[1], .9))
            part(c, union(capsule(root, elbow, 34 * w * fat, 26 * w * fat), capsule(elbow, end, 26 * w * fat, 21 * w * fat)), col)
        else:
            part(c, union(capsule(root, elbow, 26 * w, 20 * w), capsule(elbow, wrist, 20 * w, 15 * w)), skin)
            mid = (g.lerp(root[0], elbow[0], .5), g.lerp(root[1], elbow[1], .5))
            part(c, capsule(root, mid, 32 * w, 26 * w), col)
            hand(c, wrist, skin, self.f, 27 * w)

    def _torso(self, c):
        lk, d, f = self.look, self.d, self.f
        hx, hy = self.hip
        ang = math.degrees(math.atan2(self.neck[0] - hx, hy - self.neck[1]))
        L, hw, sw = d["torso"], d["hipw"], d["shw"]
        c.save(); c.translate(hx, hy); c.rotate(ang); c.scale(f, 1)
        neck = capsule((4, -L + 8), (10, -L - 34), 27 if lk.child else 34, 25 if lk.child else 30)
        part(c, neck, lk.skin, ink=9)
        body = skia.Path()
        body.moveTo(-hw, 16)
        body.cubicTo(-hw - 8, -L * .35, -sw - 4, -L * .7, -sw + 8, -L + 16)
        body.cubicTo(-sw + 30, -L - 22, sw - 34, -L - 22, sw - 8, -L + 14)
        body.cubicTo(sw + 14, -L * .68, hw + 6, -L * .3, hw, 16)
        body.cubicTo(hw * .4, 44, -hw * .4, 44, -hw, 16); body.close()
        part(c, body, lk.top, light=(-22, -12))
        belt = poly([(-hw - 3, -14), (hw + 3, -14), (hw + 1, 22), (4, 46), (-hw - 1, 22)])
        part(c, belt, lk.pants, ink=8, shadow=.12)
        if lk.coat is None and lk.worn:            # thin shirt: collar and buttons
            c.drawPath(poly([(-14, -L - 4), (12, -L + 38), (30, -L - 6)], False),
                       g.paint(INK, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=7))
            for i in range(3):
                c.drawCircle(18, -L + 76 + i * 56, 6, g.paint("#C9D2E0"))
        if lk.bib:
            r = skia.Rect(-34, -L * .70, 44, -L * .30)
            c.drawRect(r, g.paint("#FFFFFF")); c.drawRect(r, g.paint(INK, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=6))
            c.save(); c.translate(5, 0); c.scale(f, 1)
            log, g.TEXT_LOG = g.TEXT_LOG, None
            g.text(c, lk.bib, 0, -L * .375, L * .30, INK)
            g.TEXT_LOG = log
            c.restore()
        if lk.coat:
            coat = skia.Path()
            coat.moveTo(-hw - 34, 128)
            coat.cubicTo(-hw - 10, -L * .3, -sw - 26, -L * .72, -sw + 2, -L + 2)
            coat.cubicTo(-sw + 30, -L - 40, sw - 30, -L - 40, sw, -L)
            coat.cubicTo(sw + 30, -L * .66, hw + 14, -L * .3, hw + 34, 128)
            coat.cubicTo(20, 146, -20, 146, -hw - 34, 128); coat.close()
            part(c, coat, lk.coat, light=(-26, -14))
            c.drawLine(24, -L + 40, 30, 136, g.paint(INK, .7, StrokeWidth=7))
            part(c, poly([(-34, -L - 8), (22, -L + 70), (6, -L - 24)]), shade(lk.coat, .28), ink=7, shadow=0)
            part(c, poly([(58, -L - 8), (22, -L + 70), (30, -L - 26)]), shade(lk.coat, .28), ink=7, shadow=0)
            for i in range(3):
                c.drawCircle(50, -L + 100 + i * 68, 11, g.paint("#3A2416"))
        c.restore()

    def _head(self, c, emo, t):
        lk, f, R = self.look, self.f, self.d["head"]
        c.save(); c.translate(*self.head); c.rotate(self.head_deg); c.scale(f * R / 110, R / 110)
        hair = lk.hair
        if lk.style == "pony":
            sway = math.sin(t * 10.5) * 16
            tail = skia.Path(); tail.moveTo(-70, -74)
            tail.cubicTo(-190, -110 + sway, -215, 0 + sway, -178, 92 + sway * 1.4)
            tail.cubicTo(-168, 30 + sway, -140, -16, -82, -26); tail.close()
            part(c, tail, hair)
            c.drawCircle(-86, -58, 20, g.paint("#F0323C"))
        face = skia.Path()
        face.moveTo(0, -112)
        face.cubicTo(64, -112, 108, -72, 110, -12)
        face.cubicTo(112, 52, 84, 112 if not lk.child else 104, 22, 116 if not lk.child else 104)
        face.cubicTo(-56, 116 if not lk.child else 104, -108, 62, -108, -2)
        face.cubicTo(-108, -68, -64, -112, 0, -112); face.close()
        nose = skia.Path(); nose.addOval(skia.Rect(88, -4, 134 if not lk.child else 122, 38))
        head = union(face, nose)
        part(c, head, lk.skin, ink=13, light=(-16, -14), shadow=.16)
        if lk.beard:
            jaw = skia.Path(); jaw.moveTo(-70, 40)
            jaw.cubicTo(-30, 66, 10, 54, 40, 56); jaw.cubicTo(70, 46, 96, 48, 108, 34)
            jaw.cubicTo(100, 92, 70, 116, 22, 116); jaw.cubicTo(-30, 116, -66, 90, -70, 40); jaw.close()
            stubble = skia.Op(jaw, face, skia.PathOp.kIntersect_PathOp)
            c.drawPath(stubble, g.paint(shade(hair, .05), .50))
        # eyes
        closed = emo in ("warm", "pain") or (math.fmod(t + .7, 2.9) < .11)
        wide = emo in ("surprised", "awe")
        for ex, sc in ((34, 1.0), (84, .86)):
            ey = -14
            if closed:
                arc = skia.Path(); up = -1 if emo == "warm" else 1
                arc.moveTo(ex - 18 * sc, ey); arc.quadTo(ex, ey + 18 * up, ex + 18 * sc, ey)
                c.drawPath(arc, g.paint(INK, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=10, StrokeCap=skia.Paint.kRound_Cap))
                continue
            h = 33 if wide else (22 if emo in ("determined", "sad", "cold") else 28)
            c.drawOval(skia.Rect(ex - 19 * sc, ey - h, ex + 19 * sc, ey + h * .85), g.paint("#FFFFFF"))
            c.drawOval(skia.Rect(ex - 19 * sc, ey - h, ex + 19 * sc, ey + h * .85),
                       g.paint(INK, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=6))
            py = ey + (7 if emo == "sad" else 0)
            c.drawCircle(ex + 6 * sc, py, 12.5 * sc, g.paint(INK))
            c.drawCircle(ex + 10 * sc, py - 5, 4.6, g.paint("#FFFFFF"))
        # brows
        inner, outer = {"sad": (-16, 6), "cold": (-14, 2), "determined": (14, -8), "pain": (-18, 8),
                        "surprised": (-16, -16), "awe": (-18, -12), "happy": (-6, -4), "warm": (-10, -2)}.get(emo, (0, 0))
        bp = g.paint(shade(hair, -.2), 1, Style=skia.Paint.kStroke_Style, StrokeWidth=14 if not lk.child else 10,
                     StrokeCap=skia.Paint.kRound_Cap)
        c.drawLine(14, -58 + outer, 50, -58 + inner, bp)
        c.drawLine(72, -58 + inner, 100, -58 + outer, bp)
        # mouth
        m = skia.Path()
        line = g.paint(INK, 1, Style=skia.Paint.kStroke_Style, StrokeWidth=9, StrokeCap=skia.Paint.kRound_Cap)
        if emo in ("happy", "awe"):
            m.moveTo(36, 48); m.quadTo(66, 62, 92, 44); m.quadTo(72, 96 if emo == "happy" else 90, 36, 48); m.close()
            c.drawPath(m, g.paint("#5A1620")); c.drawPath(m, line)
        elif emo in ("pain", "determined"):
            open_ = 30 if emo == "pain" else 18
            m.addRRect(skia.RRect.MakeRectXY(skia.Rect(44, 52, 88, 52 + open_), 12, 12))
            c.drawPath(m, g.paint("#5A1620")); c.drawRect(skia.Rect(50, 53, 82, 60), g.paint("#FFFFFF")); c.drawPath(m, line)
        elif emo == "surprised":
            c.drawOval(skia.Rect(50, 48, 80, 82), g.paint("#5A1620")); c.drawOval(skia.Rect(50, 48, 80, 82), line)
        elif emo in ("sad",):
            m.moveTo(44, 70); m.quadTo(66, 52, 88, 66); c.drawPath(m, line)
        elif emo == "cold":
            m.moveTo(42, 64)
            for i in range(1, 7):
                m.lineTo(42 + i * 8, 64 + (5 if i % 2 else -5) * (1 if int(t * 24) % 2 else -1))
            c.drawPath(m, line)
        elif emo in ("warm", "soft"):
            m.moveTo(42, 56); m.quadTo(66, 76, 90, 54); c.drawPath(m, line)
        else:
            m.moveTo(48, 62); m.quadTo(68, 66, 86, 60); c.drawPath(m, line)
        if emo in ("cold",):
            c.drawCircle(116, 26, 22, g.paint("#E2555B", .55))
        if lk.child or emo in ("warm", "happy", "cold"):
            c.drawOval(skia.Rect(-6, 16, 40, 40), g.paint("#E8606A", .32))
        # hair and ear
        cap = skia.Path()
        if lk.style == "pony":
            cap.moveTo(-108, 30); cap.cubicTo(-140, -80, -70, -136, 8, -132)
            cap.cubicTo(86, -132, 122, -86, 112, -44); cap.cubicTo(78, -50, 46, -66, 34, -90)
            cap.cubicTo(20, -58, -20, -46, -46, -40); cap.cubicTo(-52, 0, -74, 34, -108, 30); cap.close()
        else:
            cap.moveTo(-108, 22); cap.cubicTo(-134, -70, -78, -130, 2, -130)
            cap.cubicTo(70, -138, 118, -100, 108, -62); cap.cubicTo(70, -76, 20, -74, -18, -62)
            cap.cubicTo(-34, -36, -40, -18, -44, 6); cap.cubicTo(-60, -26, -84, -10, -108, 22); cap.close()
        part(c, cap, hair, ink=11)
        ear = skia.Path(); ear.addOval(skia.Rect(-58, -18, -18, 34))
        part(c, ear, shade(lk.skin, -.06), ink=8, shadow=.1)
        c.restore()

    def draw(self, c, x, y, scale=1.0, emo="neutral", t=0.0, *, shadow=0.34, rim=None, alpha=1.0):
        c.save(); c.translate(x, y); c.scale(scale, scale)
        if shadow:
            c.drawOval(skia.Rect(-150 + self.hip[0] * .6, -16, 150 + self.hip[0] * .6, 26),
                       g.paint("#05030C", shadow, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12)))
        layered = rim is not None or alpha < 1
        if layered:
            p = skia.Paint(Alphaf=alpha)
            if rim is not None:     # soft coloured back-light separates the hero from a busy set
                p.setImageFilter(skia.ImageFilters.DropShadow(0, 0, 14, 14, g.col(rim, .9)))
            c.saveLayer(skia.Rect(-620, -1350, 620, 120), p)     # bounded: a full-frame layer is far slower
        self._arm(c, "f", True); self._leg(c, "f", True)
        self._leg(c, "n", False); self._torso(c)
        self._head(c, emo, t)
        self._arm(c, "n", False)
        if layered:
            c.restore()
        c.restore()
        return self

    def world(self, pt, x, y, scale):
        return (x + pt[0] * scale, y + pt[1] * scale)


def coat_item(c, x, y, scale=1.0, sway=0.0, tag=None, hanger=True, t=0.0):
    """The rust coat on its own (hanging in a window, carried, handed over)."""
    c.save(); c.translate(x, y); c.rotate(sway); c.scale(scale, scale)
    if hanger:
        c.drawPath(poly([(-110, 44), (0, -6), (110, 44)], False),
                   g.paint("#C9A24A", 1, Style=skia.Paint.kStroke_Style, StrokeWidth=14, StrokeJoin=skia.Paint.kRound_Join))
        c.drawArc(skia.Rect(-18, -46, 18, -6), 90, -260, False, g.paint("#C9A24A", 1, Style=skia.Paint.kStroke_Style, StrokeWidth=10))
    col = DAD_COAT
    for s in (-1, 1):
        part(c, capsule((s * 92, 60), (s * 142, 300), 42, 30), shade(col, -.08))
    body = skia.Path(); body.moveTo(-104, 36)
    body.cubicTo(-60, 4, -36, 16, 0, 58); body.cubicTo(36, 16, 60, 4, 104, 36)
    body.lineTo(128, 410); body.cubicTo(40, 436, -40, 436, -128, 410); body.close()
    part(c, body, col, light=(-28, -10))
    c.drawLine(0, 62, 0, 418, g.paint(INK, .7, StrokeWidth=7))
    for s in (-1, 1):
        part(c, poly([(s * 46, 16), (s * 82, 92), (s * 6, 112), (0, 60)]), shade(col, .28), ink=7, shadow=0)
        c.drawRoundRect(skia.Rect(s * 70 - 30, 272, s * 70 + 30, 290), 6, 6, g.paint(shade(col, -.3)))
    for i in range(3):
        c.drawCircle(24, 158 + i * 76, 12, g.paint("#3A2416"))
    if tag:
        c.save(); c.translate(100, 92); c.rotate(10 + math.sin(t * 3) * 5)
        c.drawLine(-22, -30, 14, 10, g.paint("#EFE7D6", 1, StrokeWidth=4))
        part(c, poly([(-6, 26), (22, 0), (112, 0), (112, 62), (22, 62), (-6, 38)]), "#FFF3D0", ink=8, shadow=0)
        log, g.TEXT_LOG = g.TEXT_LOG, None
        g.text(c, tag, 64, 49, 52, "#B3202A")
        g.TEXT_LOG = log
        c.restore()
    c.restore()
