#!/usr/bin/env python3
"""Scaffold a new episode using the proven 7-beat story structure.

  python3 tools/new_story.py terry-fox "Terry Fox"
Creates stories/<slug>.json, art/<slug>/PROMPTS.md and assets/<slug>/.
"""
import json, os, sys

STYLE = ("flat 2D vector cartoon, bold dark outlines, crisp cel shading, warm cinematic lighting, "
         "vertical 9:16, no text, no watermark")
GREEN = "on a perfectly flat solid chroma green (#00FF00) background, no shadow, no green on the character"


def scene(sid, beats, texts, **extra):
    return {"id": sid, "beats": beats, **extra, "texts": [dict(t) for t in texts]}


def text(style, value, **kw):
    return {"style": style, "text": value, **kw}


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    slug, hero = sys.argv[1], sys.argv[2]
    path = f"stories/{slug}.json"
    if os.path.exists(path):
        raise SystemExit(f"{path} already exists")

    hero_layer = lambda img, **kw: [{"img": img, "x": 0.5, "y": 0.92, "h": 0.58, **kw}]
    story = {
        "meta": {"slug": slug, "title": hero, "channel": "@RelentlessInk", "bpm": 95, "assets": f"assets/{slug}"},
        "music": {"file": "music/FUNK UNIVERSO (Instrumental - Super Slowed).mp3", "drop": 20.09,
                  "dropScene": "turn", "volume": 0.85},
        "scenes": [
            scene("hook", 5, [text("hook", "SHOCKING\n*FACT.*", instant=True)], bg="bg_start",
                  layers=hero_layer("fg_hero"), fx=["dust"], sfx=["impact"]),
            scene("guess", 6, [text("caption", "GUESS WHO.")], type="mystery", env="street",
                  figure={"pose": "walk"}, transition="whip", sfx=["whoosh"]),
            scene("origin", 9, [text("pop", "WHERE IT ALL\n*STARTED.*")], bg="bg_origin",
                  layers=hero_layer("fg_hero"), transition="flash", sfx=["whoosh"]),
            scene("doubt", 9, [text("hook", "THEY SAID\n*NO.*")], bg="bg_origin",
                  layers=hero_layer("fg_sad"), transition="zoom", tint="rgba(0,0,30,0.3)", sfx=["riser@9"]),
            scene("turn", 10, [text("hook", "HE DID IT\n*ANYWAY.*")], bg="bg_battle",
                  layers=hero_layer("fg_action", anim="shuffle"), fx=["speedlines", "dust"],
                  transition="flash", shake=True, sfx=["impact"]),
            scene("payoff", 10, [text("hook", "THE\n*NUMBER.*")], bg="bg_finish",
                  layers=hero_layer("fg_win", anim="jump"), fx=["confetti"], transition="flash", sfx=["cheer"]),
            scene("outro", 7, [text("hook", hero.upper()), text("banner", "NEVER QUIT", at=2)], bg="bg_finish",
                  layers=hero_layer("fg_hero"), fx=["embers"], transition="zoom", sfx=["impact"]),
        ],
    }

    os.makedirs("stories", exist_ok=True)
    os.makedirs(f"art/{slug}", exist_ok=True)
    os.makedirs(f"assets/{slug}", exist_ok=True)
    with open(path, "w") as f:
        json.dump(story, f, indent=2)

    who = "<describe the hero once: age, build, hair, face, clothes - reuse it word for word>"
    prompts = [f"# Image prompts for {hero}", "", "Save each image in this folder with the file name shown.", ""]
    for name, desc in [("bg_start", "opening location, empty foreground"), ("bg_origin", "childhood / work place, empty foreground"),
                       ("bg_battle", "the hardest moment, night or storm, empty foreground"), ("bg_finish", "triumph location with crowd, empty center")]:
        prompts.append(f"**{name}.jpg** - Background: {desc}. {STYLE}.\n")
    for name, pose in [("fg_hero", "standing facing camera, full body"), ("fg_sad", "head down, exhausted, full body"),
                       ("fg_action", "doing the signature action toward camera, full body"), ("fg_win", "waist-up, arms raised, huge smile")]:
        prompts.append(f"**{name}.png** - {who}, {pose}, {GREEN}. {STYLE}.\n")
    prompts.append(f"Then:\n\n    python3 tools/cutout.py art/{slug} assets/{slug}\n    node render.mjs {path}\n")
    with open(f"art/{slug}/PROMPTS.md", "w") as f:
        f.write("\n".join(prompts))
    print(f"created {path} and art/{slug}/PROMPTS.md")


if __name__ == "__main__":
    main()
