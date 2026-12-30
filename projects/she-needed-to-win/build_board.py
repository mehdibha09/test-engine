"""Writes short.json for SHE NEEDED TO WIN:  python projects/she-needed-to-win/build_board.py"""
import json
from pathlib import Path

HERE = Path(__file__).parent
SCRIPT = "projects/she-needed-to-win/shots.py"
SPB = .6


def snd(kind, at_s, gain=1.0, length=None):
    d = {"type": kind, "at": round(at_s / SPB, 3), "gain": gain}
    if length:
        d["length"] = length
    return d


def many(kind, start, stop, step, gain):
    return [snd(kind, start + i * step, gain) for i in range(int((stop - start) / step) + 1)]


def scene(sid, beats, cue, transition="cut", sounds=()):
    return {"id": sid, "template": "shot", "beats": beats, "cue": cue, "transition": transition,
            "params": {"script": SCRIPT, "name": sid}, "sounds": list(sounds)}


scenes = [
    scene("hook", 8, "open", "cut", [snd("cheer", 0, .8, 3.2), *many("step", 0, 4.3, .3, 1.1), snd("impact", 0, .8),
                                      snd("riser", 4.8, .9), snd("whoosh", 4.0, 1.2)]),
    scene("window", 4, "soft", "flash", [snd("shopbell", .05, .6), snd("whoosh", .5, .5), snd("coins", 1.75, 1.0)]),
    scene("pawn", 7, "lower", "whip", [snd("whoosh", 0, .8), snd("cloth", 1.3, 1.2), snd("whoosh", 1.95, .7),
                                       snd("coins", 2.55, 1.3), snd("shopbell", 2.6, .7), snd("wind", 3.0, .8, 1.2),
                                       snd("breath", 3.35, .8)]),
    scene("buy", 3, "soft", "zoom", [*many("snowstep", 0, 1.65, .45, .9), snd("shopbell", 0, .6)]),
    scene("home", 9, "hush", "black", [snd("cloth", .2, .5), snd("cloth", .9, .45), snd("wind", 0, .4, 5.4),
                                       snd("tick", 1.9, 1.0), snd("tick", 3.55, 1.0), snd("breath", 4.7, 1.1)]),
    scene("snowwalk", 8, "cold", "flash", [snd("wind", 0, 1.1, 4.8), *many("snowstep", 0, 4.5, .6, 1.0),
                                           snd("breath", 2.6, .9), snd("breath", 3.8, .9), snd("boom", 2.9, .35)]),
    scene("start", 3, "build", "zoom", [snd("heartbeat", 0, 1.0), snd("heartbeat", .6, 1.1), snd("riser", 1.8, 1.4),
                                        snd("tick", 1.2, 1.5)]),
    scene("race", 7, "drop", "flash", [snd("impact", 0, 1.2), snd("cheer", 0, .8, 4.2), *many("step", 0, 4.1, .26, 1.0),
                                       snd("whoosh", 1.05, 1.1), snd("whoosh", 2.45, 1.1), snd("tick", 1.05, 1.4),
                                       snd("tick", 2.45, 1.4)]),
    scene("fall", 6, "fall", "cut", [snd("whoosh", .05, 1.0), snd("thud", .62, 1.5), snd("breath", 1.0, 1.0),
                                     snd("wind", 1.3, .7, 1.5), snd("heartbeat", 2.4, 1.2), snd("riser", 3.6, 1.3)]),
    scene("sprint", 6, "peak", "flash", [snd("impact", 0, 1.3), *many("step", 0, 2.3, .22, 1.1), snd("whoosh", .7, 1.0),
                                         snd("whoosh", 1.75, 1.2), snd("boom", 2.35, 1.0), snd("cheer", 2.3, 1.5, 2.6),
                                         snd("shatter", 2.35, .45)]),
    scene("buyback", 3, "rise", "whip", [snd("coins", .45, 1.2), snd("shopbell", .85, 1.1), snd("cloth", 1.0, .8)]),
    scene("warm", 8, "home", "black", [snd("wind", 0, .6, 2.0), *many("snowstep", .15, 1.3, .3, .8),
                                       snd("cloth", 1.6, 1.2), snd("bell", 2.0, .5), snd("heartbeat", 2.9, .7)]),
]

board = {"version": 1, "id": "she-needed-to-win", "title": "She Needed To Win", "mode": "music", "theme": "night", "watermark": "@TheyGotBackUps",
         "ending": "loop", "music": {"score": True, "tempo": 100}, "scenes": scenes}
(HERE / "short.json").write_text(json.dumps(board, indent=1))
