// SHORTS ENGINE: story JSON in, frames out.
// Pure Canvas 2D, so the exact same code runs in the browser and in Node.

export const W = 1080;
export const H = 1920;

const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, k) => a + (b - a) * k;
const easeInOut = (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
const easeOut = (k) => 1 - Math.pow(1 - k, 3);
const backOut = (k) => 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2);
const TAU = Math.PI * 2;

/** deterministic pseudo random 0..1 */
const rnd = (i, s = 1) => {
  const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453;
  return x - Math.floor(x);
};

/** Turns beats into seconds so every cut lands on the music. */
export function buildTimeline(story) {
  const spb = 60 / story.meta.bpm;
  let t = 0;
  const scenes = story.scenes.map((s, index) => {
    const duration = (s.beats ?? 8) * spb;
    const item = { ...s, index, start: t, duration };
    t += duration;
    return item;
  });
  const drop = scenes.find((s) => s.id === story.music?.dropScene) ?? null;
  const musicStart = drop && story.music?.drop != null ? Math.max(0, story.music.drop - drop.start) : 0;
  return { scenes, duration: t, spb, dropTime: drop ? drop.start : Infinity, musicStart };
}

/* ───────────────────────── text ───────────────────────── */

const FONT = {
  display: (px) => `${px}px Anton, Impact, sans-serif`,
  caption: (px) => `900 ${px}px Inter, Arial, sans-serif`,
  mark: (px) => `600 ${px}px Poppins, Arial, sans-serif`,
};

/** "A *RED* WORD" -> [[{w:'A'},{w:'RED',accent:true},{w:'WORD'}]] (\n = new line) */
function parse(text) {
  let accent = false;
  return String(text).split('\n').map((line) =>
    line.split(' ').filter(Boolean).map((raw) => {
      if (raw.startsWith('*')) accent = true;
      const word = { w: raw.replaceAll('*', ''), accent };
      if (raw.endsWith('*')) accent = false;
      return word;
    }),
  );
}

function layoutLines(ctx, lines, font, size, maxW) {
  let px = size;
  for (;;) {
    ctx.font = font(px);
    const widest = Math.max(...lines.map((l) => ctx.measureText(l.map((w) => w.w).join(' ')).width));
    if (widest <= maxW || px <= 24) return px;
    px -= 4;
  }
}

const STYLES = {
  hook: { font: FONT.display, size: 190, lh: 1.14, y: 0.17, fill: '#fff1d6', accent: '#ff5436', stroke: '#1b0d08', sw: 0.14, shadow: true },
  caption: { font: FONT.caption, size: 78, lh: 1.3, y: 0.2, fill: '#ffffff', accent: '#ffd23f', stroke: '#0a0a0f', sw: 0.2 },
  pop: { font: FONT.display, size: 124, lh: 1.2, y: 0.66, fill: '#ffffff', accent: '#ffd23f', stroke: '#0a0a0f', sw: 0.18, shadow: true },
  banner: { font: FONT.display, size: 132, lh: 1.25, y: 0.64, fill: '#fff6e5', accent: '#ffd23f', stroke: '#5b0d08', sw: 0.06 },
  ground: { font: FONT.display, size: 150, lh: 1.12, y: 0.6, fill: '#4a1f10', accent: '#8c2b12', stroke: '#fbe3b4', sw: 0.14 },
};

