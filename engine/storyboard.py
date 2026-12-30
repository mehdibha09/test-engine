"""Stage 'storyboard': script.json -> short.json (validated). Each beat kind maps to a template;
a beat may carry a "scene" object that overrides any generated field (that is how the samples are art-directed)."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path

import jsonschema
import numpy as np

from . import audio
from . import config as C
from .templates import TEMPLATES
from . import stage  # noqa: F401  (registers the "stage" template)

SCHEMA_PATH = C.ROOT / "schema" / "short.schema.json"

def validate(board: dict) -> None:
    jsonschema.validate(board, json.loads(SCHEMA_PATH.read_text()))
    seen = set()
    for sc in board["scenes"]:
        if sc["id"] in seen:
            raise ValueError(f"duplicate scene id {sc['id']}")
        seen.add(sc["id"])
        missing = [k for k in TEMPLATES[sc["template"]]["required"] if k not in sc.get("params", {})]
        if missing:
            raise ValueError(f"scene {sc['id']} ({sc['template']}) is missing params {missing}")

def _merge(a: dict, b: dict) -> dict:
    out = dict(a)
    for k, v in b.items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out

def default_scene(beat: dict, i: int, h: int) -> dict:
    kind, lines = beat["kind"], beat.get("text", [])
    shirt = ["#D9442E", "#F4C02A", "#2E6FD9", "#E9E5DA"][h % 4]
    land = ["road", "mountain", "stadium"][h % 3]
    actor = lambda pose, **kw: {"figure": pose, "shirt": shirt, **kw}
    table = {
        "hook": ("painted_hook", 6, {"text": lines or ["WHY", "KEEP", "GOING?"], "actor": actor("run", x=.5, y=.485, h=.17, anim="run")}, "cut", ["boom"]),
        "setup": ("hero", 5, {"bg": f"code:{land}", "camera": "push", "actor": actor("stand", h=.46), "text": lines}, "blink", ["whoosh"]),
        "struggle": ("hero", 5, {"bg": "code:road", "camera": "drift", "actor": actor("run", h=.5, anim="run"), "text": lines, "particles": "dust", "punch": 1}, "flash", ["impact"]),
        "low": ("hero", 6, {"bg": "code:night", "camera": "pull", "actor": actor("fallen", h=.24, y=.76), "text": lines, "particles": "rain"}, "black", ["heartbeat"]),
        "temptation": ("sign", 6, {"object": "stopwatch", "sign": lines or ["QUIT?"]}, "cut", ["bell"]),
        "decision": ("closeup", 5, {"bg": "code:road", "actor": actor("run"), "focus": [.55, .14], "zoom": 2.6, "text": lines, "shake": True}, "cut", ["heartbeat"]),
        "slam": ("word_slam", 3, {"words": [l.lstrip("*") for l in lines] or ["NEVER", "GIVE", "UP"], "actor": actor("run", h=.46, y=.84)}, "flash", ["impact"]),
        "montage": ("strobe", 6, {"actor": actor("run", h=.5), "actors": [actor("run", h=.5), actor("climb", h=.5)]}, "flash", ["whoosh"]),
        "number": ("counter", 6, {"label": " ".join(lines) or "COUNT", "to": beat.get("to", 100), "actor": actor("run", h=.3, y=.82, anim="run")}, "stripes", ["riser"]),
        "climax": ("impact", 3, {"actor": actor("arms_up", h=.58, y=.84), "text": lines}, "flash", ["boom", "shatter"]),
        "payoff": ("hero", 7, {"bg": f"code:{land}", "camera": "pull", "actor": actor("arms_up", h=.44, anim="rise"), "text": lines, "particles": "confetti", "rays": True}, "flash", ["cheer"]),
        "outro": ("hero", 5, {"bg": f"code:{land}", "camera": "push", "actor": actor("run", h=.4, anim="leave"), "text": lines}, "cut", []),
    }
    tpl, beats, params, trans, sounds = table[kind]
    return {"id": f"{i:02d}_{kind}", "template": tpl, "beats": beats, "transition": trans, "params": params,
            "sounds": [{"type": s, "at": 0} for s in sounds], "narration": beat.get("narration", ""),
            "claims": beat.get("claims", []), "music": {"low": "low", "temptation": "duck", "climax": "drop"}.get(kind, "full")}

def pick_music(script: dict, h: int) -> dict:
    tracks = sorted(C.MUSIC.glob("*.mp3")) + sorted(C.MUSIC.glob("*.wav"))
    if not tracks:
        return {"file": None, "tempo": 100.0, "start": 0.0}
    want = script.get("music")
    path = next((t for t in tracks if want and want.lower() in t.name.lower()), tracks[h % len(tracks)])
    info = audio.analyze(path)
    return {"file": path.name, "tempo": round(info["tempo"], 3), "start": 0.0}

def align_drop(board: dict) -> None:
    """Montage: choose the start offset so the track's drop lands on the scene marked music='drop'."""
    m = board["music"]
    if not m["file"]:
        return
    info = audio.analyze(C.MUSIC / m["file"])
    before = 0
    for sc in board["scenes"]:
        if sc.get("music") == "drop":
            break
        before += sc["beats"]
    else:
        before = 0
    idx = max(0, info["drop_index"] - before)
    # fit a straight beat grid to the section actually used, so cuts do not drift off the music
    total = sum(sc["beats"] for sc in board["scenes"])
    seg = np.array(info["beats"][idx: idx + total + 1])
    slope, origin = np.polyfit(np.arange(len(seg)), seg, 1)
    m["tempo"] = round(float(60 / slope), 3)
    m["start"] = round(float(max(0, origin)), 3)

def run(script: dict, slug: str, project: Path, mode=None, force=False) -> dict:
    path = project / "short.json"
    if path.exists() and not force:
        board = json.loads(path.read_text())
        validate(board)
        return board
    h = int(hashlib.sha1(slug.encode()).hexdigest(), 16)
    scenes = [_merge(default_scene(b, i + 1, h), b.get("scene", {})) for i, b in enumerate(script["beats"])]
    board = {"version": 1, "id": slug, "title": script["title"], "mode": mode or script.get("mode", "music"),
             "theme": script.get("theme", ["dusk", "night", "crimson", "steel", "desert", "ice"][h % 6]),
             "ending": script.get("ending", "loop"), "voice": script.get("voice", {"engine": "kokoro", "voice": "am_michael", "speed": 1.05}),
             "music": pick_music(script, h), "scenes": scenes}
    align_drop(board)
    validate(board)
    path.write_text(json.dumps(board, indent=1, ensure_ascii=False))
    return board
