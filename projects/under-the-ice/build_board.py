"""Art direction of "Under the Ice". Run `python projects/under-the-ice/build_board.py` to rewrite short.json.

Same subject and story beats as the studied reference (two sides of a mind trapped under a frozen lake);
original characters, names, lantern device, staging, titles and ending."""
import json
from pathlib import Path

SCALE = 1.25
scenes = []


def k(p, x, y, pose, **kw):
    return [p, x, y, pose] + ([kw] if kw else [])


def who(name, keys, **kw):
    return {"who": name, "scale": SCALE, "keys": keys, **kw}


def snd(type_, at=0.0, gain=1.0, **kw):
    return {"type": type_, "at": at, "gain": gain, **kw}


def shot(id_, beats, set_, actors, *, under=None, music="full", sounds=(), transition="cut", **params):
    under = set_ == "under" if under is None else under
    if set_ == "surface":
        params.setdefault("moon", [820, 560])
    scenes.append({"id": id_, "template": "stage", "beats": beats, "transition": transition, "music": music,
                   "muffle": under, "sounds": list(sounds), "params": {"set": set_, "actors": actors, **params}})


def title(lines, frm=0, to=1e6, y=300, size=150, **kw):
    return {"lines": lines, "from": frm, "to": to, "y": y, "size": size, **kw}


def hits(x, y, frm=0, every=1.0, before=0, shake=22):
    return {"type": "hits", "x": x, "y": y, "from": frm, "every": every, "before": before, "shake": shake}


# ------------------------------------------------------------------ 1. the run (hook)
shot("run", 5, "surface",
     [who("calm", [k(0, 560, 1230, "run", ease="lin"), k(1, 800, 1230, "run")], lantern=True),
      who("rage", [k(0, 280, 1250, "run", ease="lin"), k(1, 540, 1245, "run")])],
     cam=[[0, 500, 1130, 1.42], [1, 650, 1120, 1.16]],
     scroll=900,
     fx=[{"type": "trail", "x0": 250, "x1": 540, "y": 1462}] +
        [{"type": "shards", "x": 250 + 65 * i, "y": 1450, "at": i, "n": 22, "speed": 850, "size": 42, "seed": 8 + i} for i in range(5)],
     shake=[[0, 22], [2, 16], [4, 20]],
     titles=[title(["THE ICE BREAKS.", "*WHO GETS OUT?"], y=240, size=135, instant=True)],
     sounds=[snd("crack"), snd("footsteps", 0, 1.4), snd("crack", 2, .8), snd("wind", 0, .7)])

# ------------------------------------------------------------------ 2. the fall
shot("fall", 3, "surface",
     [who("calm", [k(0, 700, 1230, "ready", mood="worried"), k(.45, 720, 1235, "look_up", mood="shock"), k(1, 770, 1640, "tumble", mood="shock", roll=25)],
          lantern=True, waterline=1490),
      who("rage", [k(0, 440, 1245, "ready", mood="angry"), k(.45, 420, 1250, "tumble", mood="shock"), k(1, 370, 1680, "tumble", mood="shock", roll=-35)],
          waterline=1490)],
     cam=[[0, 570, 1180, 1.3], [1, 560, 1300, 1.45]],
     fx=[{"type": "hole", "x": 565, "y": 1490, "rx": 330, "ry": 80},
         {"type": "slab", "x": 330, "y": 1500, "w": 310, "h": 120, "a0": 0, "a1": -30, "at": 1.2, "beats": 1.4},
         {"type": "slab", "x": 830, "y": 1500, "w": 300, "h": 120, "a0": 0, "a1": 34, "at": 1.2, "beats": 1.4},
         {"type": "crack", "x": 570, "y": 1470, "len": 520, "at": 0, "grow": .5, "squash": .3, "width": 11},
         {"type": "shards", "x": 560, "y": 1470, "at": 1.3, "n": 30, "speed": 900},
         {"type": "shards", "x": 560, "y": 1490, "at": 2.3, "n": 26, "speed": 800, "seed": 11}],
     shake=[[0, 24], [1.3, 40], [2.3, 30]],
     sounds=[snd("crack", 0, 1.2), snd("crack", 1.2, 1.3), snd("shatter", 1.3), snd("impact", 1.3)])