function drawText(ctx, item, local, spb) {
  const st = STYLES[item.style ?? 'caption'];
  const at = (item.at ?? 0) * spb;
  const until = item.until != null ? item.until * spb : Infinity;
  if (local < at || local >= until) return;
  const age = local - at;
  const lines = parse(item.text);
  const size = layoutLines(ctx, lines, st.font, item.size ?? st.size, W * 0.84);
  ctx.font = st.font(size);
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'left';
  ctx.lineJoin = 'round';
  const lineH = size * st.lh;
  const top = (item.y ?? st.y) * H - ((lines.length - 1) * lineH) / 2;
  const space = ctx.measureText(' ').width;
  const style = item.style ?? 'caption';

  if (style === 'banner') {
    const k = easeOut(clamp(age / 0.22));
    const bh = lines.length * lineH + 40;
    ctx.save();
    ctx.translate(W / 2, (item.y ?? st.y) * H);
    ctx.rotate(-0.045);
    ctx.fillStyle = '#c8261c';
    ctx.fillRect(-W * 0.6, -bh / 2, W * 1.2 * k, bh);
    ctx.fillStyle = '#fff6e5';
    ctx.fillRect(-W * 0.6, -bh / 2 + 10, W * 1.2 * k, 6);
    ctx.fillRect(-W * 0.6, bh / 2 - 16, W * 1.2 * k, 6);
    ctx.restore();
  }

  let n = 0;
  const total = lines.reduce((a, l) => a + l.length, 0);
  lines.forEach((line, li) => {
    const width = line.reduce((a, w) => a + ctx.measureText(w.w).width, 0) + space * (line.length - 1);
    let x = (W - width) / 2;
    const y = top + li * lineH;
    for (const word of line) {
      const wi = n++;
      const delay = item.instant ? 0 : style === 'pop' ? wi * spb * 0.5 : style === 'hook' ? wi * 0.05 : 0;
      const a = age - delay;
      const ww = ctx.measureText(word.w).width;
      if (a >= 0) {
        // frame 0 of the video must already show the hook (it is the thumbnail)
        const k = item.instant ? 1 : clamp(a / 0.2);
        const active = style === 'pop' && a < spb * 0.5 && wi < total;
        ctx.save();
        ctx.translate(x + ww / 2, y);
        if (style === 'ground') ctx.transform(1, -0.04, -0.14, 1, 0, 0);
        const sc = lerp(style === 'caption' ? 0.9 : 0.6, 1, backOut(k)) * (active ? 1.08 : 1);
        ctx.scale(sc, sc);
        ctx.globalAlpha = clamp(k * 2);
        ctx.textAlign = 'center';
        if (st.shadow) {
          ctx.fillStyle = 'rgba(0,0,0,0.38)';
          ctx.fillText(word.w, 8, 14);
        }
        ctx.strokeStyle = st.stroke;
        ctx.lineWidth = size * st.sw;
        ctx.strokeText(word.w, 0, 0);
        ctx.fillStyle = word.accent || active ? st.accent : st.fill;
        ctx.fillText(word.w, 0, 0);
        ctx.restore();
      }
      x += ww + space;
    }
  });
}

/* ───────────────────────── particles / fx ───────────────────────── */

