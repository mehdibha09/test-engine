import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from engine import render, rig, storyboard  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BOARD = json.loads((ROOT / "projects" / "under-the-ice" / "short.json").read_text())


def test_stage_board_is_valid_and_fits_a_short():
    storyboard.validate(BOARD)
    tl = render.timeline(BOARD, {})
    assert 30 <= tl["duration"] <= 60


def test_ik_puts_the_hand_on_the_target():
    j = rig.skeleton(500, 1000, rig.POSES["stand"], 1.0, 1)
    target = (j["shoulder"][0] + 90, j["shoulder"][1] - 60)
    rig.ik(j, "f", target, 1.0, 1)
    assert math.dist(j["hand_f"], target) < 1.0
    assert abs(math.dist(j["shoulder"], j["elbow_f"]) - rig.UPPER) < 1e-6


def test_punch_contact_is_on_the_beat():
    contact = rig.cycle("punch", 0, 3.0)
    wound_up = rig.cycle("punch", 0, 3.6)
    assert contact["sf"] > 150 > wound_up["sf"]


def test_every_stage_scene_draws():
    tl = render.timeline(BOARD, {})
    r = render.Renderer(BOARD, tl)
    for s in tl["scenes"]:
        frame = r.frame((s["start"] + s["end"]) / 2)
        assert frame.shape == (1920, 1080, 4) and frame[..., :3].std() > 4
