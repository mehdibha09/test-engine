// Procedural stickman rig: forward kinematics for most actions, 2-bone IK when hands are planted.
import { TAU, clamp, lerp, rng, smooth } from "./math.ts";
import type { Action } from "./types.ts";

type P = { x: number; y: number };

const THIGH = 122;
const SHIN = 122;
const TORSO = 165;
const UPPER = 102;
const FORE = 100;
export const HEAD_R = 74;

export interface Skeleton {
  hip: P;
  chest: P;
  head: P;
  headTilt: number;
  legs: [P[], P[]]; // [knee, foot] — index 0 is the far side
  arms: [P[], P[]]; // [elbow, hand]
}

// Angles are measured from "straight down", positive = towards where the hero faces (+x).
const polar = (from: P, len: number, a: number): P => ({ x: from.x + Math.sin(a) * len, y: from.y + Math.cos(a) * len });

interface Angles {
  lean: number;
  head: number;
  legs: [[number, number], [number, number]];
  arms: [[number, number], [number, number]];
  lift?: number;
}

function angles(action: Action, t: number, p: number): Angles {
  const breathe = Math.sin(t * 2.6) * 0.025;
  const stand: Angles = {
    lean: 0.03 + breathe, head: 0,
    legs: [[-0.13, -0.1], [0.14, 0.1]],
    arms: [[-0.22 - breathe, -0.08], [0.24 + breathe, 0.34]],
  };
  const gait = (speed: number, stride: number, knee: number, lean: number, swing: number, bend: number): Angles => {
    const c = t * speed;
    const leg = (o: number): [number, number] => {
      const s = Math.sin(c + o);
      return [s * stride + lean * 0.3, s * stride - knee * Math.max(0, Math.cos(c + o))];
    };
    const arm = (o: number): [number, number] => {
      const s = Math.sin(c + o);
      return [s * swing, s * swing + bend];
    };
    return { lean, head: 0, legs: [leg(Math.PI), leg(0)], arms: [arm(0), arm(Math.PI)], lift: Math.abs(Math.cos(c)) * 14 };
  };
  switch (action) {
    case "walk":
      return gait(5.4, 0.45, 0.6, 0.08, 0.4, 0.35);
    case "run":
      return gait(10.5, 0.8, 1.35, 0.3, 0.95, 1.45);
    case "climb": {
      const c = t * 4.6;
      const leg = (o: number): [number, number] => {
        const s = (Math.sin(c + o) + 1) / 2;
        return [0.05 + s * 1.15, -0.25 - s * 0.45];
      };
      return { lean: 0.42, head: 0.1, legs: [leg(Math.PI), leg(0)], arms: [[Math.sin(c) * 0.55, Math.sin(c) * 0.55 + 0.9], [-Math.sin(c) * 0.55, -Math.sin(c) * 0.55 + 0.9]] };
    }
    case "drag": {
      const c = t * 3.2;
      const leg = (o: number): [number, number] => {
        const s = Math.sin(c + o);
        return [0.25 + s * 0.42, -0.45 + s * 0.35 - 0.4 * Math.max(0, Math.cos(c + o))];
      };
      return { lean: 0.72 + Math.sin(c * 2) * 0.03, head: 0.18, legs: [leg(Math.PI), leg(0)], arms: [[-0.55, -0.75], [-0.35, -0.6]] };
    }
    case "kneel":
      return { lean: 0.42 + breathe * 2, head: 0.42, legs: [[0.05, -1.55], [1.45, -0.02]], arms: [[0.15, 0.1], [0.65, 0.5]] };
    case "rise": {
      const k = smooth(clamp((p - 0.12) / 0.65));
      const a = angles("kneel", t, 0);
      const b: Angles = { ...stand, arms: [[-0.45, 0.05], [0.5, 0.75]], head: -0.08 };
      const mix = (x: number, y: number) => lerp(x, y, k);
      const pair = (x: [number, number], y: [number, number]): [number, number] => [mix(x[0], y[0]), mix(x[1], y[1])];
      return { lean: mix(a.lean, b.lean), head: mix(a.head, b.head), legs: [pair(a.legs[0], b.legs[0]), pair(a.legs[1], b.legs[1])], arms: [pair(a.arms[0], b.arms[0]), pair(a.arms[1], b.arms[1])] };
    }
    case "fall": {
      const k = Math.pow(clamp(p * 1.7), 2);
      return {
        lean: lerp(0.2, 1.42, k), head: 0.25 * k,
        legs: [[lerp(-0.2, -1.1, k), lerp(-0.5, -1.6, k)], [lerp(0.5, -0.5, k), lerp(-0.1, -1.55, k)]],
        arms: [[lerp(1.8, 0.4, k), lerp(2.2, 1.5, k)], [lerp(2.1, 0.7, k), lerp(2.4, 1.7, k)]],
      };
    }
    case "crawl": {
      const s = Math.sin(t * 3.4);
      return { lean: 1.38, head: -0.25, legs: [[-0.25 + s * 0.25, -1.55], [0.25 - s * 0.25, -1.55]], arms: [[0.25 + s * 0.45, 0.2 + s * 0.3], [0.25 - s * 0.45, 0.2 - s * 0.3]] };
    }
    case "sit":
      return { lean: 0.34 + breathe, head: 0.45, legs: [[1.55, 0.05], [1.7, 0.2]], arms: [[0.7, 1.4], [0.85, 1.55]] };
    case "punch": {
      const c = (t * 2.4) % 1;
      const hit = c < 0.22 ? smooth(c / 0.22) : 1 - smooth((c - 0.22) / 0.5);
      return { lean: 0.14 + hit * 0.2, head: 0, legs: [[-0.45, -0.55], [0.5, 0.05]], arms: [[0.5, 2.5], [lerp(0.5, 1.55, hit), lerp(2.5, 1.6, hit)]] };
    }
    case "celebrate":
      return { lean: -0.08, head: -0.28, legs: [[-0.22, -0.18], [0.24, 0.18]], arms: [[-1.85, -2.55 + Math.sin(t * 5) * 0.08], [1.85, 2.55 - Math.sin(t * 5) * 0.08]], lift: Math.max(0, Math.sin(t * 5)) * 18 };
    default:
      return stand;
  }
}

