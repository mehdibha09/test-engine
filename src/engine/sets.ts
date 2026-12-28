// Backgrounds, weather and props. Everything is vector and deterministic.
import { TAU, clamp, hexToRgba, lerp, rng } from "./math.ts";
import { HEIGHT, WIDTH } from "./types.ts";
import type { Mood, SetName, Weather } from "./types.ts";

type Ctx = CanvasRenderingContext2D;

export const GROUND = 1340;

export const PALETTES: Record<Mood, { top: string; mid: string; low: string; far: string; near: string; ground: string; light: string }> = {
  cold: { top: "#0d1b2e", mid: "#35577a", low: "#a9c2d4", far: "#3d5974", near: "#22344a", ground: "#2b3a4c", light: "#dcefff" },
  night: { top: "#050716", mid: "#151c47", low: "#3a3f7a", far: "#1d234f", near: "#0f1330", ground: "#181c36", light: "#b9c6ff" },
  storm: { top: "#07100f", mid: "#1c3233", low: "#4d6660", far: "#22393a", near: "#122224", ground: "#1a2a2a", light: "#cfe8e0" },
  warm: { top: "#2a0f22", mid: "#9c3b32", low: "#f29b4b", far: "#7a2f36", near: "#43181f", ground: "#4c2326", light: "#ffd28a" },
  dawn: { top: "#1d2a5e", mid: "#b5678a", low: "#ffd08a", far: "#7b4d77", near: "#3b2a4e", ground: "#4a3550", light: "#fff0c4" },
  dark: { top: "#030306", mid: "#0d0b17", low: "#1c1730", far: "#151225", near: "#0a0912", ground: "#100e1a", light: "#c9b8ff" },
};

function rect(ctx: Ctx, x: number, y: number, w: number, h: number, c: string | CanvasGradient) {
  ctx.fillStyle = c;
  ctx.fillRect(x, y, w, h);
}

function poly(ctx: Ctx, pts: number[][], c: string | CanvasGradient) {
  ctx.beginPath();
  pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
  ctx.closePath();
  ctx.fillStyle = c;
  ctx.fill();
}

export function glow(ctx: Ctx, x: number, y: number, r: number, color: string, alpha: number) {
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, hexToRgba(color, alpha));
  g.addColorStop(1, hexToRgba(color, 0));
  rect(ctx, x - r, y - r, r * 2, r * 2, g);
}

function sky(ctx: Ctx, mood: Mood, t: number) {
  const p = PALETTES[mood];
  const g = ctx.createLinearGradient(0, 0, 0, HEIGHT);
  g.addColorStop(0, p.top);
  g.addColorStop(0.45, p.mid);
  g.addColorStop(0.72, p.low);
  g.addColorStop(1, p.near);
  rect(ctx, -300, -300, WIDTH + 600, HEIGHT + 600, g);
  const sunY = mood === "dawn" || mood === "warm" ? 880 : 430;
  if (mood !== "dark") {
    glow(ctx, 800, sunY, 560, p.light, mood === "storm" ? 0.16 : 0.42);
    ctx.beginPath();
    ctx.arc(800, sunY, mood === "dawn" || mood === "warm" ? 150 : 66, 0, TAU);
    ctx.fillStyle = hexToRgba(p.light, mood === "storm" ? 0.25 : 0.92);
    ctx.fill();
  }
  if (mood === "night" || mood === "dark") {
    const r = rng(11);
    for (let i = 0; i < 90; i++) {
      const x = r() * WIDTH;
      const y = r() * 900;
      ctx.fillStyle = `rgba(255,255,255,${0.2 + 0.5 * Math.abs(Math.sin(t * 1.4 + i))})`;
      ctx.fillRect(x, y, 3, 3);
    }
  }
}

function ridge(ctx: Ctx, seed: number, base: number, amp: number, color: string, scroll: number) {
  const r = rng(seed);
  const heights = Array.from({ length: 12 }, () => r());
  const step = 220;
  const off = ((scroll % (step * 12)) + step * 12) % (step * 12);
  const pts: number[][] = [[-300, HEIGHT + 300]];
  for (let i = -2; i < 9; i++) {
    const idx = i + Math.floor(off / step);
    pts.push([i * step - (off % step), base - heights[((idx % 12) + 12) % 12] * amp]);
  }
  pts.push([WIDTH + 300, HEIGHT + 300]);
  poly(ctx, pts, color);
}

