"""Music analysis and montage, synthesized sound effects, ducking and loudness mastering.
All sound effects are generated here from noise and sine waves, so they carry no third-party licence."""
from __future__ import annotations
import json
import subprocess
from pathlib import Path

import numpy as np
import pyloudnorm as pyln
import soundfile as sf

from . import config as C

SR = 48000
RNG = np.random.default_rng(12)

def load(path, sr=SR) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(sr), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

def analyze(path: Path) -> dict:
    """Tempo, beat grid and the strongest drop of a track (cached next to the file)."""
    cache = path.with_suffix(".beats.json")
    if cache.exists():
        return json.loads(cache.read_text())
    import librosa
    y = load(path, 22050).mean(1)
    tempo, beats = librosa.beat.beat_track(y=y, sr=22050, units="time")
    tempo = float(np.atleast_1d(tempo)[0])
    rms = np.array([np.sqrt(np.mean(y[int(a * 22050):int(b * 22050)] ** 2) + 1e-9) for a, b in zip(beats[:-1], beats[1:])])
    best, drop = -1e9, 16
    for i in range(16, len(rms) - 40):
        score = rms[i:i + 16].mean() * 2 - rms[i - 8:i].mean()      # loud after, quiet before
        if score > best:
            best, drop = score, i
    out = {"file": path.name, "tempo": tempo, "beats": [round(float(b), 4) for b in beats], "drop_index": int(drop)}
    cache.write_text(json.dumps(out))
    return out


# ---------- synthesized effects ----------
def _env(n, a=0.005, decay=4.0):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t * decay)

def _lp(x, cutoff):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, cutoff, "low", fs=SR, output="sos"), x)

def _bp(x, lo, hi):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)

def _sine(freq):
    return np.sin(2 * np.pi * np.cumsum(freq) / SR)

def sfx(kind: str, length: float | None = None) -> np.ndarray:
    def n(d): return int(SR * (length or d))
    def noise(k): return RNG.standard_normal(k)
    if kind == "impact":
        k = n(.9); x = _sine(np.linspace(110, 38, k)) * _env(k, .002, 5) + _lp(noise(k), 1800) * _env(k, .001, 22) * .8
    elif kind == "boom":
        k = n(1.8); x = _sine(np.linspace(70, 28, k)) * _env(k, .004, 2.2) + _lp(noise(k), 300) * _env(k, .01, 4) * 1.4
    elif kind == "whoosh":
        k = n(.55); e = np.sin(np.linspace(0, np.pi, k)) ** 3; x = _bp(noise(k), 300, 4200) * e * .7
    elif kind == "riser":
        k = n(1.8); ramp = np.linspace(0, 1, k) ** 2.4
        x = _bp(noise(k), 600, 7000) * ramp * .5 + _sine(np.linspace(180, 900, k)) * ramp * .25
    elif kind == "tick":
        k = n(.09); x = _bp(noise(k), 2000, 6000) * _env(k, .001, 70)
    elif kind == "heartbeat":
        k = n(.8); x = np.zeros(k)
        for off, g_ in ((0, 1.0), (.22, .7)):
            i = int(off * SR); m = k - i
            x[i:] += _sine(np.linspace(75, 40, m)) * _env(m, .004, 14) * g_
    elif kind == "wind":
        k = n(3.0); lfo = 0.6 + 0.4 * np.sin(np.linspace(0, 9, k))
        x = _bp(noise(k), 150, 900) * lfo * np.minimum(1, np.minimum(np.arange(k), k - np.arange(k)) / (SR * .5)) * .5
    elif kind == "cheer":
        k = n(2.6); e = np.minimum(1, np.arange(k) / (SR * .35)) * np.minimum(1, (k - np.arange(k)) / (SR * .9))
        x = _bp(noise(k), 400, 3200) * e * (0.75 + .25 * _lp(noise(k), 9) * 8) * .45
    elif kind == "shatter":
        k = n(.8); x = _bp(noise(k), 2500, 11000) * _env(k, .001, 9) * .6
        for _ in range(18):
            i = int(RNG.random() * k * .5); m = min(k - i, 2500)
            x[i:i + m] += np.sin(2 * np.pi * RNG.uniform(2500, 7000) * np.arange(m) / SR) * _env(m, .001, 90) * .35
    elif kind == "bell":
        k = n(3.0); t = np.arange(k) / SR
        x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in
                ((440, .5, 1.1), (1108, .3, 1.7), (1340, .2, 2.2), (2210, .12, 3.0), (220, .25, .9)))
    elif kind == "footsteps":
        k = n(2.0); x = np.zeros(k)
        for i in range(0, k - 3000, int(SR * .3)):
            x[i:i + 3000] += _lp(noise(3000), 700) * _env(3000, .002, 60) * 1.6
    elif kind == "crack":          # ice giving way: sharp snaps over a low groan
        k = n(.9); x = _bp(noise(k), 90, 420) * _env(k, .02, 4) * .7
        for _ in range(14):
            i = int(RNG.random() ** 1.6 * k * .7); m = min(k - i, 1400)
            x[i:i + m] += _bp(noise(m), 1500, 9000) * _env(m, .0005, 160) * RNG.uniform(.5, 1.4)
    elif kind == "splash":
        k = n(1.4); x = _lp(noise(k), 2600) * _env(k, .01, 3.5) + _sine(np.linspace(140, 40, k)) * _env(k, .005, 5)
    elif kind == "bubbles":
        k = n(1.6); x = np.zeros(k)
        for _ in range(46):
            i = int(RNG.random() * k * .85); m = min(k - i, int(SR * .05))
            f0 = RNG.uniform(260, 900)
            x[i:i + m] += _sine(np.linspace(f0, f0 * 2.1, m)) * _env(m, .004, 60) * RNG.uniform(.3, 1)
    elif kind == "punch":          # fist on ice heard under water: dull thud plus a brittle tick
        k = n(.45); x = _sine(np.linspace(150, 46, k)) * _env(k, .001, 11) + _lp(noise(k), 700) * _env(k, .001, 30) * 1.3
        x[:2400] += _bp(noise(2400), 2500, 8000) * _env(2400, .0005, 110) * .5
    elif kind == "gasp":
        k = n(.75); e = np.minimum(1, np.arange(k) / (SR * .28)) * np.minimum(1, (k - np.arange(k)) / (SR * .18))
        x = _bp(noise(k), 700, 2600) * e
    else:
        raise ValueError(f"unknown sound effect: {kind}")
    peak = np.max(np.abs(x)) or 1
    x = (x / peak).astype(np.float32)
    return np.stack([x, x], 1)

