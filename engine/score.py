"""Original synthesized score: piano, pads, bass and drums written from section names, so the music
follows the story (and carries no third-party licence).

board["music"] = {"score": true, "tempo": 100}; every scene sets "cue" to one of CUES."""
from __future__ import annotations
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
CUES = ("open", "soft", "lower", "hush", "cold", "build", "drop", "fall", "rise", "peak", "home")
RNG = np.random.default_rng(5)

# A minor -> F -> C -> G, one chord per bar
CHORDS = [(45, [57, 60, 64]), (41, [53, 57, 60]), (48, [55, 60, 64]), (43, [55, 59, 62])]
TOPLINE = [76, 74, 72, 71, 72, 74, 76, 79]       # the recurring "daughter" motif (two notes per bar)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _t(d):
    return np.arange(int(SR * d)) / SR


def _f(x, kind, freq):
    return sosfilt(butter(2, freq, kind, fs=SR, output="sos"), x)


def piano(m, dur=1.6):
    t, f = _t(dur), hz(m)
    x = sum(a * np.sin(2 * np.pi * f * k * t * (1 + .0004 * k)) * np.exp(-t * (2.0 + k * .9))
            for k, a in enumerate((1.0, .45, .22, .1, .05), 1))
    x *= np.minimum(1, t / .004) * np.minimum(1, (dur - t) / .08)
    return x * .5


def pad(m, dur):
    t, f = _t(dur), hz(m)
    x = sum(2 * ((t * f * d) % 1) - 1 for d in (.996, 1.0, 1.005))
    x = _f(x, "low", min(2600, f * 5))
    return x * np.minimum(1, t / .5) * np.minimum(1, np.maximum(0, dur - t) / .5) * .12


def kick():
    t = _t(.42)
    ph = 2 * np.pi * np.cumsum(48 + 110 * np.exp(-t * 30)) / SR
    return np.sin(ph) * np.exp(-t * 8) + _f(RNG.standard_normal(len(t)), "high", 3000) * np.exp(-t * 300) * .2


def snare():
    t = _t(.3)
    return _f(RNG.standard_normal(len(t)), "band", [900, 6000]) * np.exp(-t * 17) * .7 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * .4


def hat(open_=False):
    t = _t(.2 if open_ else .06)
    return _f(RNG.standard_normal(len(t)), "high", 7500) * np.exp(-t * (18 if open_ else 75)) * .35


def bass(m, dur):
    t, f = _t(dur), hz(m - 12)
    x = np.tanh(2.2 * np.sin(2 * np.pi * f * t)) + .4 * np.sin(4 * np.pi * f * t)
    return x * np.minimum(1, t / .01) * np.minimum(1, (dur - t) / .04) * .42


def strings(m, dur):
    t, f = _t(dur), hz(m)
    vib = 1 + .004 * np.sin(2 * np.pi * 5.4 * t)
    ph = np.cumsum(f * vib) / SR
    x = sum(2 * ((ph * d) % 1) - 1 for d in (.994, 1.006))
    return _f(x, "low", 3400) * np.minimum(1, t / .09) * np.minimum(1, np.maximum(0, dur - t) / .2) * .14


