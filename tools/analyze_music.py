#!/usr/bin/env python3
"""Find BPM and the drop of every track so cuts can land on the beat.

  python3 tools/analyze_music.py            -> prints and writes music/analysis.json
Copy "bpm" into story.meta.bpm and "drop" into story.music.drop.
"""
import glob, json, shutil, subprocess
import numpy as np


def ffmpeg():
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def analyze(path, rate=22050, hop=512):
    raw = subprocess.run([ffmpeg(), "-v", "quiet", "-i", path, "-ac", "1", "-ar", str(rate), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    n = len(x) // hop - 4
    fps = rate / hop
    window = np.hanning(2048)
    spec = np.array([np.abs(np.fft.rfft(x[i * hop:i * hop + 2048] * window)) for i in range(n)])
    flux = np.maximum(np.diff(np.log1p(spec), axis=0), 0).sum(1)
    flux -= flux.mean()
    ac = np.correlate(flux, flux, "full")[len(flux) - 1:]
    bpms = np.arange(70, 180, 0.5)
    score = [sum(np.interp(k * 60 * fps / b, np.arange(len(ac)), ac) for k in (1, 2, 4)) for b in bpms]
    rms = np.sqrt([np.mean(x[i * hop:(i + 1) * hop] ** 2) for i in range(n)])
    k = int(4 * fps)
    jumps = [(rms[i:i + k].mean() - rms[i - k:i].mean(), i) for i in range(k, min(n - k, int(75 * fps)))]
    return {"duration": round(len(x) / rate, 1), "bpm": float(bpms[int(np.argmax(score))]),
            "drop": round(float(max(jumps)[1] / fps), 2)}


if __name__ == "__main__":
    result = {}
    for f in sorted(glob.glob("music/*.mp3")):
        result[f] = analyze(f)
        print(f, result[f])
    with open("music/analysis.json", "w") as out:
        json.dump(result, out, indent=2)
