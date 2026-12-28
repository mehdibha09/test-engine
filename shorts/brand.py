"""Channel brand kit: YouTube + Facebook art and the launch documents, from brand/kit.json."""
import json

import cv2
import numpy as np

from . import text
from .assets import Art, blit
from .config import CREAM, GOLD, OUTPUT, RED, ROOT, STORIES

KIT = ROOT / "brand" / "kit.json"
OUT = OUTPUT / "brand"


def _save(path, rgb):
    path.parent.mkdir(parents=True, exist_ok=True)
    img = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
    cv2.imwrite(str(path), img, [cv2.IMWRITE_JPEG_QUALITY, 92])


def _cover(img, w, h, fx=0.5, fy=0.5, dim=1.0):
    """Scale to fill w x h and crop around the focus point."""
    s = max(w / img.shape[1], h / img.shape[0])
    big = cv2.resize(img, (int(np.ceil(img.shape[1] * s)), int(np.ceil(img.shape[0] * s))), interpolation=cv2.INTER_CUBIC)
    x = int((big.shape[1] - w) * fx)
    y = int((big.shape[0] - h) * fy)
    return big[y:y + h, x:x + w, :3].astype(np.float32) * dim


def _shade(canvas, start, end, strength=0.85):
    """Vertical dark gradient from row `start` (clear) to row `end` (dark)."""
    y = np.arange(canvas.shape[0], dtype=np.float32)
    a = np.clip((y - start) / (end - start), 0, 1)[:, None, None] * strength
    canvas *= 1 - a


def _line(canvas, words, size, color, cx, cy, max_w):
    layer = text.word_image(words, size, color)
    while layer.shape[1] > max_w:
        size = int(size * 0.94)
        layer = text.word_image(words, size, color)
    text._paste(canvas, layer, cx - layer.shape[1] / 2, cy - layer.shape[0] / 2)


def build():
    kit = json.loads(KIT.read_text(encoding="utf-8"))
    name, tagline, handle = kit["name"], kit["tagline"].upper(), kit["handle"]
    emblem = cv2.cvtColor(cv2.imread(str(ROOT / "assets" / "brand" / "emblem.jpg")), cv2.COLOR_BGR2RGB)
    art = Art(STORIES / "derek-redmond" / "art")
    track = art.bg("track")[..., :3]
    yt, fb = OUT / "youtube", OUT / "facebook"

    _save(yt / "avatar_800.jpg", _cover(emblem, 800, 800))
    _save(fb / "profile_1080.jpg", _cover(emblem, 1080, 1080))

    mark = cv2.resize(emblem, (150, 150), interpolation=cv2.INTER_AREA)
    alpha = np.zeros((150, 150), np.uint8)
    cv2.circle(alpha, (75, 75), 73, 255, -1, cv2.LINE_AA)
    cv2.imwrite(str(yt / "video_watermark_150.png"), np.dstack([mark[..., ::-1], alpha]))

    # banner text stays inside YouTube's centred 1546x423 safe area
    c = _cover(track, 2560, 1440, fy=0.4, dim=0.58)
    _line(c, name, 210, CREAM, 1280, 660, 1500)
    _line(c, tagline, 72, GOLD, 1280, 850, 1500)
    _save(yt / "channel_banner_2560x1440.jpg", c)

    # Facebook crops the sides on phones: keep text in the middle
    c = _cover(track, 1640, 624, fy=0.45, dim=0.58)
    _line(c, name, 150, CREAM, 820, 255, 1000)
    _line(c, tagline, 58, GOLD, 820, 410, 1000)
    _save(fb / "cover_1640x624.jpg", c)

    # 16:9 thumbnail for long-form uploads and link previews
    c = _cover(track, 1280, 720, fy=0.45, dim=0.72)
    pair = art.single("together")
    blit(c, pair, 990, 700, 660)
    _line(c, "HE DIDN'T", 150, CREAM, 380, 200, 680)
    _line(c, "FINISH", 190, GOLD, 380, 385, 680)
    _line(c, "ALONE.", 190, RED, 380, 580, 680)
    _save(yt / "thumbnail_16x9_1280x720.jpg", c)

    c = _cover(emblem, 1080, 1350, fy=0.5)
    _shade(c, 900, 1150)
    _line(c, name, 150, CREAM, 540, 1140, 1000)
    _line(c, tagline, 58, GOLD, 540, 1260, 980)
    _save(fb / "post_launch_1080x1350.jpg", c)

    c = _cover(track, 1080, 1350, fy=0.5, dim=0.68)
    blit(c, pair, 540, 1290, 800)
    _line(c, "OFFICIAL RESULT:", 90, CREAM, 540, 120, 980)
    _line(c, "DID NOT FINISH", 130, RED, 540, 260, 980)
    _line(c, "HE FINISHED ANYWAY.", 100, GOLD, 540, 400, 980)
    _save(fb / "post_quote_1080x1350.jpg", c)

    c = _cover(emblem, 1080, 1920, fy=0.5)
    _shade(c, 1220, 1620, 0.75)
    _line(c, "WHO GETS UP", 140, CREAM, 540, 260, 980)
    _line(c, "NEXT?", 200, GOLD, 540, 440, 980)
    _line(c, name, 110, CREAM, 540, 1540, 980)
    _line(c, "FOLLOW  " + handle, 54, GOLD, 540, 1660, 980)
    _save(yt / "endcard_story_1080x1920.jpg", c)

    hook = OUTPUT / "derek-redmond" / "youtube" / "thumbnail_A_hook.jpg"  # made by `package`
    if hook.exists():
        (fb / "reel_cover_1080x1920.jpg").write_bytes(hook.read_bytes())

    _docs(kit)
    print(f"✔ brand kit in {OUT}")


