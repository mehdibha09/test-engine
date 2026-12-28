"""Story-driven music edit: the track is re-arranged scene by scene so it follows the picture.

Cuts and timing never change - every effect works in place on the music bed, so the
video stays beat-synced. Each scene gets a default effect from its template; override
it in story.json with "music_fx": "<name>" (or "none").
"""
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 44100

# template -> effect
DEFAULTS = {
    "hook_ground": "open_up",
    "flashback": "old_radio",
    "montage": "pump",
    "start_line": "close_down",
    "running": "pump",
    "injury": "tape_stop",
    "closeup": "underwater",
    "get_up": "rise",
    "stands_watch": "stutter",
    "mentor_runs": "drop",
    "walk_together": "wide",
    "embrace": "dream",
    "ovation": "drop",
    "finish": "echo_out",
}


def _filter(x, cutoff, kind="low", order=2):
    if not x.shape[-1]:
        return x
    return sosfilt(butter(order, cutoff, kind, fs=SR, output="sos"), x, axis=-1)


def _sweep(x, f_from, f_to, block=512):
    """Low-pass whose cutoff glides exponentially from f_from to f_to."""
    out = np.empty_like(x)
    zi = np.zeros((1, x.shape[0], 2))
    n = x.shape[1]
    for i in range(0, n, block):
        f = f_from * (f_to / f_from) ** (i / max(n - block, 1))
        sos = butter(2, min(f, 18000), "low", fs=SR, output="sos")
        out[:, i:i + block], zi = sosfilt(sos, x[:, i:i + block], axis=-1, zi=zi)
    return out


def _reverb(x, seconds, wet):
    rng = np.random.default_rng(7)
    t = np.arange(int(seconds * SR)) / SR
    ir = rng.standard_normal((2, len(t))) * np.exp(-t * 5.0 / seconds)
    ir /= np.sqrt((ir ** 2).sum(axis=1, keepdims=True))
    tail = fftconvolve(x, ir, axes=1)[:, : x.shape[1]]
    return x * (1 - wet * 0.5) + _filter(tail, 6000) * wet


def _widen(x, amount):
    mid, side = x.mean(0), (x[0] - x[1]) / 2
    # a short delay on the mid adds width even when the source is nearly mono
    delay = int(0.012 * SR)
    side = side * (1 + amount) + np.concatenate([np.zeros(delay), mid[:-delay]])[: len(mid)] * amount * 0.25
    return np.stack([mid + side, mid - side])


def _pump(x, start, beats, depth=0.6):
    """Duck on every beat and swell back (side-chain feel)."""
    t = (np.arange(x.shape[1]) + start) / SR
    if not len(beats):
        return x
    k = np.searchsorted(beats, t, side="right") - 1
    since = np.where(k >= 0, t - beats[np.maximum(k, 0)], 1.0)
    gain = 1 - depth * np.exp(-since / 0.13) * np.minimum(1, since / 0.006)
    return x * gain


def _tape_stop(x, at, length=0.65):
    """Playback slows to a halt at `at` samples, then returns muffled and quiet."""
    out = x.copy()
    n = min(int(length * SR), x.shape[1] - at)
    if n <= 0:
        return out
    speed = (1 - np.linspace(0, 1, n)) ** 1.4
    pos = at + np.cumsum(speed)
    idx = np.arange(x.shape[1])
    for c in range(2):
        out[c, at:at + n] = np.interp(pos, idx, x[c]) * np.linspace(1, 0.5, n)
    rest = at + n
    if rest < x.shape[1]:
        back = _filter(x[:, rest:], 420)
        out[:, rest:] = back * np.clip((np.arange(back.shape[1]) / SR - 0.35) / 1.2, 0, 1) * 0.45
    return out