SFX_KINDS = ["impact", "boom", "whoosh", "riser", "tick", "heartbeat", "wind", "cheer", "shatter", "bell", "footsteps",
             "crack", "splash", "bubbles", "punch", "gasp"]
# level relative to the music bed (measured references put hits at or above the music)
SFX_GAIN = {"impact": .8, "boom": .9, "whoosh": .45, "riser": .4, "tick": .3, "heartbeat": .9, "wind": .5,
            "cheer": .55, "shatter": .55, "bell": .4, "footsteps": .35,
            "crack": .8, "splash": .9, "bubbles": .4, "punch": 1.0, "gasp": .6}

def add(buf, x, at, gain=1.0):
    i = int(at * SR)
    if i < 0:
        x, i = x[-i:], 0
    m = min(len(x), len(buf) - i)
    if m > 0:
        buf[i:i + m] += x[:m] * gain

def _smooth(env, attack=.05, release=.3):
    hop = 480
    out = np.empty(len(env) // hop + 1)
    v = 0.0
    for k in range(len(out)):
        target = float(np.max(env[k * hop:(k + 1) * hop], initial=0))
        coef = np.exp(-hop / SR / (attack if target > v else release))
        v = target + (v - target) * coef
        out[k] = v
    return np.interp(np.arange(len(env)), np.arange(len(out)) * hop, out)

def limiter(x, ceiling_db):
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    ceil = 10 ** (ceiling_db / 20)
    peak = np.max(np.abs(x), 1)
    gain = np.minimum(1.0, ceil / np.maximum(peak, 1e-9))
    w = int(SR * .006)
    gain = uniform_filter1d(minimum_filter1d(gain, 2 * w), w)
    return np.clip(x * gain[:, None], -ceil, ceil).astype(np.float32)

def master(x, lufs=C.LUFS, ceiling=C.TRUE_PEAK - .8):
    meter = pyln.Meter(SR)
    for _ in range(3):
        cur = meter.integrated_loudness(x)
        x = limiter(x * 10 ** ((lufs - cur) / 20), ceiling)
    return x

def mix(timeline: dict, board: dict, project: Path) -> Path:
    total = timeline["duration"]
    out = np.zeros((int(total * SR) + 1, 2), np.float32)
    voice = np.zeros_like(out)
    music = board.get("music") or {}
    if music.get("file") and (C.MUSIC / music["file"]).exists():
        track = load(C.MUSIC / music["file"])
        start = int(max(0, music.get("start", 0)) * SR)
        bed = track[start:start + len(out)]
        bed = np.pad(bed, ((0, len(out) - len(bed)), (0, 0)))
    else:
        bed = synth_beat(total, music.get("tempo", 100.0))
    bed = bed / (np.sqrt(np.mean(bed ** 2)) + 1e-9) * 0.16
    env = np.ones(len(out), np.float32)
    for sc in timeline["scenes"]:
        a, b = int(sc["start"] * SR), int(sc["end"] * SR)
        mode = sc.get("music", "full")
        level = {"full": 1.0, "drop": 1.15, "duck": .45, "low": .28, "mute": .03}[mode]
        env[a:b] = level
    from scipy.ndimage import uniform_filter1d
    wet = np.zeros(len(out), np.float32)        # scenes under water hear the music through the water
    for sc in timeline["scenes"]:
        if sc.get("muffle"):
            wet[int(sc["start"] * SR):int(sc["end"] * SR)] = 1.0
    if wet.any():
        wet = uniform_filter1d(wet, int(SR * .09))[:, None]
        dull = np.stack([_lp(bed[:, 0], 950), _lp(bed[:, 1], 950)], 1).astype(np.float32)
        bed = (bed * (1 - wet) + dull * 1.2 * wet).astype(np.float32)
    bed *= uniform_filter1d(env, int(SR * .04))[:, None]
    n = len(out)
    fade = int(SR * .02)
    bed[:fade] *= np.linspace(0, 1, fade)[:, None]
    bed[n - int(SR * .5):] *= np.linspace(1, 0, int(SR * .5))[:, None]

    for sc in timeline["scenes"]:
        if sc.get("voice"):
            v, sr = sf.read(project / sc["voice"], dtype="float32")
            if sr != SR:
                v = load(project / sc["voice"])[:, 0]
            v = v if v.ndim == 1 else v.mean(1)
            v = v / (np.max(np.abs(v)) + 1e-9) * .75
            add(voice, np.stack([v, v], 1), sc["start"] + .12)
        for snd in sc.get("sounds", []):
            at = sc["start"] + snd.get("at", 0) * sc.get("spb", timeline["spb"])
            x = sfx(snd["type"], snd.get("length"))
            if snd["type"] == "riser":
                at -= len(x) / SR            # a riser ends on its cue
            add(out, x, at, SFX_GAIN[snd["type"]] * .42 * snd.get("gain", 1.0))
    if np.any(voice):   # sidechain ducking: music and effects drop about 10 dB under speech
        e = _smooth(np.clip(np.abs(voice[:, 0]) * 6, 0, 1), .04, .35)
        duck = (1 - 0.68 * e)[:, None]
        bed *= duck
        out *= (1 - 0.35 * e)[:, None]
    mixed = master((bed + out + voice * 1.15).astype(np.float32))
    path = project / "audio.wav"
    sf.write(path, mixed, SR, subtype="PCM_16")
    return path

def synth_beat(total, tempo):
    """Royalty-free fallback bed (own synthesis) used when the music folder is empty."""
    out = np.zeros((int(total * SR) + 1, 2), np.float32)
    spb = 60 / tempo
    kick, hat = sfx("impact", .4), sfx("tick")
    for i in range(int(total / spb) + 1):
        add(out, kick, i * spb, .8 if i % 4 in (0, 2) else .5)
        add(out, hat, (i + .5) * spb, .25)
        t = np.arange(int(SR * spb)) / SR
        note = [55, 55, 65.4, 49][(i // 4) % 4]
        bass = (np.tanh(3 * np.sin(2 * np.pi * note * t)) * np.exp(-t * 2.5) * .35).astype(np.float32)
        add(out, np.stack([bass, bass], 1), i * spb)
    return out