function clouds(ctx: Ctx, y: number, color: string, t: number, seed: number, alpha: number) {
  const r = rng(seed);
  for (let i = 0; i < 9; i++) {
    const w = 260 + r() * 300;
    const x = ((r() * 1700 + t * (12 + r() * 20)) % 1900) - 400;
    const cy = y + (r() - 0.5) * 180;
    ctx.save();
    ctx.translate(x, cy);
    ctx.scale(1, 0.32);
    glow(ctx, 0, 0, w / 1.4, color, alpha);
    ctx.restore();
  }
}

function city(ctx: Ctx, seed: number, base: number, color: string, windows: string, scroll: number) {
  const r = rng(seed);
  let x = -300 - (scroll % 170);
  while (x < WIDTH + 300) {
    const w = 110 + r() * 90;
    const h = 130 + r() * 330;
    rect(ctx, x, base - h, w, h + 700, color);
    for (let wy = base - h + 26; wy < base - 30; wy += 44) {
      for (let wx = x + 18; wx < x + w - 26; wx += 34) if (r() > 0.76) rect(ctx, wx, wy, 14, 20, windows);
    }
    x += w + 8;
  }
}

/** Draws the background. `travel` is how far the hero has moved (for scrolling). */
export function drawSet(ctx: Ctx, set: SetName, mood: Mood, t: number, travel: number) {
  const p = PALETTES[mood];
  if (set === "void") {
    rect(ctx, -300, -300, WIDTH + 600, HEIGHT + 600, p.top);
    glow(ctx, 540, 960, 900, p.low, 0.85);
    ctx.save();
    ctx.globalAlpha = 0.1;
    poly(ctx, [[470, -100], [610, -100], [930, GROUND + 10], [150, GROUND + 10]], p.light);
    ctx.restore();
    ctx.save();
    ctx.translate(540, GROUND + 16);
    ctx.scale(1, 0.16);
    glow(ctx, 0, 0, 470, p.light, 0.42);
    ctx.restore();
    return;
  }
  if (set === "room") {
    const wall = ctx.createLinearGradient(0, 0, 0, GROUND);
    wall.addColorStop(0, p.top);
    wall.addColorStop(1, p.far);
    rect(ctx, -300, -300, WIDTH + 600, HEIGHT + 600, wall);
    ctx.save();
    ctx.beginPath();
    ctx.rect(610, 430, 330, 430);
    ctx.clip();
    sky(ctx, mood === "dark" ? "night" : mood, t);
    city(ctx, 3, 860, p.near, "#ffd27a", 0);
    ctx.restore();
    ctx.strokeStyle = p.near;
    ctx.lineWidth = 20;
    ctx.strokeRect(610, 430, 330, 430);
    rect(ctx, 768, 430, 14, 430, p.near);
    rect(ctx, -300, GROUND, WIDTH + 600, 900, p.ground);
    rect(ctx, -300, GROUND, WIDTH + 600, 8, hexToRgba(p.light, 0.18));
    // bed
    rect(ctx, 20, GROUND - 130, 330, 80, p.near);
    rect(ctx, 20, GROUND - 260, 30, 260, p.near);
    rect(ctx, 320, GROUND - 100, 30, 100, p.near);
    rect(ctx, 55, GROUND - 175, 110, 50, hexToRgba(p.light, 0.22));
    glow(ctx, 775, 650, 700, p.light, 0.14);
    return;
  }
  if (set === "gym") {
    rect(ctx, -300, -300, WIDTH + 600, HEIGHT + 600, p.far);
    for (let y = 0; y < GROUND; y += 62) {
      for (let x = -200 + ((y / 62) % 2) * 70; x < WIDTH + 200; x += 140) rect(ctx, x + 3, y + 3, 134, 56, hexToRgba(p.top, 0.34));
    }
    rect(ctx, -300, GROUND, WIDTH + 600, 900, p.near);
    rect(ctx, -300, GROUND, WIDTH + 600, 10, hexToRgba(p.light, 0.25));
    for (const x of [170, 540, 910]) {
      poly(ctx, [[x - 34, 250], [x + 34, 250], [x + 220, GROUND], [x - 220, GROUND]], hexToRgba(p.light, 0.055));
      rect(ctx, x - 70, 222, 140, 28, p.light);
      glow(ctx, x, 250, 220, p.light, 0.4);
    }
    return;
  }

  sky(ctx, mood, t);
  if (set === "stairs") {
    ridge(ctx, 4, 1180, 420, hexToRgba(p.far, 0.55), travel * 0.08);
    clouds(ctx, 1190, p.light, t, 5, 0.3);
    const sw = 170;
    const sh = 96;
    const f = ((travel / sw) % 1 + 1) % 1;
    const ox = 540 - f * sw;
    const oy = GROUND + f * sh;
    const pts: number[][] = [[-500, HEIGHT + 400]];
    for (let i = -5; i <= 6; i++) {
      const x = ox + i * sw - sw / 2;
      const y = oy - i * sh;
      pts.push([x, y], [x + sw, y]);
    }
    pts.push([WIDTH + 500, HEIGHT + 400]);
    const g = ctx.createLinearGradient(0, 800, 0, HEIGHT);
    g.addColorStop(0, p.ground);
    g.addColorStop(1, p.top);
    poly(ctx, pts, g);
    for (let i = -5; i <= 6; i++) {
      const x = ox + i * sw - sw / 2;
      const y = oy - i * sh;
      rect(ctx, x, y, sw, 11, hexToRgba(p.light, 0.5));
      rect(ctx, x, y + 11, sw, 24, "rgba(0,0,0,0.22)");
    }
    clouds(ctx, 1700, p.light, t, 9, 0.22);
  } else if (set === "road") {
    ridge(ctx, 2, 1200, 330, p.far, travel * 0.12);
    if (mood === "night" || mood === "storm") city(ctx, 8, 1240, p.near, "#ffcf70", travel * 0.3);
    else ridge(ctx, 6, 1260, 150, p.near, travel * 0.3);
    rect(ctx, -300, GROUND - 60, WIDTH + 600, 900, p.ground);
    rect(ctx, -300, GROUND - 60, WIDTH + 600, 8, hexToRgba(p.light, 0.3));
    for (let x = -600; x < WIDTH + 600; x += 260) {
      const dx = x - (travel % 260);
      poly(ctx, [[dx, GROUND + 90], [dx + 130, GROUND + 90], [dx + 115, GROUND + 108], [dx - 15, GROUND + 108]], hexToRgba(p.light, 0.45));
    }
    for (let x = -300; x < WIDTH + 900; x += 780) {
      const dx = x - ((travel * 0.6) % 780);
      rect(ctx, dx, 700, 14, GROUND - 760, p.near);
      rect(ctx, dx - 70, 730, 155, 10, p.near);
    }
  } else {
    // summit
    ridge(ctx, 12, 1290, 520, p.far, travel * 0.05);
    clouds(ctx, 1250, p.light, t, 15, 0.42);
    poly(ctx, [[-300, HEIGHT + 300], [-300, 1760], [130, 1560], [360, GROUND], [720, GROUND], [900, 1490], [WIDTH + 300, 1700], [WIDTH + 300, HEIGHT + 300]], p.near);
    poly(ctx, [[360, GROUND], [720, GROUND], [790, 1400], [640, 1375], [560, 1410], [440, 1372], [315, 1388]], hexToRgba(p.light, 0.7));
    if (mood === "dawn" || mood === "warm") {
      ctx.save();
      ctx.translate(800, 880);
      ctx.rotate(t * 0.08);
      for (let i = 0; i < 14; i++) {
        ctx.rotate(TAU / 14);
        poly(ctx, [[0, 0], [1500, -90], [1500, 90]], hexToRgba(p.light, 0.05));
      }
      ctx.restore();
    }
  }
}

