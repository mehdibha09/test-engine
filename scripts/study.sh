#!/usr/bin/env bash
# Analyse reference shorts: metadata, contact sheet (1 fps), scene changes, loudness.
# Needs yt-dlp and ffmpeg.   Usage: bash scripts/study.sh <url> [url...]
set -euo pipefail
mkdir -p .study && cd .study
for url in "$@"; do
  id=$(yt-dlp --print id "$url")
  yt-dlp --js-runtimes node --write-info-json -S "res:720" -o "$id.%(ext)s" "$url"
  video=$(ls "$id".{mp4,webm,mkv} 2>/dev/null | head -1)
  seconds=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$video")
  rows=$(awk -v s="$seconds" 'BEGIN { print int((s + 5) / 6) }')
  ffmpeg -v error -y -i "$video" -vf "fps=1,scale=216:384,tile=6x${rows}:padding=4" -frames:v 1 "$id-sheet.jpg"
  echo "== $id (${seconds}s)"
  echo -n "scene changes at: "
  ffmpeg -i "$video" -vf "select='gt(scene,0.25)',showinfo" -an -f null - 2>&1 | grep -o "pts_time:[0-9.]*" | cut -d: -f2 | tr '\n' ' ' || true
  echo
  ffmpeg -i "$video" -af ebur128 -f null - 2>&1 | grep -A3 "Integrated" | grep "I:" || true
done
