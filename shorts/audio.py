"""Music analysis (beats + drop), synthesized sound design and the final mix."""
import wave
from pathlib import Path

import numpy as np

from .config import MUSIC
from .music_edit import arrange

SR = 44100


def load(path, sr=SR):
    import librosa

    y, _ = librosa.load(str(path), sr=sr, mono=False)
    return np.atleast_2d(y)


def find_drop(mono, sr, min_t=6.0, max_t=75.0):
    """Moment where loudness jumps hardest: mean(next 2s) - mean(previous 3s)."""
    hop = sr // 10
    rms = np.array([np.sqrt(np.mean(mono[i:i + hop] ** 2)) for i in range(0, len(mono) - hop, hop)])
    best, best_t = -1.0, min_t
    for i in range(int(min_t * 10), min(int(max_t * 10), len(rms) - 20)):
        jump = rms[i:i + 20].mean() - rms[i - 30:i].mean()
        if jump > best:
            best, best_t = jump, i / 10
    # snap to the first strong transient after the window start
    i = int(best_t * 10)
    local = np.diff(rms[i - 5:i + 15])
    return (i - 5 + int(np.argmax(local)) + 1) / 10


def beats(mono, sr):
    import librosa

    tempo, frames = librosa.beat.beat_track(y=mono, sr=sr)
    return float(np.atleast_1d(tempo)[0]), librosa.frames_to_time(frames, sr=sr)


def pick_track(story):
    path = MUSIC / story["music"]["file"]
    if path.exists():
        return path
    others = sorted(MUSIC.glob("*.mp3"))
    if others:
        print(f"! {path.name} not found, using {others[0].name}")
        return others[0]
    print("! no music found in engine/music - run `python -m shorts fetch-music`. Using synth pad.")
    return None


def plan_timeline(story):
    """Snap scene cuts to the beat and line the marked scene up with the music drop."""
    scenes = [dict(s) for s in story["scenes"]]
    starts = np.concatenate([[0], np.cumsum([s["seconds"] for s in scenes])]).astype(float)
    path = pick_track(story)
    offset, tempo, music, hits = 0.0, 0.0, None, []
    if path:
        music = load(path)
        mono = music.mean(0)
        tempo, grid = beats(mono, SR)
        drop_scene = next((i for i, s in enumerate(scenes) if s.get("drop")), None)
        if drop_scene is not None:
            # the hit must be late enough in the track that the song starts on frame 0
            drop = story["music"].get("drop_at") or find_drop(mono, SR, min_t=max(6.0, float(starts[drop_scene])))
            offset = drop - starts[drop_scene]
        offset = story["music"].get("offset", max(offset, 0.0))
        local = grid - offset
        hits = [round(float(b), 4) for b in local if 0 <= b <= starts[-1]]
        for i in range(1, len(starts) - 1):
            if scenes[i].get("drop"):
                continue
            near = local[np.argmin(np.abs(local - starts[i]))] if len(local) else starts[i]
            if abs(near - starts[i]) <= 0.33:
                starts[i] = near
    for i, s in enumerate(scenes):
        s["start"] = float(starts[i])
        s["seconds"] = float(starts[i + 1] - starts[i])
        if s["template"] == "montage" and tempo:
            beat = 60.0 / tempo
            s["beat"] = beat * 2 if beat < 0.45 else beat
    return {"scenes": scenes, "duration": float(starts[-1]), "offset": float(offset), "tempo": tempo,
            "beats": hits,
            "track": path.name if path else None, "music": music}


# ---------------------------------------------------------------- sound design
def _t(d):
    return np.linspace(0, d, int(d * SR), endpoint=False)


def _lp(x, cutoff, order=2):
    from scipy.signal import butter, sosfilt

    return sosfilt(butter(order, cutoff, "low", fs=SR, output="sos"), x)