# ------------------------------------------------------------------ 3. plunge, and the lid shuts
shot("plunge", 4, "under",
     [who("calm", [k(0, 660, 800, "tumble", roll=30, mood="shock"), k(.55, 720, 1170, "sink", mood="shock"), k(1, 710, 1130, "tread", mood="worried")], lantern=True, tag=False),
      who("rage", [k(0, 400, 760, "tumble", roll=-50, mood="shock"), k(.6, 350, 1190, "sink", mood="shock"), k(1, 345, 1130, "tread", mood="angry")], tag=False)],
     cam=[[0, 540, 940, 1.3], [1, 540, 1040, 1.12]], gap=[540, 300, .9],
     fx=[{"type": "ice_over", "x": 540, "rx": 300, "at": 2, "secs": .65},
         {"type": "bubbles", "x": 420, "y": 1000, "n": 46, "spread": 190, "rise": 340, "size": 30, "life": 1.7, "at": 0},
         {"type": "bubbles", "x": 700, "y": 960, "n": 40, "spread": 170, "rise": 380, "size": 26, "life": 1.6, "seed": 5, "at": .2}],
     screen_fx=[{"type": "flash", "at": 0, "color": "#DDF6FF", "secs": .45}],
     shake=[[0, 34], [3.2, 26]],
     sounds=[snd("splash", 0, 1.2), snd("bubbles", .1, 1.2), snd("boom", 3.2, .9)])

# ------------------------------------------------------------------ 4. trapped
shot("trapped", 4, "under",
     [who("calm", [k(0, 720, 1130, "tread", mood="worried"), k(1, 700, 1115, "tread", mood="worried")], lantern=True, air=[1, .9]),
      who("rage", [k(0, 340, 1130, "tread", mood="angry"), k(1, 370, 1110, "look_up", mood="angry")], air=[1, .86])],
     cam=[[0, 540, 1030, 1.14], [1, 540, 990, 1.34]],
     titles=[title(["*NO WAY OUT."], y=320, size=190)],
     sounds=[snd("heartbeat", 0, .9), snd("heartbeat", 2, .9), snd("bubbles", 1, .5)])

# ------------------------------------------------------------------ 5. calm notices a light
shot("notice", 3, "under",
     [who("calm", [k(0, 640, 1120, "tread"), k(.45, 650, 1110, "lift"), k(1, 670, 1105, "lift")], lantern=True, air=[.9, .84])],
     cam=[[0, 660, 990, 1.85], [.4, 690, 985, 1.8], [1, 850, 950, 1.55]], thin=[1140, 760, .9],
     sounds=[snd("bell", .6, .8), snd("gasp", .2, .5)])

# ------------------------------------------------------------------ 6. they split
shot("split", 3, "under",
     [who("calm", [k(0, 660, 1110, "swim"), k(1, 1050, 1040, "swim")], lantern=True, air=[.84, .78]),
      who("rage", [k(0, 340, 1120, "look_up", mood="angry"), k(1, 360, 1090, "ready", mood="angry")], air=[.86, .8])],
     cam=[[0, 540, 1010, 1.12], [1, 570, 1000, 1.16]], thin=[1140, 760, .9], red=[0, .15], red_at=[360, 740],
     sounds=[snd("whoosh", 0, 1.1), snd("bubbles", 0, .6)])

# ------------------------------------------------------------------ 7. rage: first punches
shot("punch1", 5, "under",
     [who("rage", [k(0, 470, 1090, "look_up", mood="angry"), k(.13, 470, 1088, "punch", mood="angry"), k(1, 478, 1080, "punch", mood="angry")], air=[.8, .62])],
     cam=[[0, 520, 960, 1.45], [1, 540, 915, 1.75]], red=[.15, .55], red_at=[540, 780], flicker=True,
     fx=[hits(545, 790, frm=1)],
     titles=[title(["ONE", "*FIGHTS."], frm=1, y=1140, size=170, accent="#FF5A4C")],
     sounds=[snd("punch", 1), snd("punch", 2), snd("punch", 3), snd("punch", 4), snd("crack", 4, .5)])