/** Elbow/knee position for a 2-bone chain from a to b. */
function ik(a: P, b: P, l1: number, l2: number, flip: number): P {
  const dx = b.x - a.x;
  const dy = b.y - a.y;
  const d = clamp(Math.hypot(dx, dy), Math.abs(l1 - l2) + 0.1, l1 + l2 - 0.1);
  const base = Math.atan2(dy, dx);
  const off = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1));
  const ang = base + off * flip;
  return { x: a.x + Math.cos(ang) * l1, y: a.y + Math.sin(ang) * l1 };
}

/** Skeleton in local space: origin = point on the ground under the hero. */
export function skeleton(action: Action, t: number, progress: number): Skeleton {
  if (action === "pushup") {
    const depth = (Math.sin(t * 4.2) + 1) / 2;
    const feet: P = { x: -250, y: -14 };
    const chest: P = { x: 110, y: lerp(-190, -80, depth) };
    const hip: P = { x: lerp(feet.x, chest.x, 0.6), y: lerp(feet.y, chest.y, 0.6) };
    const knee: P = { x: lerp(feet.x, chest.x, 0.3), y: lerp(feet.y, chest.y, 0.3) };
    const hand: P = { x: 130, y: -8 };
    const elbow = ik(chest, hand, UPPER, FORE, 1);
    return {
      hip, chest, head: { x: chest.x + 88, y: chest.y - 36 }, headTilt: 0.1,
      legs: [[{ x: knee.x + 16, y: knee.y }, { x: feet.x + 22, y: feet.y }], [knee, feet]],
      arms: [[{ x: elbow.x + 28, y: elbow.y }, { x: hand.x + 34, y: hand.y }], [elbow, hand]],
    };
  }
  if (action === "pullup") {
    // Front view, hands locked on a bar at y = -720.
    const pull = (1 - Math.cos(t * 3.6)) / 2;
    const chest: P = { x: 0, y: lerp(-530, -690, pull) };
    const hip: P = { x: 0, y: chest.y + TORSO };
    const side = (s: number) => {
      const hand: P = { x: 150 * s, y: -720 };
      const shoulder: P = { x: 34 * s, y: chest.y + 14 };
      return [ik(shoulder, hand, UPPER + 14, FORE + 14, s), hand];
    };
    const leg = (s: number) => {
      const knee = polar(hip, THIGH, 0.1 * s);
      return [knee, polar(knee, SHIN, 0.03 * s + Math.sin(t * 3.6) * 0.04)];
    };
    return { hip, chest, head: { x: 0, y: chest.y - 82 }, headTilt: 0, legs: [leg(-1), leg(1)], arms: [side(-1), side(1)] };
  }

  const a = angles(action, t, progress);
  const hip: P = { x: 0, y: 0 };
  const chest = polar(hip, TORSO, Math.PI - a.lean);
  const head = polar(chest, HEAD_R + 18, Math.PI - a.lean - a.head);
  const legs = a.legs.map(([th, sh]) => {
    const knee = polar(hip, THIGH, th);
    return [knee, polar(knee, SHIN, sh)];
  }) as [P[], P[]];
  const shoulder = { x: lerp(hip.x, chest.x, 0.93), y: lerp(hip.y, chest.y, 0.93) };
  const arms = a.arms.map(([u, f]) => {
    const elbow = polar(shoulder, UPPER, u);
    return [elbow, polar(elbow, FORE, f)];
  }) as [P[], P[]];

  // Ground the pose: the lowest contact point rests on y = 0.
  const lowest = Math.max(hip.y + 34, head.y + HEAD_R, ...legs.flat().map((q) => q.y + 16), ...arms.flat().map((q) => q.y + 12));
  const dy = -lowest - (a.lift ?? 0);
  const move = (q: P) => ({ x: q.x, y: q.y + dy });
  return {
    hip: move(hip), chest: move(chest), head: move(head), headTilt: a.head + a.lean * 0.3,
    legs: legs.map((l) => l.map(move)) as [P[], P[]],
    arms: arms.map((l) => l.map(move)) as [P[], P[]],
  };
}

