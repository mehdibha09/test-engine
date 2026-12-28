"""Scaffold a new story: story.json skeleton + ready-to-paste art prompts."""
import json
import re

from .config import STORIES

STYLE = ("2D cel-shaded animation documentary style, bold dark brown ink outlines, 2-tone flat shading, "
         "warm cinematic rim light. No text, no logos, no brand marks.")
GREEN = "on a perfectly flat solid pure green #00FF00 background with no shadows on it"


def prompts(hero, mentor, place):
    return {
        "bg_track.png": f"Vertical 9:16 background plate: {place}, seen from a low camera in strong one-point perspective, huge sky at golden hour, lower half clean empty ground for a character and painted lettering. No people in the foreground. {STYLE}",
        "bg_stands.png": f"Vertical 9:16 background plate: a cheering crowd related to {place}, rows rising upward, evening lights and beams, low barrier and ground at the bottom. {STYLE}",
        "bg_tunnel.png": f"Vertical 9:16 background plate: a dark lonely room related to {place} (locker room, hospital, bedroom), a bench in the lower third, one hard cone of warm light, teal shadows. No people. {STYLE}",
        "run.png": f"Run cycle sprite sheet {GREEN}. Four full-body side-view poses facing right of the SAME person ({hero}), one row, wide gaps, not touching: stride, passing, airborne stride, passing. {STYLE}",
        "poses.png": f"Pose sheet {GREEN}, 2x2 grid, wide gaps, SAME person ({hero}). Top left: crouched ready to start, focused. Top right: struck by sudden pain mid-movement. Bottom left: kneeling, head bowed. Bottom right: sitting slumped, sad. {STYLE}",
        "face.png": f"Close-up front portrait, head and shoulders, eyes open and full of tears, jaw clenched, {GREEN}. Person: {hero}. {STYLE}",
        "dad.png": f"Pose sheet {GREEN}, two poses side by side with a wide gap, SAME person ({mentor}). Left: waist-up, fists clenched, worried, mouth open. Right: full body side view running urgently to the right. {STYLE}",
        "together.png": f"Full-body front view {GREEN}: ({mentor}) supporting the injured ({hero}) whose arm is over their shoulders, walking toward the viewer. {STYLE}",
        "hug.png": f"Waist-up emotional embrace {GREEN}: ({hero}) crying into the shoulder of ({mentor}), who holds tight and looks ahead proudly. {STYLE}",
    }


def create(slug, title, hero, mentor, place):
    if not re.fullmatch(r"[a-z0-9-]+", slug):
        raise SystemExit("slug must use lowercase letters, numbers and dashes")
    folder = STORIES / slug
    if (folder / "story.json").exists():
        raise SystemExit(f"{folder} already exists")
    (folder / "art").mkdir(parents=True, exist_ok=True)
    base = json.loads((STORIES / "_template" / "story.json").read_text(encoding="utf-8"))
    base.update(slug=slug, title=title)
    (folder / "story.json").write_text(json.dumps(base, indent=2), encoding="utf-8")
    body = [f"# Art for {title}", "",
            "Generate each image with any AI image tool and save it in `art/` with exactly this name.",
            "Vertical backgrounds: at least 940x1670. Character sheets: green must be flat and poses must not touch.", ""]
    for name, p in prompts(hero, mentor, place).items():
        body += [f"## art/{name}", "```", p, "```", ""]
    (folder / "PROMPTS.md").write_text("\n".join(body), encoding="utf-8")
    print(f"✔ {folder}\n  1) generate art from PROMPTS.md  2) edit story.json  3) python -m shorts stills {slug}")