# ------------------------------------------------------------------ 8. calm: searching
shot("search", 4, "under",
     [who("calm", [k(0, 160, 1050, "swim", ease="lin"), k(1, 760, 1010, "swim")], lantern=True, air=[.74, .6])],
     cam=[[0, 330, 960, 1.4], [1, 800, 940, 1.4]], thin=[1100, 740, .7],
     titles=[title(["ONE", "*LOOKS."], y=1140, size=170)],
     sounds=[snd("whoosh", 0, .7), snd("whoosh", 2, .7), snd("bubbles", .5, .5)])

# ------------------------------------------------------------------ 9. rage: harder
shot("punch2", 4, "under",
     [who("rage", [k(0, 478, 1080, "punch", mood="angry"), k(1, 484, 1074, "punch", mood="angry")], air=[.56, .42])],
     cam=[[0, 560, 880, 2.05], [1, 540, 900, 1.6]], red=[.55, .8], red_at=[550, 780], flicker=True,
     fx=[hits(550, 790, frm=0, before=4, shake=30)], shake=[[0, 20]],
     sounds=[snd("punch", i, 1.1) for i in range(4)] + [snd("crack", 2, .6)])

# ------------------------------------------------------------------ 10. calm: the old hole has refrozen
shot("frozen", 5, "under",
     [who("calm", [k(0, 270, 1130, "swim"), k(.42, 560, 1085, "lift", mood="worried"), k(.6, 575, 1065, "push_up", mood="worried"),
                   k(.82, 575, 1062, "push_up", mood="shock"), k(1, 560, 1095, "float", mood="worried")], lantern=True, air=[.56, .42], ik=[{"side": "f", "from": .52, "to": .86, "ramp": .1, "target": [650, 800]}])],
     cam=[[0, 500, 980, 1.3], [1, 620, 920, 1.62]], gap=[640, 240, .5],
     fx=[{"type": "crack", "x": 650, "y": 790, "len": 150, "at": 3, "squash": .6, "width": 7, "color": "#0B2C46", "spread": 3.14, "base": 3.14},
         {"type": "shards", "x": 650, "y": 800, "at": 3, "n": 9, "speed": 340, "size": 20, "gravity": 500}],
     titles=[title(["FROZEN", "*SHUT."], frm=3, y=1190, size=140)], shake=[[3, 14]],
     sounds=[snd("impact", 3, .5), snd("gasp", 3.5, .7)])

# ------------------------------------------------------------------ 11. from above: nobody can see him
shot("above", 3, "surface", [], under=True, music="low",
     cam=[[0, 540, 1150, 1.0], [1, 540, 1260, 1.3]], moon=[760, 560],
     ghosts=[{"who": "calm", "from_": [500, 1390], "to": [545, 1360], "pose": "push_up", "roll": 20, "scale": 1.2, "alpha": .62, "glow": .7}],
     fx=[{"type": "crack", "x": 600, "y": 1270, "len": 190, "at": -9, "squash": .35, "width": 5}],
     sounds=[snd("wind", 0, 1.4), snd("heartbeat", 1, .8)])

# ------------------------------------------------------------------ 12. accelerating cross-cut
shot("punch3", 3, "under",
     [who("rage", [k(0, 484, 1074, "punch", mood="angry"), k(1, 490, 1068, "punch", mood="angry")], air=[.38, .28])],
     cam=[[0, 500, 960, 1.35], [1, 520, 930, 1.55]], red=[.75, .9], red_at=[550, 780], flicker=True,
     fx=[hits(556, 790, frm=0, before=8, shake=30)], sounds=[snd("punch", i, 1.15) for i in range(3)])