def _put(buf, x, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= len(buf) or i < 0:
        return
    m = min(len(x), len(buf) - i)
    buf[i:i + m, 0] += x[:m] * gain * (1 - max(0, pan))
    buf[i:i + m, 1] += x[:m] * gain * (1 + min(0, pan))


def _reverb(x, seconds=1.6, wet=.2):
    n = int(SR * seconds)
    out = x.copy()
    for ch in range(2):
        ir = _f(RNG.standard_normal(n), "low", 4200) * np.exp(-np.linspace(0, 6.5, n))
        ir /= np.sqrt(np.sum(ir ** 2))
        out[:, ch] += fftconvolve(x[:, ch], ir)[:len(x)] * wet
    return out


def compose(timeline: dict) -> np.ndarray:
    total, spb = timeline["duration"], timeline["spb"]
    n = int(total * SR) + 1
    music = np.zeros((n, 2))
    drums = np.zeros((n, 2))
    pump = np.ones(n)
    beat = 0
    for sc in timeline["scenes"]:
        cue, beats, t0 = sc.get("cue", "soft"), sc["beats"], sc["start"]
        for b in range(beats):
            at, bar, inbar = t0 + b * spb, (beat + b) // 4, (beat + b) % 4
            root, tri = CHORDS[bar % 4]
            big = cue in ("open", "drop", "peak")
            if big:
                full = cue != "open"
                if inbar == 0 or b == 0:
                    for m in tri:
                        _put(music, pad(m + 12, spb * min(4, beats - b) + .15), at, 1.0 if full else .7)
                _put(drums, kick(), at, .95)
                i = int(at * SR); k = int(.26 * SR)
                if i + k < n:
                    pump[i:i + k] *= np.linspace(.35, 1, k)
                if inbar in (1, 3):
                    _put(drums, snare(), at, .8 if full else .5)
                for j in range(4 if cue == "peak" else 2):
                    _put(drums, hat(), at + j * spb / (4 if cue == "peak" else 2), .6 if j else .35, .3 if j % 2 else -.3)
                _put(music, bass(root, spb * .48), at, .75)
                _put(music, bass(root + (12 if inbar == 3 else 0), spb * .48), at + spb / 2, .75)
                for j, m in enumerate((tri[0], tri[1], tri[2], tri[1])):
                    _put(music, piano(m + 12, .5), at + j * spb / 4, .34, (-.4, .4)[j % 2])
                if inbar in (0, 2):
                    note = TOPLINE[(bar * 2 + inbar // 2) % 8]
                    _put(music, strings(note, spb * 2), at, 1.0 if full else .65)
                    if cue == "peak":
                        _put(music, strings(note + 12, spb * 2), at, .5)
            elif cue in ("soft", "lower", "home"):
                if inbar == 0 or b == 0:
                    for m in tri:
                        _put(music, pad(m, spb * min(4, beats - b) + .3), at, .75)
                    _put(music, piano(root, 2.2), at, .65)
                _put(music, piano(tri[inbar % 3] + (0 if cue == "lower" else 12), 1.4), at, .5, -.2)
                if cue != "lower" and inbar in (0, 2):
                    _put(music, piano(TOPLINE[(bar * 2 + inbar // 2) % 8], 2.0), at + spb * .5, .55, .2)
                if cue == "home":
                    _put(music, strings(tri[2] + 12, spb), at, .5)
            elif cue == "hush":                     # one note, then air
                if b in (0, 4):
                    _put(music, piano(69 if b == 0 else 72, 2.6), at, .32)
            elif cue == "cold":
                if b % 4 == 0:
                    for m in (45, 52, 59, 60):
                        _put(music, pad(m, spb * min(4, beats - b) + .4), at, 1.1)
                _put(music, piano([81, 76, 79, 72][b % 4], 1.8), at + spb * .25, .36, .3 if b % 2 else -.3)
                if b >= beats // 2:
                    _put(music, bass(root, spb * .9), at, .35)
            elif cue == "build":
                if b == 0:
                    for m in (45, 57, 64):
                        _put(music, pad(m, spb * beats), at, 1.4)
                div = 2 if b == 0 else (4 if b == 1 else 8)
                for j in range(div if b < beats - 1 else div - 2):
                    _put(drums, snare(), at + j * spb / div, .2 + .55 * (b + j / div) / beats)
                _put(music, piano(64 + b * 4, .8), at, .6)
            elif cue == "fall":                     # heartbeat and a low drone
                if b == 0:
                    _put(music, pad(33, spb * beats), at, 2.2)
                    _put(music, pad(40, spb * beats), at, 1.4)
                if b < 4:
                    _put(drums, kick(), at, .6); _put(drums, kick(), at + spb * .32, .35)
                if b in (1, 3):
                    _put(music, piano(76 if b == 1 else 74, 2.0), at, .4)
            elif cue == "rise":
                if b == 0:
                    for m in (53, 57, 60, 65):
                        _put(music, strings(m, spb * beats), at, .7)
                for j in range(2 if b < beats - 2 else 4):
                    _put(drums, kick(), at + j * spb / (2 if b < beats - 2 else 4), .25 + .5 * b / beats)
                _put(music, piano(65 + 2 * b, .9), at, .5)
        beat += beats
    music *= pump[:, None]
    out = _reverb(music, 1.8, .26) + drums * .78 + _reverb(drums, .7, .07) * .1
    fade = int(SR * .45)
    out[-fade:] *= np.linspace(1, .1, fade)[:, None]
    return out.astype(np.float32)
