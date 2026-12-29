"""Avatar (800x800) and banner (2560x1440) for the recommended channel, drawn from the engine's own art and code."""
import sys
from pathlib import Path

import skia

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from engine import gfx as g  # noqa: E402

OUT = Path(__file__).parent / "new-channel"
OUT.mkdir(exist_ok=True)

def save(surface, name):
    surface.makeImageSnapshot().save(str(OUT / name), skia.kPNG)

def sunset(c, w, h):
    g.linear(c, 0, 0, 0, h, ["#24123A", "#8E2F3C", "#F08A3C"], rect=skia.Rect(0, 0, w, h))
    c.drawCircle(w / 2, h * .66, min(w, h) * .24, g.paint("#FFD98A"))

# avatar: a silhouette mid-stride inside the sun; readable at 98 px
s = skia.Surface(800, 800); c = s.getCanvas()
sunset(c, 800, 800)
g.speed_lines(c, 400, 528, "#FFC53D", inner=260, alpha=.35, n=40)
g.sprite("tabei_0").draw(c, 410, 690, 540, silhouette="#140A10", shadow=False)
c.drawRect(skia.Rect(0, 690, 800, 800), g.paint("#140A10"))
save(s, "avatar_800.png")

# banner: text stays inside the 1546x423 centre area that every device shows
s = skia.Surface(2560, 1440); c = s.getCanvas()
sunset(c, 2560, 1440)
g.rays(c, 1280, 950, 0, a=.08)
c.drawRect(skia.Rect(0, 1000, 2560, 1440), g.paint("#1A0C10"))
g.sprite("akhwari_0").draw(c, 640, 1000, 480, sticker=True)
g.sprite("rudolph_1").draw(c, 1960, 1000, 390, sticker=True)
g.text(c, "NOT DONE YET", 1280, 720, 190, "#FFF6E8", shadow=.6)
g.text(c, "TRUE STORIES OF ONE MORE STEP", 1280, 850, 72, "#FFC53D", shadow=.6)
save(s, "banner_2560x1440.png")
print("brand assets in", OUT)
