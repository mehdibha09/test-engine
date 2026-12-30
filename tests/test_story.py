import json

from engine import audio, config as C, render, storyboard
from engine.cast import GIRL, Figure, gait, ik, mix, stand
from engine.score import compose

PROJECT = C.ROOT / "projects" / "she-needed-to-win"


def test_ik_keeps_bone_lengths():
    mid, end = ik((0, 0), (50, 300), 170, 170, 1)
    assert abs((mid[0] ** 2 + mid[1] ** 2) ** .5 - 170) < 1e-6
    assert abs(((end[0] - mid[0]) ** 2 + (end[1] - mid[1]) ** 2) ** .5 - 170) < 1e-6


def test_poses_blend_and_cycle():
    a, b = stand(GIRL), gait(GIRL, .25)
    assert mix(a, b, 0) == a and set(mix(a, b, .5)) == set(a)
    assert Figure(GIRL, gait(GIRL, 0.0)).legs["n"] != Figure(GIRL, gait(GIRL, .5)).legs["n"]


def test_story_board_renders_every_shot_and_scores():
    board = json.loads((PROJECT / "short.json").read_text())
    storyboard.validate(board)
    tl = render.timeline(board, {})
    r = render.Renderer(board, tl)
    for s in tl["scenes"]:
        assert r.frame((s["start"] + s["end"]) / 2).std() > 10, s["id"]
    bed = compose(tl)
    assert len(bed) == int(tl["duration"] * audio.SR) + 1 and abs(bed).max() > 0
