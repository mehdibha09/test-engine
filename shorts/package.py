"""YouTube package: thumbnails, metadata, captions."""
import json
import re

import cv2
import numpy as np

from .config import FPS, H, OUTPUT, W, channel
from .render import _CTX, frame_at, setup


def _save(path, rgb, quality=93):
    cv2.imwrite(str(path), cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, quality])


def _plain(s):
    return re.sub(r"(?<![\w])[*!](?=[\w\"])", "", s or "").replace("|", " ")


def _srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def _scene_frame(name, where=0.7):
    for s in _CTX["timeline"]["scenes"]:
        if s["template"] == name:
            img = frame_at(int((s["start"] + s["seconds"] * where) * FPS)).copy()
            img[H - 10:] = img[H - 11:H - 10]  # remove progress bar
            return img
    return None


def build(slug):
    story, timeline = setup(slug)
    info = channel()
    out = OUTPUT / slug / "youtube"
    out.mkdir(parents=True, exist_ok=True)

    thumbs = {"thumbnail_A_hook.jpg": _scene_frame("hook_ground", 0.6),
              "thumbnail_B_dad.jpg": _scene_frame("walk_together", 0.75),
              "thumbnail_C_face.jpg": _scene_frame("closeup", 0.5)}
    for name, img in thumbs.items():
        if img is not None:
            _save(out / name, img)

    srt, n = [], 1
    for s in timeline["scenes"]:
        words = _plain(s.get("caption") or s.get("answer") or s.get("hook"))
        if words:
            a = s["start"] + s.get("caption_at", s.get("answer_at", 0))
            srt.append(f"{n}\n{_srt_time(a)} --> {_srt_time(s['start'] + s['seconds'])}\n{words}\n")
            n += 1
    (out / "captions.en.srt").write_text("\n".join(srt), encoding="utf-8")

    hero, title, topic = story.get("hero", ""), story["title"], story.get("topic", "")
    meta = story.get("youtube", {})
    titles = meta.get("titles") or [title, f"One Leg. 250 Meters To Go." if slug == "derek-redmond" else _plain(story["hook"]).title(),
                                    f"{hero}: The Race He Didn't Win" if hero else f"{title} | True Story"]
    slugtag = lambda s: "#" + re.sub(r"[^a-z0-9]", "", s.lower())
    hashtags = info["base_hashtags"] + [slugtag(x) for x in (hero, topic) if x]
    description = "\n".join([
        f"{_plain(story['hook'])}",
        "",
        "The true story:",
        *[f"• {f}" for f in story.get("facts", [])],
        "",
        "Would you have got back up? Tell me below. 👇",
        f"{info['name']} — {info['tagline']}",
        "",
        "Sources:",
        *story.get("sources", []),
        "",
        "Animated illustration made for this channel. Characters are artistic depictions, not real footage.",
        "",
        " ".join(hashtags),
    ])
    tags, size = [], 0
    for tag in [t for t in (hero.lower(), f"{hero.lower()} story" if hero else "", title.lower(), topic.lower()) if t] + meta.get("tags", []) + info["base_tags"]:
        if tag not in tags and size + len(tag) + 1 <= 480:
            tags.append(tag)
            size += len(tag) + 1
    data = {
        "title": titles[0], "title_tests": titles, "description": description, "tags": tags, "hashtags": hashtags,
        "pinned_comment": meta.get("pinned_comment", "Who is the person who would jump the barrier for you? Tag them. ❤️"),
        "category": info["category"], "language": info["language"], "made_for_kids": False,
        "video": f"{slug}.mp4", "duration_seconds": round(timeline["duration"], 1),
        "playlist": meta.get("playlist", "Comebacks in Sport"), "music_used": timeline["track"],
    }
    (out / "metadata.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    checklist = f"""# Upload package: {titles[0]}

## Title (pick A, swap after 48h if swiped-away is high)
""" + "\n".join(f"- {'ABC'[i]}: {t}" for i, t in enumerate(titles)) + f"""

## Description
```
{description}
```

## Tags
{', '.join(tags)}

## Pinned comment
{data['pinned_comment']}

## Upload checklist
- [ ] Upload `../{slug}.mp4` as a Short (only with music you have rights to; otherwise render with an empty music/ folder)
- [ ] Thumbnail: frame 0 is built to be the cover (`thumbnail_A_hook.jpg`); on mobile you can pick a frame
- [ ] Captions: upload `captions.en.srt`
- [ ] Audience: not made for kids · Category: {info['category']} · Language: English
- [ ] Playlist: {data['playlist']}
- [ ] Music: confirm you have the right to use "{timeline['track']}" (see docs/CHANNEL.md)
- [ ] Check YouTube's altered/synthetic content question (this is clearly animated, not realistic footage)
- [ ] Pin the comment, reply to the first comments
"""
    (out / "UPLOAD.md").write_text(checklist, encoding="utf-8")
    print(f"✔ YouTube package in {out}")
