"""CLI. `python -m engine short --topic "..."` runs everything; `python -m engine <stage> --project <slug>` re-runs one stage."""
from __future__ import annotations
import argparse
import json
import re
import sys
import time

from . import config as C
from . import audio, publish, qc, render, research, script, storyboard, voice

STAGES = ["research", "script", "storyboard", "voice", "mix", "render", "qc", "publish"]

def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]

def _load(p):
    if not p.exists():
        sys.exit(f"missing {p}; run the earlier stages first")
    return json.loads(p.read_text())

def run_stage(name, args, project):
    t0 = time.time()
    if name == "research":
        topic = args.topic or _load(project / "research.json")["topic"]
        research.run(topic, project, args.force)
    elif name == "script":
        script.run(_load(project / "research.json"), project, args.force)
    elif name == "storyboard":
        storyboard.run(_load(project / "script.json"), project.name, project, args.mode, args.force)
    else:
        board = _load(project / "short.json")
        storyboard.validate(board)
        if name == "voice":
            voice.run(board, project, args.force)
        elif name == "mix":
            words = json.loads((project / "words.json").read_text()) if (project / "words.json").exists() else {}
            tl = render.timeline(board, words)
            (project / "timeline.json").write_text(json.dumps(tl, indent=1))
            audio.mix(tl, board, project)
        elif name == "render":
            render.render(board, _load(project / "timeline.json"), project, fps=args.fps)
        elif name == "qc":
            report = qc.run(project, board, _load(project / "timeline.json"), _load(project / "research.json"))
            print(json.dumps({"passed": report["passed"], "failed": [k for k, v in report["checks"].items() if not v],
                              "measured": report["measured"], "problems": {k: v for k, v in report["problems"].items() if v}}, indent=1))
        elif name == "publish":
            publish.run(project, board, _load(project / "script.json"), _load(project / "research.json"))
    print(f"[{name}] done in {time.time() - t0:.1f}s", flush=True)

def main():
    ap = argparse.ArgumentParser(prog="engine")
    ap.add_argument("command", choices=["short", "stills", *STAGES])
    ap.add_argument("--topic")
    ap.add_argument("--project", help="project slug under projects/")
    ap.add_argument("--mode", choices=["music", "narrated"], help="music (reference style) or narrated (voice + captions)")
    ap.add_argument("--from", dest="start", choices=STAGES, default="research")
    ap.add_argument("--fps", type=int, default=C.FPS)
    ap.add_argument("--force", action="store_true", help="overwrite files that a stage would otherwise keep")
    args = ap.parse_args()
    slug = args.project or (slugify(args.topic) if args.topic else None)
    if not slug:
        sys.exit('give --topic "..." or --project <slug>')
    project = C.PROJECTS / slug
    project.mkdir(parents=True, exist_ok=True)
    if args.command == "short":
        for name in STAGES[STAGES.index(args.start):]:
            run_stage(name, args, project)
        print(f"\n-> {project / 'video.mp4'}")
    elif args.command == "stills":
        from PIL import Image
        board = _load(project / "short.json")
        words = json.loads((project / "words.json").read_text()) if (project / "words.json").exists() else {}
        tl = render.timeline(board, words)
        r = render.Renderer(board, tl)
        tiles = []
        for s in tl["scenes"]:
            for f in (.12, .75):
                tiles.append(Image.fromarray(r.frame(s["start"] + (s["end"] - s["start"]) * f)).convert("RGB").resize((270, 480)))
        sheet = Image.new("RGB", (8 * 272, ((len(tiles) + 7) // 8) * 482), (30, 30, 30))
        for k, im in enumerate(tiles):
            sheet.paste(im, ((k % 8) * 272, (k // 8) * 482))
        sheet.save(project / "stills.jpg", quality=85)
        print(project / "stills.jpg")
    else:
        run_stage(args.command, args, project)

if __name__ == "__main__":
    main()
