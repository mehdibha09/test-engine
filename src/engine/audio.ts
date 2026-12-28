// Original soundtrack + sound effects synthesised from scratch: no samples, no copyright claims.
import { TAU, clamp, rng } from "./math.ts";
import { storyDuration } from "./types.ts";
import type { SfxName, Story } from "./types.ts";

export const SAMPLE_RATE = 44100;
const SR = SAMPLE_RATE;
const BPM = 130;
const BEAT = 60 / BPM;

type Stereo = [Float32Array, Float32Array];

function add(out: Stereo, at: number, seconds: number, gain: number, fn: (t: number) => number, pan = 0) {
  const start = Math.max(0, Math.floor(at * SR));
  const end = Math.min(out[0].length, start + Math.floor(seconds * SR));
  for (let i = start; i < end; i++) {
    const t = (i - start) / SR;
    const fade = Math.min(1, t / 0.003, (end - i) / (SR * 0.01));
    const v = fn(t) * gain * fade;
    out[0][i] += v * (1 - Math.max(0, pan));
    out[1][i] += v * (1 + Math.min(0, pan));
  }
}

function noise(seed: number) {
  const r = rng(seed);
  return () => r() * 2 - 1;
}

/** One-pole low-pass wrapper. */
function lp(cutoff: number) {
  let y = 0;
  const a = 1 - Math.exp((-TAU * cutoff) / SR);
  return (x: number) => (y += a * (x - y));
}

const hz = (midi: number) => 440 * Math.pow(2, (midi - 69) / 12);

function kick(out: Stereo, at: number, gain: number) {
  add(out, at, 0.34, gain, (t) => Math.sin(TAU * (48 * t + 5.5 * (1 - Math.exp(-t * 34)))) * Math.exp(-t * 10));
}
function clap(out: Stereo, at: number, gain: number) {
  const n = noise(3);
  const f = lp(3200);
  add(out, at, 0.22, gain, (t) => f(n()) * (Math.exp(-t * 22) + (t < 0.03 ? 0.6 : 0)));
}
function hat(out: Stereo, at: number, gain: number, seed: number) {
  const n = noise(seed);
  const f = lp(6000);
  add(out, at, 0.05, gain, (t) => {
    const x = n();
    return (x - f(x)) * Math.exp(-t * 90);
  }, seed % 2 ? 0.25 : -0.25);
}
function bass(out: Stereo, at: number, len: number, midi: number, gain: number) {
  const f = hz(midi);
  add(out, at, len, gain, (t) => Math.tanh(Math.sin(TAU * f * t) * 2.2) * Math.exp(-t * 1.7));
}
function cowbell(out: Stereo, at: number, midi: number, gain: number) {
  const f = hz(midi);
  const sq = (x: number) => (Math.sin(x) > 0 ? 1 : -1);
  const low = lp(4200);
  add(out, at, 0.3, gain, (t) => low((sq(TAU * f * t) + sq(TAU * f * 1.48 * t)) * 0.5) * Math.exp(-t * 12), 0.18);
}
function pluck(out: Stereo, at: number, midi: number, gain: number) {
  const f = hz(midi);
  for (const [delay, g, pan] of [[0, 1, -0.2], [BEAT * 0.75, 0.35, 0.45], [BEAT * 1.5, 0.14, -0.45]]) {
    add(out, at + delay, 1.3, gain * g, (t) => (Math.sin(TAU * f * t) + 0.35 * Math.sin(TAU * 2 * f * t) * Math.exp(-t * 6)) * Math.exp(-t * 3.4), pan);
  }
}
function pad(out: Stereo, at: number, len: number, notes: number[], gain: number) {
  notes.forEach((m, i) => {
    for (const side of [-1, 1]) {
      const f = hz(m) * (1 + side * 0.0035);
      const low = lp(900);
      add(out, at, len + 0.25, gain, (t) => {
        const saw = 2 * ((t * f + i * 0.13) % 1) - 1;
        const env = Math.min(1, t / 0.45) * Math.min(1, Math.max(0, (len + 0.25 - t) / 0.45));
        return low(saw) * env;
      }, side * 0.7);
    }
  });
}

export function playSfx(out: Stereo, name: SfxName, at: number) {
  switch (name) {
    case "boom": {
      const n = noise(21);
      const f = lp(500);
      add(out, at, 1.6, 0.85, (t) => Math.sin(TAU * (34 * t + 2.4 * (1 - Math.exp(-t * 20)))) * Math.exp(-t * 2.8) + f(n()) * Math.exp(-t * 7) * 0.8);
      break;
    }
    case "whoosh": {
      const n = noise(22);
      let y = 0;
      add(out, at - 0.18, 0.55, 0.62, (t) => {
        const k = t / 0.55;
        y += (0.02 + 0.35 * k * k) * (n() - y);
        return y * Math.pow(Math.sin(Math.PI * clamp(k)), 2);
      });
      break;
    }
    case "crack": {
      const r = rng(23);
      const n = noise(24);
      for (let i = 0; i < 9; i++) add(out, at + i * 0.028 + r() * 0.02, 0.05, 0.6 * (1 - i / 12), (t) => n() * Math.exp(-t * 130), r() - 0.5);
      add(out, at, 0.25, 0.4, (t) => Math.sin(TAU * 140 * t) * Math.exp(-t * 26));
      break;
    }
    case "bell":
      for (const [ratio, g] of [[1, 1], [2.0, 0.6], [2.76, 0.42], [5.4, 0.22]]) {
        add(out, at, 2.6, 0.24 * g, (t) => Math.sin(TAU * 392 * ratio * t) * Math.exp(-t * (1.3 + ratio * 0.35)));
      }
      break;
    case "heartbeat":
      for (let i = 0; i < 3; i++) {
        kick(out, at + i * 0.86, 0.62);
        kick(out, at + i * 0.86 + 0.22, 0.4);
      }
      break;
    case "riser": {
      const n = noise(25);
      const f = lp(2600);
      add(out, at, 1.5, 0.34, (t) => (f(n()) * 0.8 + Math.sin(TAU * (160 * t + 190 * t * t)) * 0.35) * Math.pow(t / 1.5, 2.4));
      break;
    }
    case "chain": {
      const r = rng(26);
      for (let i = 0; i < 16; i++) {
        const f = 1700 + r() * 2600;
        add(out, at + r() * 0.9, 0.09, 0.13, (t) => Math.sin(TAU * f * t) * Math.sin(TAU * f * 1.41 * t) * Math.exp(-t * 55), r() - 0.5);
      }
      break;
    }
    case "tick":
      add(out, at, 0.04, 0.3, (t) => Math.sin(TAU * 1900 * t) * Math.exp(-t * 160));
      break;
    case "shine":
      [74, 81, 86, 89, 93].forEach((m, i) => add(out, at + i * 0.07, 1.6, 0.09, (t) => Math.sin(TAU * hz(m) * t) * Math.exp(-t * 2.6), (i - 2) * 0.22));
      break;
  }
}

