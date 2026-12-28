// Royalty free sound design, synthesised from scratch (no sample files needed).
export const RATE = 44100;

function noise(seed) {
  let s = seed * 9301 + 49297;
  return () => {
    s = (s * 16807) % 2147483647;
    return (s / 2147483647) * 2 - 1;
  };
}

const SFX = {
  impact(n) {
    const rand = noise(3);
    return gen(1.1, (t) => Math.sin(2 * Math.PI * (38 * t + (60 / 14) * (1 - Math.exp(-14 * t)))) * Math.exp(-4 * t) * 0.9 + rand() * Math.exp(-28 * t) * 0.35, n);
  },
  whoosh() {
    const rand = noise(7);
    let low = 0;
    return gen(0.45, (t) => {
      const k = t / 0.45;
      low += (rand() - low) * (0.03 + 0.4 * k * k);
      return low * Math.sin(Math.PI * k) * 0.7;
    });
  },
  riser() {
    const rand = noise(11);
    let low = 0;
    return gen(2.4, (t) => {
      const k = t / 2.4;
      low += (rand() - low) * (0.01 + 0.25 * k);
      return (low * 0.7 + Math.sin(2 * Math.PI * (120 * t + 90 * t * t)) * 0.12) * k * k;
    });
  },
  tick() {
    return gen(0.09, (t) => Math.sin(2 * Math.PI * 1900 * t) * Math.exp(-70 * t) * 0.4);
  },
  bell() {
    return gen(2.0, (t) => [523, 1318, 1975].reduce((a, f, i) => a + Math.sin(2 * Math.PI * f * t) / (i + 1), 0) * Math.exp(-2.6 * t) * 0.24);
  },
  thunder() {
    const rand = noise(19);
    let low = 0;
    return gen(2.2, (t) => {
      low += (rand() - low) * 0.018;
      return low * 4 * Math.min(1, t * 9) * Math.exp(-1.7 * t);
    });
  },
  cheer() {
    const rand = noise(23);
    let a = 0;
    let b = 0;
    return gen(3.6, (t) => {
      const x = rand();
      a += (x - a) * 0.22;
      b += (x - b) * 0.04;
      return (a - b) * (0.8 + 0.2 * Math.sin(t * 17)) * Math.min(1, t * 2.5) * Math.min(1, (3.6 - t) / 1.4) * 0.55;
    });
  },
};

function gen(seconds, fn) {
  const out = new Float32Array(Math.floor(seconds * RATE));
  for (let i = 0; i < out.length; i++) out[i] = fn(i / RATE);
  return out;
}

/** Mono SFX track for the whole short. `riser` ends exactly on its scene start. */
export function renderSfx(timeline, gain = 0.75) {
  const mix = new Float32Array(Math.ceil(timeline.duration * RATE));
  for (const scene of timeline.scenes) {
    for (const cue of scene.sfx ?? []) {
      const [name, offset = '0'] = cue.split('@');
      const make = SFX[name];
      if (!make) continue;
      const data = make();
      let start = scene.start + Number(offset) * timeline.spb;
      if (name === 'riser') start -= data.length / RATE;
      const s = Math.floor(start * RATE);
      for (let i = 0; i < data.length; i++) {
        const j = s + i;
        if (j >= 0 && j < mix.length) mix[j] = Math.max(-1, Math.min(1, mix[j] + data[i] * gain));
      }
    }
  }
  return mix;
}