const FX = {
  rain(ctx, t) {
    ctx.strokeStyle = 'rgba(210,230,255,0.38)';
    ctx.lineWidth = 3;
    ctx.beginPath();
    for (let i = 0; i < 160; i++) {
      const y = ((rnd(i, 2) * H + t * (1900 + rnd(i, 3) * 700)) % (H + 100)) - 50;
      const x = rnd(i, 1) * (W + 300) - y * 0.12;
      ctx.moveTo(x, y);
      ctx.lineTo(x - 7, y + 52);
    }
    ctx.stroke();
  },
  dust(ctx, t) {
    for (let i = 0; i < 46; i++) {
      const x = (rnd(i, 4) * W + t * (12 + rnd(i, 5) * 34)) % W;
      const y = (rnd(i, 6) * H - t * (10 + rnd(i, 7) * 26) + H * 9) % H;
      ctx.fillStyle = `rgba(255,236,200,${0.12 + rnd(i, 8) * 0.3})`;
      ctx.beginPath();
      ctx.arc(x, y, 2 + rnd(i, 9) * 6, 0, TAU);
      ctx.fill();
    }
  },
  embers(ctx, t) {
    for (let i = 0; i < 60; i++) {
      const y = H - ((rnd(i, 10) * H + t * (90 + rnd(i, 11) * 200)) % H);
      const x = rnd(i, 12) * W + Math.sin(t * 2 + i) * 30;
      ctx.fillStyle = `rgba(255,${130 + Math.floor(rnd(i, 13) * 100)},50,${(y / H) * 0.85})`;
      ctx.fillRect(x, y, 5, 5 + rnd(i, 14) * 9);
    }
  },
  confetti(ctx, t) {
    const colors = ['#ff5436', '#ffd23f', '#3fb8ff', '#fff1d6', '#8be04e'];
    for (let i = 0; i < 90; i++) {
      const y = ((rnd(i, 15) * H + t * (260 + rnd(i, 16) * 340)) % (H + 60)) - 30;
      const x = rnd(i, 17) * W + Math.sin(t * 3 + i) * 46;
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(t * (2 + rnd(i, 18) * 5) + i);
      ctx.scale(1, Math.abs(Math.sin(t * 5 + i)) + 0.15);
      ctx.fillStyle = colors[i % colors.length];
      ctx.fillRect(-11, -8, 22, 16);
      ctx.restore();
    }
  },
  lightning(ctx, t) {
    const c = (t * 0.9) % 1;
    const a = c < 0.06 ? 0.55 : c > 0.12 && c < 0.15 ? 0.3 : 0;
    if (!a) return;
    ctx.fillStyle = `rgba(220,235,255,${a})`;
    ctx.fillRect(0, 0, W, H);
  },
  speedlines(ctx, t) {
    const f = Math.floor(t * 15);
    ctx.fillStyle = 'rgba(255,255,255,0.32)';
    for (let i = 0; i < 44; i++) {
      const a = rnd(i, f) * TAU;
      const r = 560 + rnd(i, f + 1) * 320;
      ctx.beginPath();
      ctx.moveTo(W / 2 + Math.cos(a) * r, H / 2 + Math.sin(a) * r * 1.4);
      ctx.lineTo(W / 2 + Math.cos(a - 0.008) * 1500, H / 2 + Math.sin(a - 0.008) * 2000);
      ctx.lineTo(W / 2 + Math.cos(a + 0.008) * 1500, H / 2 + Math.sin(a + 0.008) * 2000);
      ctx.fill();
    }
  },
  spotlight(ctx) {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, 'rgba(255,230,180,0.30)');
    g.addColorStop(1, 'rgba(255,230,180,0)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.moveTo(W * 0.4, 0);
    ctx.lineTo(W * 0.6, 0);
    ctx.lineTo(W * 0.95, H * 0.86);
    ctx.lineTo(W * 0.05, H * 0.86);
    ctx.fill();
  },
  sunburst(ctx, t) {
    ctx.save();
    ctx.translate(W / 2, H * 0.5);
    ctx.rotate(t * 0.12);
    ctx.fillStyle = 'rgba(255,220,140,0.09)';
    for (let i = 0; i < 16; i++) {
      ctx.rotate(TAU / 16);
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.lineTo(1800, -170);
      ctx.lineTo(1800, 170);
      ctx.fill();
    }
    ctx.restore();
  },
};

/* ───────────────────────── procedural "mystery mannequin" ───────────────────────── */

function capsule(ctx, x1, y1, x2, y2, width, color) {
  ctx.lineCap = 'round';
  for (const [c, w] of [['#14141c', width + 14], [color, width]]) {
    ctx.strokeStyle = c;
    ctx.lineWidth = w;
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();
  }
}

function limb(ctx, x, y, a1, l1, a2, l2, w, color, end) {
  const kx = x + Math.sin(a1) * l1;
  const ky = y + Math.cos(a1) * l1;
  const fx = kx + Math.sin(a2) * l2;
  const fy = ky + Math.cos(a2) * l2;
  capsule(ctx, x, y, kx, ky, w, color);
  capsule(ctx, kx, ky, fx, fy, w * 0.82, color);
  ctx.fillStyle = color;
  ctx.strokeStyle = '#14141c';
  ctx.lineWidth = 6;
  ctx.beginPath();
  ctx.arc(kx, ky, w * 0.34, 0, TAU);
  ctx.fill();
  ctx.stroke();
  if (end) capsule(ctx, fx, fy, fx + end.len, fy, end.w, end.color);
}