def _bp(x, lo, hi):
    from scipy.signal import butter, sosfilt

    return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def sfx(name, d=None, seed=1):
    rng = np.random.default_rng(seed)
    if name == "boom":
        t = _t(1.4)
        return np.sin(2 * np.pi * np.cumsum(38 + 90 * np.exp(-t * 9)) / SR) * np.exp(-t * 3.2) * 0.9 \
            + _lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 14) * 0.5
    if name == "whoosh":
        t = _t(0.55)
        env = np.sin(np.pi * t / 0.55) ** 2
        n = rng.standard_normal(len(t))
        return (_bp(n, 300, 1400) * (1 - t / 0.55) + _bp(n, 1400, 6000) * (t / 0.55)) * env * 0.55
    if name == "snap":
        t = _t(0.6)
        n = rng.standard_normal(len(t))
        click = _bp(n, 900, 7000) * (np.exp(-t * 70) + 0.7 * np.exp(-np.maximum(t - 0.05, 0) * 90) * (t > 0.05))
        thud = np.sin(2 * np.pi * 70 * t) * np.exp(-t * 9)
        return click * 1.2 + thud * 0.8
    if name == "gun":
        t = _t(0.7)
        return _lp(rng.standard_normal(len(t)), 5200) * np.exp(-t * 17) * 1.3 + np.sin(2 * np.pi * 95 * t) * np.exp(-t * 12) * 0.6
    if name == "heartbeat":
        t = _t(d or 2.0)
        out = np.zeros(len(t))
        for beat in np.arange(0.05, (d or 2.0) - 0.3, 0.72):
            for off, vol in ((0.0, 1.0), (0.2, 0.7)):
                u = t - beat - off
                out += (u > 0) * np.sin(2 * np.pi * 52 * u) * np.exp(-np.maximum(u, 0) * 17) * vol
        return out * 0.95
    if name == "crowd":
        d = d or 3.0
        t = _t(d)
        roar = _bp(rng.standard_normal(len(t)), 280, 2600)
        swell = 0.75 + 0.25 * _lp(rng.standard_normal(len(t)), 5) * 8
        return roar * swell * np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 0.7) * 0.34
    if name == "steps":
        d = d or 2.0
        t = _t(d)
        out = np.zeros(len(t))
        for k, at in enumerate(np.arange(0, d - 0.1, 0.19)):
            u = t - at
            out += (u > 0) * np.exp(-np.maximum(u, 0) * 55) * (1 if k % 2 else 0.75)
        return _lp(rng.standard_normal(len(t)), 700) * out * 1.4
    if name == "riser":
        d = d or 1.5
        t = _t(d)
        tone = np.sin(2 * np.pi * np.cumsum(180 + 900 * (t / d) ** 2) / SR) * 0.25
        return (tone + _bp(rng.standard_normal(len(t)), 800, 7000) * 0.5) * (t / d) ** 2.5 * 0.7
    if name == "ting":
        t = _t(1.3)
        return sum(np.sin(2 * np.pi * f * t) * a for f, a in ((1318, 0.3), (1976, 0.18), (2637, 0.1))) * np.exp(-t * 3.4)
    raise ValueError(f"unknown sfx '{name}'")


def mix(timeline, story, out_path: Path):
    total = int(timeline["duration"] * SR)
    bed = np.zeros((2, total))
    music = timeline.pop("music")
    if music is not None:
        if music.shape[0] == 1:
            music = np.repeat(music, 2, axis=0)
        start = int(timeline["offset"] * SR)
        src_from, dst_from = max(start, 0), max(-start, 0)
        n = max(0, min(total - dst_from, music.shape[1] - src_from))
        bed[:, dst_from:dst_from + n] = music[:2, src_from:src_from + n]
        if story["music"].get("edit", True):
            bed = arrange(bed, timeline)
    else:
        t = _t(timeline["duration"])[:total]
        bed += sum(np.sin(2 * np.pi * f * t) for f in (110, 164.8, 220)) * 0.08

    gain = np.full(total, story["music"].get("volume", 0.85))
    fade = int(0.25 * SR)
    gain[:fade] *= np.linspace(0.5, 1, fade)
    tail = int(0.45 * SR)
    gain[-tail:] *= np.linspace(1, 0.1, tail)

    effects = np.zeros(total)
    for i, sc in enumerate(timeline["scenes"]):
        for cue in sc.get("sfx", []):
            at = int((sc["start"] + cue.get("at", 0)) * SR)
            wave_ = sfx(cue["name"], cue.get("seconds"), seed=i + 1) * cue.get("gain", 1.0)
            if at < 0:
                wave_, at = wave_[-at:], 0
            n = min(len(wave_), total - at)
            effects[at:at + n] += wave_[:n]
            if cue.get("duck"):  # the music drops away so the hit lands in silence
                length = int(cue["duck"] * SR)
                end = min(total, at + length)
                back = int(0.35 * SR)
                gain[at:end] *= 0.14
                stop = min(total, end + back)
                gain[end:stop] *= np.linspace(0.14, 1, stop - end)
    out = bed * gain + effects[None, :] * 0.6
    out = np.tanh(out * 1.05) * 0.94
    pcm = (out.T * 32767).astype(np.int16)
    with wave.open(str(out_path), "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes(pcm.tobytes())