shot("fading1", 3, "under",
     [who("calm", [k(0, 575, 1065, "push_up", mood="worried"), k(.5, 575, 1075, "float", mood="worried"), k(1, 575, 1060, "push_up", mood="worried")],
          lantern=True, power=.75, air=[.3, .2])],
     cam=[[0, 610, 960, 1.75], [1, 610, 945, 1.95]], gap=[640, 240, .45],
     sounds=[snd("heartbeat", 0, 1.1), snd("heartbeat", 1.5, 1.1), snd("impact", 2.4, .35)])

shot("punch4", 2, "under",
     [who("rage", [k(0, 490, 1068, "punch", mood="angry"), k(1, 494, 1064, "punch", mood="angry")], air=[.26, .2])],
     cam=[[0, 575, 870, 2.35], [1, 565, 870, 2.55]], red=[.9, 1], red_at=[550, 780], flicker=True,
     fx=[hits(562, 790, frm=0, every=.5, before=11, shake=30)], sounds=[snd("punch", i / 2, 1.1) for i in range(4)] + [snd("crack", 1, .8)])

shot("fading2", 3, "under",
     [who("calm", [k(0, 580, 1080, "float", mood="worried"), k(.55, 590, 1120, "limp", mood="closed"), k(1, 600, 1180, "limp", mood="out")],
          lantern=True, power=.5, air=[.16, .03], breath=False)],
     cam=[[0, 600, 1050, 1.6], [1, 600, 1100, 1.45]], music="low", dim=[0, .25],
     fx=[{"type": "bubbles", "x": 640, "y": 1010, "n": 14, "size": 17, "rise": 250, "life": 1.6, "at": 1}],
     sounds=[snd("heartbeat", 0, 1.2), snd("heartbeat", 2, 1.0), snd("bubbles", 1, .7)])

shot("lastswing", 2, "under",
     [who("rage", [k(0, 496, 1090, "look_up", mood="worried"), k(.5, 490, 1110, "ready", mood="angry"), k(1, 494, 1064, "punch", mood="angry")], air=[.14, .08])],
     cam=[[0, 520, 990, 1.5], [1, 540, 920, 1.85]], red=[.8, 1], red_at=[550, 780],
     fx=[hits(562, 790, frm=9, before=13)],
     sounds=[snd("riser", 2, 1.5)])

# ------------------------------------------------------------------ 13. THE BREAK (music drop)
shot("break", 4, "under",
     [who("rage", [k(0, 500, 1060, "punch", mood="angry"), k(.22, 525, 960, "push_up", mood="angry"), k(1, 560, 560, "push_up", mood="angry")], air=[.08, .08], tag=False)],
     under=False, music="drop",
     cam=[[0, 550, 890, 1.55], [.35, 550, 900, 1.12], [1, 550, 830, 1.2]], gap=[565, 250, 1.0], red=[.8, 0], red_at=[550, 780],
     fx=[{"type": "shards", "x": 565, "y": 750, "at": 0, "n": 46, "speed": 1100, "size": 66, "gravity": 900},
         {"type": "shards", "x": 565, "y": 770, "at": .5, "n": 26, "speed": 700, "size": 40, "seed": 12, "gravity": 700},
         {"type": "bubbles", "x": 565, "y": 1000, "n": 36, "spread": 160, "size": 24, "rise": 300, "at": .2}],
     screen_fx=[{"type": "flash", "at": 0, "secs": .4, "a": .78}],
     shake=[[0, 70], [1, 30]], bloom=.8,
     titles=[title(["RAGE", "*BREAKS IT."], frm=.5, y=1130, size=185, accent="#FF5A4C")],
     sounds=[snd("boom", 0, 1.4), snd("shatter", 0, 1.5), snd("crack", 0, 1.3), snd("splash", 1, .8)])