export interface BodyStyle {
  skin: string;
  far: string;
  torso: string;
  outline: string;
  accent: string | null;
  cracks: number;
  gold: boolean;
  glow: number;
}

function limb(ctx: CanvasRenderingContext2D, pts: P[], width: number, color: string, outline: string) {
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  for (const [w, c] of [[width + 13, outline], [width, color]] as const) {
    ctx.strokeStyle = c;
    ctx.lineWidth = w;
    ctx.beginPath();
    ctx.moveTo(pts[0].x, pts[0].y);
    for (const q of pts.slice(1)) ctx.lineTo(q.x, q.y);
    ctx.stroke();
  }
}

function disc(ctx: CanvasRenderingContext2D, p: P, r: number, color: string, outline: string) {
  ctx.beginPath();
  ctx.arc(p.x, p.y, r, 0, TAU);
  ctx.fillStyle = color;
  ctx.fill();
  ctx.lineWidth = 7;
  ctx.strokeStyle = outline;
  ctx.stroke();
}

function crackLines(seed: number) {
  const r = rng(seed);
  const lines: P[][] = [];
  const grow = (start: P, dir: number, steps: number) => {
    const line = [start];
    let cur = start;
    let d = dir;
    for (let i = 0; i < steps; i++) {
      d += (r() - 0.5) * 1.5;
      cur = { x: cur.x + Math.cos(d) * 0.2, y: cur.y + Math.sin(d) * 0.2 };
      if (Math.hypot(cur.x, cur.y) > 0.97) break;
      line.push(cur);
    }
    lines.push(line);
    return line;
  };
  const main = grow({ x: 0.25, y: -0.93 }, 1.9, 8);
  grow(main[Math.min(3, main.length - 1)], 0.4, 4);
  grow(main[Math.min(2, main.length - 1)], 2.9, 4);
  grow({ x: -0.9, y: -0.2 }, 0.2, 5);
  grow({ x: 0.9, y: 0.3 }, 3.0, 4);
  return lines;
}

const CRACKS = crackLines(7);

function drawCracks(ctx: CanvasRenderingContext2D, lines: P[][], map: (p: P) => P, amount: number, gold: boolean, width: number) {
  if (amount <= 0) return;
  const total = lines.reduce((s, l) => s + l.length - 1, 0);
  let budget = Math.ceil(total * clamp(amount));
  ctx.save();
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  ctx.strokeStyle = gold ? "#ffc53d" : "#1b1b2a";
  ctx.lineWidth = gold ? width * 1.5 : width;
  if (gold) {
    ctx.shadowColor = "#ffb300";
    ctx.shadowBlur = 26;
  }
  for (const line of lines) {
    if (budget <= 0) break;
    ctx.beginPath();
    const first = map(line[0]);
    ctx.moveTo(first.x, first.y);
    for (let i = 1; i < line.length && budget > 0; i++, budget--) {
      const q = map(line[i]);
      ctx.lineTo(q.x, q.y);
    }
    ctx.stroke();
  }
  ctx.restore();
}