def _docs(kit):
    yt, fb = kit["youtube"], kit["facebook"]
    name = kit["name"]
    youtube = [f"# YouTube channel: {name} ({kit['handle']})", "",
               "Check that the handle is free when you create the channel.", "",
               "Images: `output/brand/youtube/`", "", "## Description", "```", yt["description"], "```",
               "## Keywords", yt["keywords"], "", "## Playlists", *[f"- {p}" for p in yt["playlists"]], "",
               "## Settings", yt["settings"], "",
               "## Video upload text", "See `output/derek-redmond/youtube/UPLOAD.md`.", "",
               "## Before you publish",
               "- Music: a track you have no licence for can be claimed, muted or blocked on YouTube and Facebook.",
               "- Use stylised depictions only, no team or Olympic logos, and no invented quotes.",
               "- Check every fact before producing a new story."]
    facebook = [f"# Facebook Page: {fb['page_name']}", "", "Images: `output/brand/facebook/`", "",
                f"- Username: {fb['username']} (check it is free)", f"- Category: {fb['category']}", "",
                "## Bio", fb["bio"], "", "## About", fb["about"], "", "## First posts"]
    for p in fb["posts"]:
        facebook += ["", f"### {p['title']}", f"Image: `{p['image']}`", "```", p["text"], "```"]
    facebook += ["", "Upload videos to Facebook directly. Do not post a YouTube link instead of the video."]
    cal = ["# 4-week calendar (3 per week)", "", "Only the first video exists. Each other story still needs art and production.", "",
           "| Week | Day | Story | Hook | Status |", "|---|---|---|---|---|"]
    for i, (story, hook, status) in enumerate(kit["stories"]):
        cal.append(f"| {i // 3 + 1} | {('Mon', 'Wed', 'Fri')[i % 3]} | {story} | {hook} | {status} |")
    cal += ["", "## Launch checklist", *[f"- [ ] {x}" for x in kit["checklist"]]]
    for file, lines in (("CHANNEL.md", youtube), ("FACEBOOK.md", facebook), ("CALENDAR.md", cal)):
        (ROOT / "docs" / file).write_text("\n".join(lines) + "\n", encoding="utf-8")