# ------------------------------------------------------------------ 14. out
shot("out", 5, "surface",
     [who("rage", [k(0, 340, 1500, "push_up", mood="shock"), k(.2, 370, 1230, "push_up", mood="shock"), k(.45, 520, 1340, "drag", mood="closed", roll=4),
                   k(.76, 690, 1350, "drag", mood="closed"), k(1, 650, 1320, "kneel", mood="worried")], waterline=1500, dim=.02)],
     cam=[[0, 420, 1200, 1.55], [1, 600, 1220, 1.3]],
     fx=[{"type": "hole", "x": 330, "y": 1500, "rx": 200, "ry": 62},
         {"type": "shards", "x": 340, "y": 1470, "at": 0, "n": 34, "speed": 1000},
         {"type": "shards", "x": 340, "y": 1470, "at": .4, "n": 20, "speed": 700, "seed": 9}],
     shake=[[0, 36]],
     sounds=[snd("splash", 0, 1.0), snd("gasp", .2, 1.4), snd("gasp", 2.4, .9), snd("wind", 0, .8)])

# ------------------------------------------------------------------ 15. the light under the ice
shot("light", 5, "surface",
     [who("rage", [k(0, 560, 1310, "kneel", mood="closed"), k(.3, 560, 1310, "kneel", mood="closed"), k(.5, 560, 1310, "kneel_look", mood="shock"),
                   k(1, 575, 1315, "kneel_look", mood="worried")], tag=False)],
     cam=[[0, 560, 1240, 1.35], [.45, 620, 1300, 1.45], [1, 710, 1450, 1.65]],
     ghosts=[{"who": "calm", "from_": [790, 1560], "to": [810, 1650], "pose": "limp", "roll": 62, "scale": .95, "alpha": .68, "glow": .9}],
     titles=[title(["HE'S STILL", "*DOWN THERE."], frm=2, y=230, size=130)],
     sounds=[snd("gasp", .3, .8), snd("heartbeat", 1.6, 1.2), snd("heartbeat", 3.2, 1.2), snd("bell", 2, .6)])

# ------------------------------------------------------------------ 16. he goes back
shot("goback", 2, "surface",
     [who("rage", [k(0, 600, 1300, "kneel_look", mood="angry"), k(.3, 580, 1290, "lift", mood="angry"), k(.5, 620, 1330, "reach_down", mood="angry"),
                   k(1, 620, 1335, "reach_down", mood="angry")],
          ik=[{"side": "f", "from": .36, "ramp": .14, "target": [775, 1475]}])],
     cam=[[0, 680, 1340, 1.75], [1, 700, 1380, 1.95]],
     fx=[{"type": "crack", "x": 780, "y": 1490, "len": 340, "at": 1, "grow": .2, "squash": .35, "width": 11},
         {"type": "shards", "x": 780, "y": 1480, "at": 1, "n": 24, "speed": 800}],
     shake=[[1, 45]],
     sounds=[snd("impact", 1, 1.2), snd("shatter", 1, 1.0), snd("splash", 1.2, .7)])

# ------------------------------------------------------------------ 17. the hand
shot("grab", 7, "under",
     [who("rage", [k(0, 420, 560, "dive", mood="worried"), k(.3, 490, 745, "dive", mood="worried"), k(1, 490, 738, "dive", mood="worried")],
          clip_top=660, tag=False, breath=False, ik=[{"side": "f", "from": .2, "ramp": .3, "target": [610, 1010]}]),
      who("calm", [k(0, 660, 1230, "limp", mood="out"), k(.45, 655, 1240, "limp", mood="out"), k(.62, 650, 1225, "limp", mood="closed"),
                   k(.8, 645, 1200, "float", mood="worried"), k(1, 635, 1150, "float", mood="worried")],
          lantern=True, lantern_until=.6, power=.55, air=[.02, .02], breath=False,
          ik=[{"side": "f", "from": .48, "ramp": .2, "target": "rage.hand_f"}])],
     under=True, music="low",
     cam=[[0, 590, 1010, 1.3], [.55, 610, 1010, 1.8], [1, 600, 970, 1.7]], gap=[540, 250, 1.0],
     fx=[{"type": "lantern_drop", "at": 4.2, "x": 700, "y": 1210},
         {"type": "bubbles", "x": 520, "y": 830, "n": 24, "spread": 90, "size": 18, "rise": 160, "at": 1.2},
         {"type": "bubbles", "x": 615, "y": 1020, "n": 12, "spread": 60, "size": 13, "rise": 200, "at": 4.2, "seed": 3}],
     screen_fx=[{"type": "flash", "at": 4.2, "color": "#FFE9BF", "a": .45, "secs": .35}],
     sounds=[snd("splash", 0, .7), snd("heartbeat", 1, 1.3), snd("heartbeat", 2.8, 1.3), snd("impact", 4.2, .9), snd("riser", 7, .8)])