export function drawStickman(ctx: CanvasRenderingContext2D, sk: Skeleton, style: BodyStyle, t: number) {
  const { skin, far, outline } = style;

  if (style.glow > 0) {
    const g = ctx.createRadialGradient(sk.head.x, sk.head.y, 20, sk.head.x, sk.head.y, 290);
    g.addColorStop(0, `rgba(255,255,255,${0.3 * style.glow})`);
    g.addColorStop(1, "rgba(255,255,255,0)");
    ctx.fillStyle = g;
    ctx.fillRect(sk.head.x - 300, sk.head.y - 300, 600, 600);
  }

  const leg = (i: 0 | 1, color: string) => {
    limb(ctx, [sk.hip, ...sk.legs[i]], 40, color, outline);
    const foot = sk.legs[i][1];
    limb(ctx, [foot, { x: foot.x + 30, y: foot.y + 3 }], 34, color, outline);
  };
  const arm = (i: 0 | 1, color: string) => {
    limb(ctx, [{ x: lerp(sk.hip.x, sk.chest.x, 0.93), y: lerp(sk.hip.y, sk.chest.y, 0.93) }, ...sk.arms[i]], 32, color, outline);
    disc(ctx, sk.arms[i][1], 25, color, outline);
  };

  arm(0, far);
  leg(0, far);

  // Torso: wide at the shoulders, narrow at the hip.
  const dx = sk.chest.x - sk.hip.x;
  const dy = sk.chest.y - sk.hip.y;
  const len = Math.hypot(dx, dy) || 1;
  const nx = -dy / len;
  const ny = dx / len;
  ctx.beginPath();
  ctx.moveTo(sk.hip.x + nx * 32, sk.hip.y + ny * 32);
  ctx.lineTo(sk.chest.x + nx * 54, sk.chest.y + ny * 54);
  ctx.quadraticCurveTo(sk.chest.x + (dx / len) * 34, sk.chest.y + (dy / len) * 34, sk.chest.x - nx * 54, sk.chest.y - ny * 54);
  ctx.lineTo(sk.hip.x - nx * 32, sk.hip.y - ny * 32);
  ctx.quadraticCurveTo(sk.hip.x - (dx / len) * 34, sk.hip.y - (dy / len) * 34, sk.hip.x + nx * 32, sk.hip.y + ny * 32);
  ctx.closePath();
  ctx.fillStyle = style.torso;
  ctx.fill();
  ctx.lineWidth = 8;
  ctx.strokeStyle = outline;
  ctx.stroke();
  drawCracks(ctx, [CRACKS[0]], (q) => ({
    x: lerp(sk.chest.x, sk.hip.x, (q.y + 0.93) * 0.62) + q.x * 34,
    y: lerp(sk.chest.y, sk.hip.y, (q.y + 0.93) * 0.62),
  }), style.cracks - 0.25, style.gold, 5);

  leg(1, skin);

  // Head
  const h = sk.head;
  const hg = ctx.createRadialGradient(h.x - 24, h.y - 28, 8, h.x, h.y, HEAD_R);
  hg.addColorStop(0, "#ffffff");
  hg.addColorStop(1, skin);
  disc(ctx, h, HEAD_R, skin, outline);
  ctx.beginPath();
  ctx.arc(h.x, h.y, HEAD_R - 4, 0, TAU);
  ctx.fillStyle = hg;
  ctx.fill();
  const c = Math.cos(sk.headTilt);
  const s = Math.sin(sk.headTilt);
  drawCracks(ctx, CRACKS, (q) => ({ x: h.x + (q.x * c - q.y * s) * HEAD_R, y: h.y + (q.x * s + q.y * c) * HEAD_R }), style.cracks, style.gold, 6);

  // Scarf: the brand mark, trailing behind the hero.
  if (style.accent) {
    const neck = { x: lerp(sk.chest.x, h.x, 0.16), y: lerp(sk.chest.y, h.y, 0.16) };
    const tail: P[] = [];
    for (let i = 0; i <= 8; i++) {
      const k = i / 8;
      tail.push({ x: neck.x - 20 - k * 185, y: neck.y + k * 46 + Math.sin(t * 8 - k * 5) * 24 * k });
    }
    limb(ctx, tail, 25, style.accent, outline);
    limb(ctx, [{ x: neck.x - 44, y: neck.y - 2 }, { x: neck.x + 40, y: neck.y + 4 }], 30, style.accent, outline);
  }

  arm(1, skin);
}