def _stutter(x, beat, gap=0.12):
    """Beat-repeat that doubles in speed, then a short silence right before the drop."""
    out = x.copy()
    n = x.shape[1]
    end = n - int(gap * SR)
    pos = max(0, end - int(beat * 2 * SR))
    fade = int(0.004 * SR)
    for size, repeats in ((beat / 2, 2), (beat / 4, 2), (beat / 8, 4)):
        length = int(size * SR)
        if pos + length > n:
            break
        piece = x[:, pos:pos + length].copy()
        piece[:, :fade] *= np.linspace(0, 1, fade)
        piece[:, -fade:] *= np.linspace(1, 0, fade)
        for _ in range(repeats):
            take = max(0, min(length, end - pos))
            out[:, pos:pos + take] = piece[:, :take]
            pos += take
    out[:, end:] = 0
    return out


def _echo_out(x, beat):
    """The last two beats dissolve into filtered echoes."""
    out = x.copy()
    n = x.shape[1]
    step = int(beat * SR / 2)
    cut = max(step, n - step * 4)
    piece = _filter(x[:, cut - step:cut], 2500)
    out[:, cut:] *= np.linspace(1, 0, n - cut) ** 2
    for k, at in enumerate(range(cut, n, step)):
        take = min(step, n - at)
        out[:, at:at + take] += piece[:, :take] * 0.7 ** k
    return out


def _apply(name, x, lead, scene, beats, beat, start):
    """x includes `lead` samples of context before the scene (warms filters and tails)."""
    if name == "open_up":
        return np.concatenate([_filter(x[:, :lead], 700), _sweep(x[:, lead:], 700, 17000)], axis=1)
    if name == "close_down":
        return np.concatenate([x[:, :lead], _sweep(x[:, lead:], 14000, 380)], axis=1)
    if name == "rise":
        body = _sweep(x[:, lead:], 350, 16000)
        return np.concatenate([_filter(x[:, :lead], 350), body], axis=1)
    if name == "old_radio":
        return np.tanh(_filter(_filter(x, 320, "high"), 3200) * 2.2) * 0.6
    if name == "pump":
        return _pump(x, start, beats)
    if name == "tape_stop":
        return _tape_stop(x, lead + int(scene.get("snap_at", 0.55) * SR))
    if name == "underwater":
        return _reverb(_filter(x, 520, order=4), 1.6, 0.55)
    if name == "stutter":
        return np.concatenate([x[:, :lead], _stutter(x[:, lead:], beat)], axis=1)
    if name == "drop":
        return _widen(_pump(x + _filter(x, 140) * 0.7, start, beats, 0.35), 0.5) * 0.92
    if name == "wide":
        return _reverb(_widen(x, 0.8), 1.2, 0.22)
    if name == "dream":
        return _reverb(_filter(x, 2400), 2.0, 0.5)
    if name == "echo_out":
        return np.concatenate([x[:, :lead], _echo_out(x[:, lead:], beat)], axis=1)
    raise ValueError(f"unknown music_fx '{name}'")


def arrange(bed, timeline):
    """Return an edited copy of the stereo music bed (2, samples)."""
    beats = np.asarray(timeline.get("beats", []), dtype=float)
    beat = 60.0 / timeline["tempo"] if timeline.get("tempo") else 0.6
    while beat < 0.4:  # some trackers report double time
        beat *= 2
    out = bed.copy()
    total = bed.shape[1]
    for scene in timeline["scenes"]:
        name = scene.get("music_fx", DEFAULTS.get(scene["template"], "none"))
        a = int(scene["start"] * SR)
        b = min(total, int((scene["start"] + scene["seconds"]) * SR))
        if name == "none" or b <= a:
            continue
        lead = min(a, SR // 2)
        part = _apply(name, bed[:, a - lead:b].copy(), lead, scene, beats, beat, a - lead)
        out[:, a:b] = part[:, lead:]
        # crossfade into the previous scene; very short before the drop so the silence stays clean
        xf = min(lead, int((0.004 if name == "drop" else 0.03) * SR))
        if xf:
            ramp = np.linspace(0, 1, xf)
            out[:, a - xf:a] = out[:, a - xf:a] * (1 - ramp) + part[:, lead - xf:lead] * ramp
    return out