// D minor: i - VI - III - VII
const CHORDS = [
  { root: 38, pad: [50, 57, 62, 65] },
  { root: 34, pad: [46, 53, 58, 62] },
  { root: 41, pad: [53, 57, 60, 65] },
  { root: 36, pad: [48, 55, 60, 64] },
];
const RIFF = [74, 0, 74, 77, 0, 72, 74, 0, 69, 0, 72, 74, 0, 69, 67, 65];
const THEME = [74, 0, 69, 0, 72, 0, 65, 67];

export function synthesize(story: Story, opts: { music: boolean; sfx: boolean }): Stereo {
  const total = storyDuration(story);
  const length = Math.ceil(total * SR);
  const out: Stereo = [new Float32Array(length), new Float32Array(length)];
  const scenes: { start: number; energy: number; end: number }[] = [];
  let at = 0;
  for (const s of story.scenes) {
    scenes.push({ start: at, end: at + s.duration, energy: s.energy ?? 0.4 });
    at += s.duration;
  }
  const energyAt = (t: number) => (scenes.find((s) => t < s.end) ?? scenes[scenes.length - 1]).energy;

  if (opts.music) {
    const music: Stereo = [new Float32Array(length), new Float32Array(length)];
    const bar = BEAT * 4;
    for (let b = 0; b * bar < total; b++) {
      const t0 = b * bar;
      const chord = CHORDS[Math.floor(b / 1) % CHORDS.length];
      pad(music, t0, bar, chord.pad, 0.034);
      for (let step = 0; step < 16; step++) {
        const t = t0 + (step * BEAT) / 4;
        if (t >= total) break;
        const e = energyAt(t);
        if (e > 0.25 && (step === 0 || (step === 10 && e > 0.55))) bass(music, t, BEAT * 1.6, chord.root, 0.3);
        if (e > 0.42 && (step === 0 || step === 7 || step === 10)) kick(music, t, 0.62);
        if (e > 0.5 && step === 8) clap(music, t, 0.34);
        if (e > 0.62 && (step % 2 === 0 || (e > 0.85 && step > 12))) hat(music, t, step % 4 === 0 ? 0.17 : 0.11, step + 40);
        if (e > 0.72 && RIFF[step]) cowbell(music, t, RIFF[step] - (b % 4 === 1 ? 4 : 0), 0.085);
        if (e <= 0.72 && step % 2 === 0 && THEME[step / 2]) pluck(music, t, THEME[step / 2], 0.085);
      }
    }
    for (let c = 0; c < 2; c++) for (let i = 0; i < length; i++) out[c][i] += music[c][i] * story.music.volume;
  }

  if (opts.sfx) {
    let t = 0;
    for (const s of story.scenes) {
      for (const name of s.sfx ?? []) playSfx(out, name, name === "riser" ? t + Math.max(0, s.duration - 1.5) : t + 0.02);
      if (s.transition === "whip" || s.transition === "blink") playSfx(out, "whoosh", t);
      if (s.counter) for (let k = 0; k < 0.78; k += 0.055) playSfx(out, "tick", t + k * s.duration);
      t += s.duration;
    }
  }

  // Soft limiter and short fades.
  for (let c = 0; c < 2; c++) {
    for (let i = 0; i < length; i++) {
      const fade = Math.min(1, i / (SR * 0.02), (length - i) / (SR * 0.12));
      out[c][i] = Math.tanh(out[c][i] * 1.1) * 0.92 * fade;
    }
  }
  return out;
}

export function toWav([left, right]: Stereo): Uint8Array {
  const n = left.length;
  const buf = new ArrayBuffer(44 + n * 4);
  const v = new DataView(buf);
  const tag = (o: number, s: string) => [...s].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
  tag(0, "RIFF");
  v.setUint32(4, 36 + n * 4, true);
  tag(8, "WAVE");
  tag(12, "fmt ");
  v.setUint32(16, 16, true);
  v.setUint16(20, 1, true);
  v.setUint16(22, 2, true);
  v.setUint32(24, SR, true);
  v.setUint32(28, SR * 4, true);
  v.setUint16(32, 4, true);
  v.setUint16(34, 16, true);
  tag(36, "data");
  v.setUint32(40, n * 4, true);
  for (let i = 0; i < n; i++) {
    v.setInt16(44 + i * 4, clamp(left[i], -1, 1) * 32767, true);
    v.setInt16(46 + i * 4, clamp(right[i], -1, 1) * 32767, true);
  }
  return new Uint8Array(buf);
}
