"""Voiceover (Kokoro or Piper, both local) and word-level timestamps (faster-whisper)."""
from __future__ import annotations
import difflib
import json
import os
import re
from functools import lru_cache
from pathlib import Path

import soundfile as sf

from . import config as C

@lru_cache(maxsize=1)
def _kokoro():
    from kokoro_onnx import Kokoro
    model = C.MODELS / "kokoro-v1.0.int8.onnx"
    voices = C.MODELS / "voices-v1.0.bin"
    if not model.exists():
        raise FileNotFoundError("Kokoro model missing: run `make models`")
    return Kokoro(str(model), str(voices))

def synth(text: str, out: Path, engine="kokoro", voice="am_michael", speed=1.0) -> float:
    if engine == "kokoro":
        samples, sr = _kokoro().create(text, voice=voice, speed=speed, lang="en-us")
        sf.write(out, samples, sr)
    elif engine == "piper":
        import wave
        from piper import PiperVoice, SynthesisConfig
        pv = PiperVoice.load(str(C.MODELS / f"{voice}.onnx"))
        with wave.open(str(out), "wb") as wf:
            pv.synthesize_wav(text, wf, syn_config=SynthesisConfig(length_scale=1 / speed))
    elif engine == "elevenlabs":
        import requests
        key = os.environ.get("ELEVENLABS_API_KEY")
        if not key:
            raise RuntimeError("ELEVENLABS_API_KEY is not set in .env")
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}", timeout=120,
                          headers={"xi-api-key": key}, json={"text": text, "model_id": "eleven_multilingual_v2"})
        r.raise_for_status()
        mp3 = out.with_suffix(".mp3"); mp3.write_bytes(r.content)
        from .audio import load, SR
        sf.write(out, load(mp3)[:, 0], SR); mp3.unlink()
    else:
        raise ValueError(f"unknown voice engine {engine}")
    info = sf.info(out)
    return info.frames / info.samplerate

@lru_cache(maxsize=1)
def _whisper():
    from faster_whisper import WhisperModel
    return WhisperModel(C.WHISPER, device="cpu", compute_type="int8")

def align(wav: Path, script: str) -> list[dict]:
    """Times come from Whisper, the spelling comes from the script (so captions never contain ASR errors)."""
    segs, _ = _whisper().transcribe(str(wav), word_timestamps=True, language="en", initial_prompt=script)
    heard = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    words = script.split()
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    sm = difflib.SequenceMatcher(a=[norm(w) for w in words], b=[norm(h[0]) for h in heard], autojunk=False)
    times: list = [None] * len(words)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = heard[blk.b + k][1:]
    info = sf.info(wav)
    total = info.frames / info.samplerate
    i = 0
    while i < len(words):           # fill gaps (numbers, names) in proportion to word length
        if times[i] is None:
            j = i
            while j < len(words) and times[j] is None:
                j += 1
            t0 = times[i - 1][1] if i else 0.0
            t1 = times[j][0] if j < len(words) else total
            lengths = [len(w) + 1 for w in words[i:j]]
            acc = t0
            for k, ln in enumerate(lengths):
                step = max(0, t1 - t0) * ln / sum(lengths)
                times[i + k] = (acc, acc + step); acc += step
            i = j
        else:
            i += 1
    return [{"w": w, "start": round(float(a), 3), "end": round(float(b), 3)} for w, (a, b) in zip(words, times)]

def run(board: dict, project: Path, force=False) -> dict:
    """Stage 'voice': one wav per narrated scene plus words.json. Unchanged lines are not re-synthesised."""
    cfg = board.get("voice") or {}
    old = json.loads((project / "words.json").read_text()) if (project / "words.json").exists() else {}
    result = {}
    (project / "voice").mkdir(exist_ok=True)
    for sc in board["scenes"]:
        line = sc.get("narration", "").strip()
        if not line or board.get("mode") != "narrated":
            continue
        key = [line, cfg.get("engine", "kokoro"), cfg.get("voice", "am_michael"), cfg.get("speed", 1.0)]
        wav = project / "voice" / f"{sc['id']}.wav"
        prev = old.get(sc["id"])
        if not force and prev and prev.get("key") == key and wav.exists():
            result[sc["id"]] = prev
            continue
        dur = synth(line, wav, key[1], key[2], key[3])
        result[sc["id"]] = {"key": key, "file": f"voice/{wav.name}", "duration": round(dur, 3), "words": align(wav, line)}
    (project / "words.json").write_text(json.dumps(result, indent=1))
    return result