function mannequin(ctx, t, { pose = 'idle', x = W / 2, y = H * 0.83, s = 1 }) {
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(s, s);
  const moving = pose === 'walk' || pose === 'run';
  const speed = pose === 'run' ? 11 : 5.2;
  const amp = pose === 'run' ? 0.8 : 0.42;
  const p = t * speed;
  const bob = moving ? Math.abs(Math.cos(p)) * (pose === 'run' ? 30 : 14) : Math.sin(t * 2.2) * 5;

  ctx.fillStyle = 'rgba(0,0,0,0.35)';
  ctx.beginPath();
  ctx.ellipse(0, 12, 190, 34, 0, 0, TAU);
  ctx.fill();

  const hipY = -390 - bob;
  const lean = pose === 'run' ? 46 : moving ? 20 : 0;
  const shX = lean;
  const shY = hipY - 250;
  const shoe = { len: 54, w: 56, color: '#f1f1f4' };
  const legs = (ph) => {
    const a = moving ? Math.sin(p + ph) * amp : ph ? 0.08 : -0.08;
    const knee = moving ? a - Math.max(0, Math.cos(p + ph)) * amp * 1.3 : a * 0.4;
    return [a, knee];
  };
  const arm = (ph) => {
    const a = moving ? -Math.sin(p + ph) * amp * 0.9 : ph ? 0.2 : -0.2;
    return [a, moving ? a + (pose === 'run' ? 1.5 : 0.45) : a * 0.3];
  };
  // back limbs
  let [a, b] = arm(Math.PI);
  limb(ctx, shX + (moving ? 0 : 92), shY + 30, a, 150, b, 140, 48, '#8d8f9c');
  [a, b] = legs(Math.PI);
  limb(ctx, moving ? 0 : 46, hipY, a, 196, b, 188, 66, '#1d2447', shoe);
  // torso
  capsule(ctx, shX * 0.9, shY + 52, 0, hipY - 22, moving ? 138 : 164, '#b9bbc6');
  // front limbs
  [a, b] = legs(0);
  limb(ctx, moving ? 0 : -46, hipY, a, 196, b, 188, 70, '#28315c', shoe);
  [a, b] = arm(0);
  limb(ctx, shX - (moving ? 0 : 92), shY + 30, a, 150, b, 140, 50, '#c9cbd6');
  // head
  capsule(ctx, shX, shY - 18, shX + lean * 0.3, shY - 70, 44, '#c9cbd6');
  const hx = shX + lean * 0.4;
  const hy = shY - 164;
  const g = ctx.createRadialGradient(hx - 40, hy - 46, 10, hx, hy, 128);
  g.addColorStop(0, '#ffffff');
  g.addColorStop(1, '#c7d3f2');
  ctx.fillStyle = g;
  ctx.strokeStyle = '#14141c';
  ctx.lineWidth = 9;
  ctx.beginPath();
  ctx.arc(hx, hy, 108, 0, TAU);
  ctx.fill();
  ctx.stroke();
  ctx.lineWidth = 6;
  for (const crack of [[[-52, -90], [-38, -62], [-52, -44], [-34, -22]], [[106, 8], [70, 22], [58, 12], [30, 30]]]) {
    ctx.beginPath();
    crack.forEach(([cx, cy], i) => (i ? ctx.lineTo(hx + cx, hy + cy) : ctx.moveTo(hx + cx, hy + cy)));
    ctx.stroke();
  }
  ctx.restore();
}

