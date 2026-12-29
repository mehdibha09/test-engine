import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from engine import audio, qc, render, script, storyboard  # noqa: E402
from engine.templates import TEMPLATES  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = ["akhwari-last-place", "rudolph-leg-brace", "tabei-buried-everest"]

def load(slug, name):
    return json.loads((ROOT / "projects" / slug / name).read_text())

@pytest.mark.parametrize("slug", SAMPLES)
def test_sample_storyboards_are_valid_and_claims_supported(slug):
    board = load(slug, "short.json")
    storyboard.validate(board)
    assert qc.check_claims(board, load(slug, "research.json")) == []

def test_schema_rejects_unknown_template_and_missing_params():
    board = load(SAMPLES[0], "short.json")
    board["scenes"][0]["template"] = "stickman"
    with pytest.raises(Exception):
        storyboard.validate(board)
    board["scenes"][0] = {"id": "x", "template": "sign", "beats": 2, "params": {}}
    with pytest.raises(ValueError):
        storyboard.validate(board)

def test_every_template_is_in_the_schema():
    schema = json.loads(storyboard.SCHEMA_PATH.read_text())
    assert set(TEMPLATES) == set(schema["$defs"]["scene"]["properties"]["template"]["enum"])

def test_timeline_is_contiguous_and_grows_for_narration():
    board = {"mode": "narrated", "music": {"file": None, "tempo": 100},
             "scenes": [{"id": "a", "beats": 2}, {"id": "b", "beats": 2}]}
    words = {"a": {"duration": 3.0, "file": "voice/a.wav", "words": [{"w": "hi", "start": 0, "end": .3}]}}
    tl = render.timeline(board, words)
    a, b = tl["scenes"]
    assert a["end"] == b["start"] and a["end"] - a["start"] >= 3.3
    assert tl["duration"] == b["end"]

def test_caption_chunks_are_short():
    words = [{"w": w, "start": i, "end": i + .5} for i, w in enumerate("At five, polio took the strength from her left leg.".split())]
    chunks = render.caption_chunks(words)
    assert all(len(c) <= 3 for c in chunks) and sum(len(c) for c in chunks) == len(words)

def test_master_hits_loudness_and_peak():
    rng = np.random.default_rng(0)
    x = (rng.standard_normal((audio.SR * 5, 2)) * .05).astype(np.float32)
    y = audio.master(x)
    assert abs(audio.pyln.Meter(audio.SR).integrated_loudness(y) - -14) < .7
    assert np.max(np.abs(y)) <= 10 ** (-1.5 / 20)

def test_all_sound_effects_synthesize():
    for kind in audio.SFX_KINDS:
        s = audio.sfx(kind)
        assert s.shape[1] == 2 and np.isfinite(s).all()

def test_extractive_draft_quotes_only_the_source():
    text = " ".join(f"Sentence number {i} says she was born poor and later won a record title." for i in range(12))
    research = {"sources": [{"id": "s1", "title": "Test Person", "text": text}]}
    data = script.draft(research)
    board = {"scenes": [{"id": b["kind"], "claims": b["claims"]} for b in data["beats"]]}
    assert qc.check_claims(board, research) == []

def test_code_only_scene_renders_without_art():
    board = {"version": 1, "id": "t", "title": "t", "mode": "music", "theme": "dusk", "music": {"tempo": 100},
             "scenes": [storyboard.default_scene({"kind": k, "text": ["ONE", "MORE"]}, i, 3) for i, k in enumerate(script.KINDS)]}
    storyboard.validate(board)
    tl = render.timeline(board, {})
    r = render.Renderer(board, tl)
    for s in tl["scenes"]:
        assert r.frame((s["start"] + s["end"]) / 2).shape == (1920, 1080, 4)
