"""Global canvas, palette and path settings."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
STORIES = ROOT / "stories"
MUSIC = ROOT / "music"
OUTPUT = ROOT / "output"

W, H, FPS = 1080, 1920, 30
CREAM = (255, 238, 208)
GOLD = (255, 190, 60)
RED = (232, 58, 48)
INK = (38, 20, 12)


def channel() -> dict:
    return json.loads((ROOT / "channel.json").read_text(encoding="utf-8"))


def ffmpeg() -> str:
    """System ffmpeg if present, otherwise the static binary from imageio-ffmpeg."""
    import shutil

    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()