function environment(ctx, t, env = 'road', sign) {
  const sky = {
    road: ['#071233', '#2b4a8c'],
    gym: ['#2d2a45', '#4a4468'],
    snow: ['#6f89a8', '#dbe6f1'],
    dawn: ['#7a3b5e', '#ffb35c'],
    street: ['#0a1840', '#3a5ca0'],
  }[env];
  const g = ctx.createLinearGradient(0, 0, 0, H * 0.72);
  g.addColorStop(0, sky[0]);
  g.addColorStop(1, sky[1]);
  ctx.fillStyle = g;
  ctx.fillRect(-200, -200, W + 400, H + 400);
  const floorY = H * 0.68;

  if (env === 'gym') {
    ctx.strokeStyle = 'rgba(0,0,0,0.28)';
    ctx.lineWidth = 6;
    for (let r = 0; r * 66 < floorY; r++) {
      ctx.strokeRect(-20, r * 66, W + 40, 66);
      for (let c = 0; c < 8; c++) {
        const bx = c * 170 + (r % 2) * 85;
        ctx.beginPath();
        ctx.moveTo(bx, r * 66);
        ctx.lineTo(bx, r * 66 + 66);
        ctx.stroke();
      }
    }
  } else {
    ctx.fillStyle = env === 'snow' ? '#aebfd2' : env === 'dawn' ? '#8a3f3a' : '#16285a';
    ctx.beginPath();
    ctx.moveTo(-200, floorY);
    for (let i = 0; i <= 14; i++) {
      const x = -200 + i * 108;
      const y = floorY - 80 - rnd(i, 21) * 160;
      ctx.lineTo(x, y);
      ctx.lineTo(x + 70, y);
    }
    ctx.lineTo(W + 200, floorY);
    ctx.fill();
  }

  ctx.fillStyle = env === 'snow' ? '#e9f0f7' : env === 'gym' ? '#1c1a27' : env === 'dawn' ? '#b5603c' : '#0d1c45';
  ctx.fillRect(-200, floorY, W + 400, H - floorY + 200);

  if (env === 'street') {
    // side view: kerb and lane marks scroll past the walking figure
    ctx.fillStyle = '#323a55';
    ctx.fillRect(-200, floorY + 210, W + 400, 26);
    ctx.fillStyle = 'rgba(255,255,255,0.55)';
    for (let i = 0; i < 7; i++) ctx.fillRect(((i * 260 - t * 300) % 1820 + 1820) % 1820 - 320, floorY + 400, 130, 18);
    for (let i = 0; i < 3; i++) {
      const x = ((i * 620 - t * 140) % 1860 + 1860) % 1860 - 390;
      capsule(ctx, x, floorY + 10, x, floorY - 620, 22, '#27335c');
      capsule(ctx, x, floorY - 620, x + 100, floorY - 640, 22, '#27335c');
      ctx.fillStyle = 'rgba(255,214,130,0.16)';
      ctx.beginPath();
      ctx.moveTo(x + 100, floorY - 625);
      ctx.lineTo(x - 80, floorY + 40);
      ctx.lineTo(x + 300, floorY + 40);
      ctx.fill();
      ctx.fillStyle = '#ffd98a';
      ctx.fillRect(x + 76, floorY - 640, 56, 22);
    }
  } else if (env !== 'gym') {
    ctx.fillStyle = env === 'snow' ? '#8c9bb0' : '#1a1d2c';
    ctx.beginPath();
    ctx.moveTo(W / 2 - 40, floorY);
    ctx.lineTo(W / 2 + 40, floorY);
    ctx.lineTo(W + 260, H);
    ctx.lineTo(-260, H);
    ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.7)';
    for (let i = 0; i < 6; i++) {
      const k = ((i / 6 + t * 0.35) % 1) ** 2;
      ctx.fillRect(W / 2 - 4 - k * 14, floorY + k * (H - floorY), 8 + k * 28, 20 + k * 130);
    }
  }

  if (sign) {
    const gym = env === 'gym';
    ctx.font = FONT.caption(150);
    const sw = Math.min(W * 0.7, ctx.measureText(sign).width + 90);
    const sx = W / 2 - sw / 2;
    const sy = H * 0.255;
    if (!gym) capsule(ctx, W / 2, sy + 200, W / 2, floorY + 40, 30, '#6c7488');
    ctx.fillStyle = gym ? '#201b22' : '#1e8a55';
    ctx.strokeStyle = gym ? '#ff9b2f' : '#f4f7f5';
    ctx.lineWidth = 12;
    ctx.fillRect(sx, sy, sw, 220);
    ctx.strokeRect(sx + 14, sy + 14, sw - 28, 192);
    ctx.fillStyle = gym ? '#ffc24a' : '#ffffff';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(sign, W / 2, sy + 116, sw - 60);
  }
}

/* ───────────────────────── scene rendering ───────────────────────── */