# ------------------------------------------------------------------ 18. pulled out
shot("pull", 4, "surface",
     [who("rage", [k(0, 650, 1320, "reach_down", mood="angry"), k(.5, 790, 1310, "haul", mood="angry"), k(1, 930, 1340, "haul", mood="closed")], tag=False,
          ik=[{"side": "f", "from": 0, "ramp": .01, "target": "calm.hand_f"}]),
      who("calm", [k(0, 420, 1600, "prone", mood="out", roll=-40), k(.5, 480, 1450, "prone", mood="closed", roll=-18), k(1, 560, 1415, "prone", mood="closed")],
          waterline=1500, breath=False, tag=False)],
     draw_order=["calm", "rage"], music="drop",
     cam=[[0, 520, 1350, 1.3], [1, 660, 1310, 1.22]],
     fx=[{"type": "hole", "x": 345, "y": 1500, "rx": 215, "ry": 66},
         {"type": "shards", "x": 360, "y": 1470, "at": 0, "n": 26, "speed": 800}],
     shake=[[0, 30]],
     sounds=[snd("splash", 0, 1.1), snd("boom", 0, .8), snd("gasp", 2.5, 1.3)])

# ------------------------------------------------------------------ 19. both
shot("both", 8, "surface",
     [who("calm", [k(0, 430, 1420, "lie", mood="out", face=-1), k(.2, 430, 1420, "breathe", mood="closed", face=-1),
                   k(.5, 430, 1420, "breathe", mood="closed", face=-1), k(.68, 430, 1420, "breathe", mood="open", face=-1),
                   k(1, 430, 1420, "breathe", mood="open", face=-1)], tag=False),
      who("rage", [k(0, 800, 1385, "kneel_look", mood="worried", face=-1), k(.35, 800, 1385, "kneel_look", mood="worried", face=-1),
                   k(.6, 885, 1400, "sit", face=-1), k(1, 885, 1400, "sit", face=-1)], tag=False)],
     cam=[[0, 590, 1340, 1.4], [.45, 580, 1260, 1.25], [1, 540, 1080, 1.0]], moon=[800, 600],
     fx=[{"type": "hole", "x": 130, "y": 1540, "rx": 170, "ry": 55, "glow": .25},
         {"type": "breath", "x": 660, "y": 1390, "at": 1.6}],
     titles=[title(["SOMETIMES", "YOU NEED", "*BOTH."], frm=1, to=4.5, y=300, size=160),
             title(["WHICH ONE", "*ARE YOU?"], frm=4.5, y=330, size=180)],
     sounds=[snd("gasp", 1.5, 1.0), snd("bell", 1, .8), snd("bell", 4.5, .9), snd("wind", 2, 1.0)])

board = {"version": 1, "id": "under-the-ice", "title": "Under the Ice: Rage Breaks It, Calm Finds It", "mode": "music", "theme": "night",
         "ending": "loop", "watermark": "@TheyGotBackUps",
         "music": {"file": "X-COOL_Instrumental_-_Ultra_Slowed.mp3", "tempo": 112.35, "start": 55.1},
         "scenes": scenes}
out = Path(__file__).with_name("short.json")
out.write_text(json.dumps(board, indent=1))
print(len(scenes), "scenes,", sum(s["beats"] for s in scenes), "beats ->", out)