export function drawWeather(ctx: Ctx, weather: Weather, t: number) {
  if (weather === "none") return;
  const r = rng(31);
  const count = weather === "rain" ? 190 : 100;
  for (let i = 0; i < count; i++) {
    const x0 = r() * (WIDTH + 400) - 200;
    const y0 = r() * HEIGHT;
    const s = 0.5 + r();
    if (weather === "rain") {
      const y = (y0 + t * 1900 * s) % HEIGHT;
      const x = x0 - (y / HEIGHT) * 160;
      ctx.strokeStyle = `rgba(200,225,255,${0.16 + 0.22 * r()})`;
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      ctx.moveTo(x, y);
      ctx.lineTo(x - 7 * s, y + 52 * s);
      ctx.stroke();
      continue;
    }
    const up = weather === "embers";
    const speed = weather === "snow" ? 120 : weather === "embers" ? 170 : 34;
    const y = up ? HEIGHT - ((y0 + t * speed * s) % HEIGHT) : (y0 + t * speed * s) % HEIGHT;
    const x = x0 + Math.sin(t * s + i) * 40 + (weather === "dust" ? t * 30 * s : 0);
    ctx.fillStyle =
      weather === "snow" ? `rgba(255,255,255,${0.35 + 0.4 * r()})`
      : up ? `rgba(255,${130 + Math.floor(r() * 110)},50,${0.4 + 0.5 * r()})`
      : `rgba(255,225,190,${0.1 + 0.22 * r()})`;
    ctx.beginPath();
    ctx.arc(x, y, (weather === "snow" ? 5 : 3.4) * s, 0, TAU);
    ctx.fill();
  }
}

