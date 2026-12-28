#!/usr/bin/env python3
"""Study reference Shorts with yt-dlp.

  python3 tools/study.py URL [URL...] [--cookies-from-browser chrome | --cookies cookies.txt]

Full mode (run on your own PC): downloads each Short, extracts 2 frames/second,
detects cuts, and writes a contact sheet plus report.json.
If YouTube answers "Sign in to confirm you're not a bot" (typical on servers),
it falls back to the public preview frames (first frame, 25%, 50%, 75%).
Reference material stays in study/ which is git-ignored: study it, never re-upload it.
"""
import argparse, json, os, re, shutil, subprocess, urllib.request


def ffmpeg():
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    import imageio_ffmpeg  # pip install imageio-ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def video_id(url):
    m = re.search(r"(?:shorts/|v=|youtu\.be/)([\w-]{11})", url)
    if not m:
        raise SystemExit(f"not a YouTube URL: {url}")
    return m.group(1)


def get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("urls", nargs="+")
    p.add_argument("--cookies")
    p.add_argument("--cookies-from-browser")
    a = p.parse_args()

    for url in a.urls:
        vid = video_id(url)
        out = os.path.join("study", vid)
        os.makedirs(out, exist_ok=True)
        report = {"id": vid, "url": url}
        try:
            meta = json.loads(get(f"https://www.youtube.com/oembed?url=https://www.youtube.com/shorts/{vid}&format=json"))
            report.update(title=meta["title"], author=meta["author_name"])
        except Exception as e:
            report["metadata_error"] = str(e)

        video = os.path.join(out, "video.mp4")
        cmd = ["yt-dlp", "-f", "bv*[height<=1920]+ba/b", "--merge-output-format", "mp4",
               "--ffmpeg-location", ffmpeg(), "--write-info-json", "-o", video, url]
        if a.cookies:
            cmd += ["--cookies", a.cookies]
        if a.cookies_from_browser:
            cmd += ["--cookies-from-browser", a.cookies_from_browser]
        ok = subprocess.run(cmd).returncode == 0 and os.path.exists(video)

        if ok:
            report["mode"] = "full"
            subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", video, "-vf", "fps=2,scale=360:-2",
                            os.path.join(out, "f_%03d.jpg")], check=True)
            subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", video, "-vf", "fps=1,scale=270:480,tile=6x10",
                            "-frames:v", "1", "-update", "1", os.path.join(out, "sheet.jpg")], check=True)
            cuts = subprocess.run([ffmpeg(), "-i", video, "-vf", "select='gt(scene,0.3)',showinfo", "-an",
                                   "-f", "null", "-"], capture_output=True, text=True).stderr
            report["cuts_sec"] = [round(float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", cuts)]
        else:
            report["mode"] = "preview-frames-only"
            for name in ("frame0", "oar1", "oar2", "oar3"):
                try:
                    data = get(f"https://i.ytimg.com/vi/{vid}/{name}.jpg")
                    with open(os.path.join(out, name + ".jpg"), "wb") as f:
                        f.write(data)
                except Exception:
                    pass

        with open(os.path.join(out, "report.json"), "w") as f:
            json.dump(report, f, indent=2)
        print(f"-> {out} ({report['mode']})")


if __name__ == "__main__":
    main()
