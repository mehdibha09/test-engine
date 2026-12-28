"""CLI: python -m shorts <command>"""
import argparse


def main():
    ap = argparse.ArgumentParser(prog="shorts", description="THEY GOT BACK UP shorts engine")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render", help="render a story to MP4")
    r.add_argument("story")
    r.add_argument("--workers", type=int)
    r.add_argument("--preview", action="store_true", help="540x960 quick render")
    au = sub.add_parser("audio", help="export only the final soundtrack (no video render)")
    au.add_argument("story")
    s = sub.add_parser("stills", help="contact sheet of every scene (fast review)")
    s.add_argument("story")
    s.add_argument("--at", type=float, nargs="*")
    s.add_argument("--out", default="stills.jpg")
    p = sub.add_parser("package", help="thumbnail, title, description, tags, captions, channel art")
    p.add_argument("story")
    sub.add_parser("brand", help="YouTube + Facebook art and launch docs")
    n = sub.add_parser("new", help="scaffold a new story + art prompts")
    n.add_argument("slug")
    n.add_argument("--title", default="Your 3-5 Word Title")
    n.add_argument("--hero", default="describe the hero: age, build, hair, clothes and colours")
    n.add_argument("--mentor", default="describe the second character: age, build, clothes and colours")
    n.add_argument("--place", default="describe the main location")
    st = sub.add_parser("study", help="analyse reference shorts (cuts, tempo, contact sheet)")
    st.add_argument("sources", nargs="+", help="YouTube URLs or local video files")
    st.add_argument("--out", default="study_output")
    st.add_argument("--cookies-from-browser", help="e.g. chrome, firefox (if YouTube asks you to sign in)")
    f = sub.add_parser("fetch-music", help="download your Google Drive music folder")
    f.add_argument("--url", default="https://drive.google.com/drive/folders/1DigGY05pG3BF79e6FvLZmbhVxskSu2Gm")

    a = ap.parse_args()
    if a.cmd == "render":
        from .render import render

        render(a.story, a.workers, a.preview)
    elif a.cmd == "audio":
        from .audio import mix, plan_timeline
        from .config import OUTPUT
        from .render import load_story

        story, _ = load_story(a.story)
        target = OUTPUT / a.story / "soundtrack.wav"
        target.parent.mkdir(parents=True, exist_ok=True)
        mix(plan_timeline(story), story, target)
        print(target)
    elif a.cmd == "stills":
        from .render import stills

        stills(a.story, a.at, a.out)
    elif a.cmd == "package":
        from .package import build

        build(a.story)
    elif a.cmd == "brand":
        from .brand import build

        build()
    elif a.cmd == "new":
        from .new_story import create

        create(a.slug, a.title, a.hero, a.mentor, a.place)
    elif a.cmd == "study":
        from .study import study

        study(a.sources, a.out, a.cookies_from_browser)
    elif a.cmd == "fetch-music":
        import gdown

        from .config import MUSIC

        MUSIC.mkdir(exist_ok=True)
        gdown.download_folder(a.url, output=str(MUSIC), quiet=False)


if __name__ == "__main__":
    main()