function cover(ctx, img, cam, depth) {
  const [z, cx, cy] = cam;
  const zoom = 1 + (z - 1) * depth;
  const base = Math.max(W / img.width, H / img.height) * zoom;
  const dw = img.width * base;
  const dh = img.height * base;
  const x = clamp(W / 2 - dw * lerp(0.5, cx, depth), W - dw, 0);
  const y = clamp(H / 2 - dh * lerp(0.5, cy, depth), H - dh, 0);
  ctx.drawImage(img, x, y, dw, dh);
}

function drawLayer(ctx, img, layer, local, cam, spb) {
  const at = (layer.at ?? 0) * spb;
  if (local < at) return;
  const a = local - at;
  const [z, cx, cy] = cam;
  const depth = layer.depth ?? 1.35;
  const zoom = 1 + (z - 1) * depth;
  let h = (layer.h ?? 0.6) * H;
  let x = (layer.x ?? 0.5) * W;
  let y = (layer.y ?? 0.9) * H;
  let rot = 0;
  let sx = 1;
  let sy = 1;
  const anim = layer.anim ?? 'breathe';
  if (anim === 'breathe') sy = 1 + Math.sin(a * 2.6) * 0.007;
  if (anim === 'pop') sx = sy = lerp(0.7, 1, backOut(clamp(a / 0.3)));
  if (anim === 'rise') y += (1 - easeOut(clamp(a / 0.45))) * 520;
  if (anim === 'shake') x += Math.sin(a * 46) * 6;
  if (anim === 'laugh') {
    y -= Math.abs(Math.sin(a * 9)) * 16;
    rot = Math.sin(a * 9) * 0.008;
  }
  if (anim === 'shuffle') {
    const step = Math.sin((a / spb) * Math.PI * 2);
    y -= Math.abs(step) * 22;
    rot = step * 0.028;
    x += step * 9;
  }
  if (layer.approach) h *= lerp(1, layer.approach, a / Math.max(0.1, layer.life ?? 5));
  if (anim === 'jump') y -= Math.abs(Math.sin((a / spb) * Math.PI)) * 34;

  // the same camera that moves the background, pushed further (parallax)
  x = W / 2 + (x - W / 2) * zoom - (cx - 0.5) * W * depth * 0.6;
  y = H / 2 + (y - H / 2) * zoom - (cy - 0.5) * H * depth * 0.6;
  h *= zoom;
  const w = (img.width / img.height) * h;

  ctx.save();
  ctx.translate(x, y);
  if (layer.shadow !== false) {
    ctx.fillStyle = 'rgba(0,0,0,0.33)';
    ctx.beginPath();
    ctx.ellipse(0, -h * 0.015, w * 0.42, h * 0.022, 0, 0, TAU);
    ctx.fill();
  }
  ctx.rotate(rot);
  ctx.scale(sx * (layer.flip ? -1 : 1), sy);
  ctx.drawImage(img, -w / 2, -h, w, h);
  ctx.restore();
}

function drawCard(ctx, sc) {
  ctx.fillStyle = sc.color ?? '#5a3220';
  ctx.fillRect(-100, -100, W + 200, H + 200);
  ctx.strokeStyle = 'rgba(255,226,180,0.45)';
  ctx.lineWidth = 10;
  ctx.strokeRect(46, 46, W - 92, H - 92);
  ctx.lineWidth = 3;
  ctx.strokeRect(72, 72, W - 144, H - 144);
  ctx.fillStyle = 'rgba(255,220,170,0.07)';
  for (let i = 0; i < 500; i++) ctx.fillRect(rnd(i, 31) * W, rnd(i, 32) * H, 4 + rnd(i, 33) * 7, 4);
}

