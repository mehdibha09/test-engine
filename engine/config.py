"""Paths, output spec, themes and safe zones. All numbers come from study/STYLE_BIBLE.md."""
from __future__ import annotations
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def _load_env() -> None:
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())

_load_env()

W, H = 1080, 1920
FPS = int(os.environ.get("SHORTS_FPS", "60"))   # references are 60 fps
PROJECTS = Path(os.environ.get("SHORTS_PROJECTS", ROOT / "projects"))
ART = ROOT / "assets" / "art"
FONTS = ROOT / "assets" / "fonts"
MUSIC = Path(os.environ.get("SHORTS_MUSIC", ROOT / "music"))
MODELS = Path(os.environ.get("SHORTS_MODELS", ROOT / "models"))
WHISPER = os.environ.get("SHORTS_WHISPER", "small")

WATERMARK = os.environ.get("SHORTS_WATERMARK", "@NotDoneYetStories")
# Text must stay inside this box (Shorts title, buttons and tabs cover the rest).
SAFE = (60, 220, 960, 1500)          # x0, y0, x1, y1
WATERMARK_Y = 1540
CAPTION_Y = 1340
LUFS = -14.0
TRUE_PEAK = -1.5

# one mood per video; scenes may override. (sky top, sky bottom, ground, ink, accent, paper)
THEMES = {
    "dusk":    ("#3A1E4A", "#F08A3C", "#3D261B", "#140B0A", "#FFC53D", "#F6E7CE"),
    "night":   ("#070B1F", "#2F3E73", "#0C2F3B", "#05070D", "#7884DA", "#EAF0FF"),
    "ice":     ("#1D5FB8", "#CEE6F4", "#DDEAF5", "#0D2236", "#FF6B3D", "#FFFFFF"),
    "crimson": ("#2A070B", "#B3262B", "#2A1210", "#12040A", "#FFD166", "#F5F0E2"),
    "steel":   ("#05090F", "#5F646B", "#222128", "#04080D", "#FFB020", "#F2F2EE"),
    "desert":  ("#82A9C5", "#E6B88A", "#98523A", "#28111A", "#FFF1C9", "#FCEBD0"),
}
STICKER = "#FFF3DC"   # warm-white outline seen on every hero in the references