export function drawBell(ctx: Ctx, x: number, t: number, ringing: boolean, label: string) {
  rect(ctx, x - 135, GROUND - 610, 28, 610, "#1c120d");
  rect(ctx, x + 107, GROUND - 610, 28, 610, "#1c120d");
  rect(ctx, x - 160, GROUND - 640, 320, 36, "#2b1b12");
  ctx.save();
  ctx.translate(x, GROUND - 604);
  ctx.rotate(Math.sin(t * (ringing ? 9 : 1.6)) * (ringing ? 0.22 : 0.035));
  const g = ctx.createLinearGradient(-110, 0, 110, 0);
  g.addColorStop(0, "#8a5a10");
  g.addColorStop(0.45, "#ffe08a");
  g.addColorStop(1, "#9a6a18");
  ctx.beginPath();
  ctx.moveTo(-42, 20);
  ctx.bezierCurveTo(-85, 50, -60, 170, -115, 215);
  ctx.lineTo(115, 215);
  ctx.bezierCurveTo(60, 170, 85, 50, 42, 20);
  ctx.closePath();
  ctx.fillStyle = g;
  ctx.fill();
  ctx.lineWidth = 8;
  ctx.strokeStyle = "#140c06";
  ctx.stroke();
  rect(ctx, -10, 215, 20, 42, "#7a4f0e");
  ctx.restore();
  rect(ctx, x - 140, GROUND - 730, 280, 74, "#f4ead2");
  ctx.fillStyle = "#1c120d";
  ctx.font = "46px Anton";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(label, x, GROUND - 691);
  glow(ctx, x, GROUND - 490, 270, "#ffd36b", 0.22);
}

export function drawDoor(ctx: Ctx, x: number, open: number) {
  const k = clamp(open);
  glow(ctx, x, GROUND - 270, 560, "#fff3cf", 0.55 * k);
  rect(ctx, x - 140, GROUND - 530, 280, 530, "#05040a");
  rect(ctx, x - 124, GROUND - 514, 248, 514, "#fff3cf");
  rect(ctx, x - 124, GROUND - 514, lerp(248, 46, k), 514, "#2a1c22");
}

/** Stone blocks chained to the hero — the metaphor object. */
export function drawBurdens(ctx: Ctx, labels: string[], hip: { x: number; y: number }, t: number, released: number) {
  const sizes = 150;
  labels.forEach((label, i) => {
    const bx = hip.x - 205 - i * 118 + (i % 2) * 12 - released * 260 * (1 + i * 0.3);
    const by = GROUND - (i % 2) * 138 + Math.sin(t * 6 + i) * 2;
    const x = bx;
    const y = by - sizes + 14;
    if (released < 0.05) {
      const cx = (x + hip.x) / 2;
      const cy = Math.max(y, hip.y) + 60;
      ctx.strokeStyle = "#0b0b12";
      ctx.lineWidth = 9;
      for (let k = 0.05; k < 1; k += 0.085) {
        const px = (1 - k) * (1 - k) * (x + 40) + 2 * (1 - k) * k * cx + k * k * hip.x;
        const py = (1 - k) * (1 - k) * (y + 30) + 2 * (1 - k) * k * cy + k * k * hip.y;
        ctx.beginPath();
        ctx.ellipse(px, py, 19, 11, k * 4 + i, 0, TAU);
        ctx.stroke();
      }
    }
    const g = ctx.createLinearGradient(x - 75, y, x + 75, y + sizes);
    g.addColorStop(0, "#a7a4ad");
    g.addColorStop(1, "#47434f");
    poly(ctx, [[x - 72, y + 8], [x + 66, y - 4], [x + 80, y + sizes - 16], [x - 80, y + sizes - 4]], g);
    ctx.strokeStyle = "#111018";
    ctx.lineWidth = 8;
    ctx.stroke();
    ctx.fillStyle = "#14121c";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.font = "40px Anton";
    const w = ctx.measureText(label).width;
    if (w > 134) ctx.font = `${Math.floor((40 * 134) / w)}px Anton`;
    ctx.fillText(label.toUpperCase(), x, y + sizes / 2);
  });
}