function drawScene(ctx, sc, local, images, spb, t) {
  const k = easeInOut(clamp(local / sc.duration));
  const from = sc.camera?.from ?? [1.04, 0.5, 0.5];
  const to = sc.camera?.to ?? [1.14, 0.5, 0.5];
  const cam = from.map((v, i) => lerp(v, to[i], k));

  if (sc.type === 'mystery') {
    ctx.save();
    ctx.translate(W / 2, H / 2);
    ctx.scale(cam[0], cam[0]);
    ctx.translate(-cam[1] * W, -cam[2] * H);
    environment(ctx, t, sc.env, sc.sign);
    mannequin(ctx, t, sc.figure ?? {});
    ctx.restore();
  } else if (sc.type === 'card') {
    drawCard(ctx, sc);
  } else if (images[sc.bg]) {
    cover(ctx, images[sc.bg], cam, 1);
  } else {
    ctx.fillStyle = sc.color ?? '#10131f';
    ctx.fillRect(0, 0, W, H);
  }

  if (sc.tint) {
    ctx.fillStyle = sc.tint;
    ctx.fillRect(0, 0, W, H);
  }
  for (const name of sc.backFx ?? []) FX[name]?.(ctx, t);
  for (const layer of sc.layers ?? []) {
    const img = images[layer.img];
    if (img) drawLayer(ctx, img, { life: sc.duration, ...layer }, local, cam, spb);
  }
  for (const name of sc.fx ?? []) FX[name]?.(ctx, t);
}

function vignette(ctx) {
  const g = ctx.createRadialGradient(W / 2, H * 0.47, H * 0.24, W / 2, H * 0.5, H * 0.66);
  g.addColorStop(0, 'rgba(0,0,0,0)');
  g.addColorStop(1, 'rgba(0,0,0,0.58)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);
}

/**
 * Draw the frame at time `t` (seconds) onto a 1080x1920 context.
 * @param images map of name -> drawable (names are used in the story JSON)
 */
export function renderFrame(ctx, story, timeline, images, t) {
  const { scenes, spb, dropTime } = timeline;
  const time = clamp(t, 0, timeline.duration - 1e-4);
  const sc = scenes.find((s) => time < s.start + s.duration) ?? scenes[scenes.length - 1];
  const local = time - sc.start;
  const tr = sc.transition ?? (sc.index ? 'cut' : 'none');

  ctx.save();
  ctx.clearRect(0, 0, W, H);
  ctx.save();
  // entry motion
  const e = clamp(local / 0.26);
  if (tr === 'whip') ctx.translate((1 - easeOut(e)) * W * 0.55, 0);
  if (tr === 'zoom') {
    const z = lerp(1.35, 1, easeOut(e));
    ctx.translate(W / 2, H / 2);
    ctx.scale(z, z);
    ctx.translate(-W / 2, -H / 2);
  }
  // beat punch after the drop + impact shake
  let punch = 0;
  if (time >= dropTime && sc.punch !== false) {
    const since = (time - dropTime) % spb;
    punch = 0.018 * Math.exp(-since * 11);
  }
  const shake = sc.shake ? Math.exp(-local * 5) * 26 : 0;
  ctx.translate(W / 2 + Math.sin(local * 71) * shake, H / 2 + Math.cos(local * 59) * shake);
  ctx.scale(1 + punch + shake / 600, 1 + punch + shake / 600);
  ctx.translate(-W / 2, -H / 2);
  if (tr === 'whip' && e < 1) {
    ctx.fillStyle = '#000';
    ctx.fillRect(-W, 0, W * 3, H);
  }
  drawScene(ctx, sc, local, images, spb, time);
  ctx.restore();

  vignette(ctx);
  for (const item of sc.texts ?? []) drawText(ctx, item, local, spb);

  if (tr === 'flash' && local < 0.22) {
    ctx.fillStyle = `rgba(255,248,232,${1 - local / 0.22})`;
    ctx.fillRect(0, 0, W, H);
  }
  if (tr === 'fade' && local < 0.35) {
    ctx.fillStyle = `rgba(0,0,0,${1 - local / 0.35})`;
    ctx.fillRect(0, 0, W, H);
  }

  // watermark, placed above the YouTube Shorts UI
  if (story.meta.channel) {
    ctx.font = FONT.mark(36);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = 'rgba(0,0,0,0.4)';
    ctx.fillText(story.meta.channel, W / 2 + 2, H * 0.775 + 3);
    ctx.fillStyle = 'rgba(255,255,255,0.72)';
    ctx.fillText(story.meta.channel, W / 2, H * 0.775);
  }
  ctx.restore();
}
