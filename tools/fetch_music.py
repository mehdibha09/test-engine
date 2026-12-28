#!/usr/bin/env python3
"""Download music into music/ (git-ignored).

  python3 tools/fetch_music.py                     # your Google Drive folder
  python3 tools/fetch_music.py URL [URL...]        # audio from YouTube via yt-dlp

Only upload tracks you are allowed to use; see CHANNEL.md (copyright).
"""
import os, subprocess, sys

DRIVE = "https://drive.google.com/drive/folders/1DigGY05pG3BF79e6FvLZmbhVxskSu2Gm"


def main():
    os.makedirs("music", exist_ok=True)
    urls = sys.argv[1:]
    if not urls:
        import gdown  # pip install gdown

        for path in gdown.download_folder(DRIVE, output="music", quiet=False) or []:
            # flatten the sub folder gdown may create
            target = os.path.join("music", os.path.basename(path))
            if os.path.abspath(path) != os.path.abspath(target):
                os.replace(path, target)
        return
    for url in urls:
        subprocess.run(["yt-dlp", "-x", "--audio-format", "mp3", "--audio-quality", "0",
                        "-o", "music/%(title)s.%(ext)s", url], check=True)


if __name__ == "__main__":
    main()
