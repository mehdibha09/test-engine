// renderFrame(ctx, story, time) — pure and deterministic. Used by the web preview and the MP4 exporter.
import { TAU, backOut, clamp, easeIn, easeOut, hexToRgba, lerp, rng, smooth } from "./math.ts";
import { GROUND, PALETTES, drawBell, drawBurdens, drawDoor, drawSet, drawWeather, glow } from "./sets.ts";
import { drawStickman, skeleton } from "./stickman.ts";
import type { BodyStyle } from "./stickman.ts";
import { HEIGHT, WIDTH, storyDuration } from "./types.ts";
import type { Action, Scene, Story, TextStyle } from "./types.ts";

type Ctx = CanvasRenderingContext2D;

const TRAVEL_SPEED: Partial<Record<Action, number>> = { walk: 190, run: 620, climb: 150, drag: 85, crawl: 70 };
const HERO_SCALE = 1.3;

export function sceneAt(story: Story, time: number) {
  let start = 0;
  for (let i = 0; i < story.scenes.length; i++) {
    const s = story.scenes[i];
    if (time < start + s.duration || i === story.scenes.length - 1) {
      return { scene: s, index: i, start, local: clamp(time - start, 0, s.duration) };
    }
    start += s.duration;
  }
  return { scene: story.scenes[0], index: 0, start: 0, local: 0 };
}

const bodyStyle = (scene: Scene, story: Story, cracks: number): BodyStyle => ({
  skin: "#eef0f8",
  far: "#a9adc4",
  torso: "#272a3d",
  outline: "#08080f",
  accent: story.accent,
  cracks,
  gold: !!scene.gold,
  glow: scene.mood === "dark" || scene.mood === "night" || scene.gold ? 1 : 0.45,
});

function drawCrowd(ctx: Ctx, mode: NonNullable<Scene["crowd"]>, t: number, mood: Scene["mood"]) {
  if (mode === "none") return;
  const spots = mode === "run" ? [-60, 150, 940, 1130] : [90, 225, 880, 1010];
  const base: BodyStyle = {
    skin: "#8c8fa6", far: "#6b6e85", torso: "#565a72", outline: PALETTES[mood].top,
    accent: null, cracks: 0, gold: false, glow: 0,
  };
  spots.forEach((x, i) => {
    const action: Action = mode === "run" ? "run" : mode === "laugh" && i % 2 === 0 ? "celebrate" : mode === "laugh" ? "punch" : "stand";
    ctx.save();
    ctx.globalAlpha = 0.78;
    ctx.translate(x, GROUND - 40 - (i % 2) * 30);
    const s = 0.62 + (i % 3) * 0.05;
    ctx.scale(x > 540 && mode !== "run" ? -s : s, s);
    drawStickman(ctx, skeleton(action, t * 0.9 + i * 1.7, 0.5), base, t + i);
    ctx.restore();
    if (mode === "laugh") {
      ctx.save();
      ctx.font = "54px Anton";
      ctx.textAlign = "center";
      ctx.fillStyle = `rgba(255,255,255,${0.35 + 0.3 * Math.sin(t * 7 + i * 2)})`;
      ctx.fillText("HA", x + (i % 2 ? 30 : -20), GROUND - 500 - (i % 2) * 90 - ((t * 60 + i * 30) % 60));
      ctx.restore();
    }
  });
}

interface Word { text: string; accent: boolean }

function parseLines(text: string): Word[][] {
  let accent = false;
  return text.split("\n").map((line) =>
    line.split(/\s+/).filter(Boolean).map((raw) => {
      if (raw.startsWith("*")) accent = true;
      const word = { text: raw.replace(/\*/g, ""), accent };
      if (raw.replace(/[^*\w]+$/, "").endsWith("*")) accent = false;
      return word;
    }),
  );
}

const TEXT_LOOK: Record<TextStyle, { size: number; y: number; stagger: number }> = {
  hook: { size: 168, y: 460, stagger: 0.14 },
  caption: { size: 82, y: 370, stagger: 0.07 },
  punch: { size: 230, y: 390, stagger: 0.18 },
  final: { size: 138, y: 390, stagger: 0.22 },
};

function drawText(ctx: Ctx, text: string, style: TextStyle, accent: string, local: number, duration: number, first: boolean, hasCounter: boolean) {
  const look = TEXT_LOOK[style];
  const lines = parseLines(text);
  ctx.save();
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.lineJoin = "round";
  let size = look.size;
  ctx.font = `${size}px Anton`;
  const widest = Math.max(1, ...lines.map((l) => ctx.measureText(l.map((w) => w.text).join(" ").toUpperCase()).width));
  if (widest > 900) size = Math.floor((size * 900) / widest);
  ctx.font = `${size}px Anton`;
  const lh = size * 1.16;
  const space = ctx.measureText(" ").width;
  const top = (hasCounter ? 180 : look.y) - ((lines.length - 1) * lh) / 2;
  const out = first ? 1 : clamp((duration - local) / 0.15);
  let n = 0;
  lines.forEach((line, li) => {
    const widths = line.map((w) => ctx.measureText(w.text.toUpperCase()).width);
    let x = 540 - (widths.reduce((a, b) => a + b, 0) + space * (line.length - 1)) / 2;
    line.forEach((word, wi) => {
      // The opening hook is fully readable at frame 0 (it is the thumbnail); words then pulse in turn.
      const delay = 0.06 + n * look.stagger;
      const k = first ? 1 - 0.12 * Math.sin(Math.PI * clamp((local - delay) / 0.25)) : clamp((local - delay) / 0.2);
      n++;
      if (k > 0) {
        ctx.save();
        ctx.globalAlpha = Math.min(1, k * 2) * out;
        ctx.translate(x + widths[wi] / 2, top + li * lh);
        const sc = style === "caption" ? lerp(0.85, 1, easeOut(k)) : lerp(1.55, 1, backOut(k));
        ctx.scale(sc, sc);
        const label = word.text.toUpperCase();
        ctx.strokeStyle = "rgba(6,6,14,0.92)";
        ctx.lineWidth = size * 0.17;
        ctx.strokeText(label, -widths[wi] / 2, 0);
        ctx.fillStyle = word.accent ? accent : "#ffffff";
        ctx.fillText(label, -widths[wi] / 2, 0);
        ctx.restore();
      }
      x += widths[wi] + space;
    });
  });
  ctx.restore();
}

function drawCounter(ctx: Ctx, c: NonNullable<Scene["counter"]>, accent: string, progress: number) {
  const value = Math.round(lerp(c.from, c.to, smooth(clamp(progress / 0.78))));
  const done = progress >= 0.78;
  const label = value.toLocaleString("en-US") + (c.suffix ?? "");
  ctx.save();
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  const pop = done ? 1 + 0.12 * Math.max(0, 1 - (progress - 0.78) * 8) : 1;
  ctx.fillStyle = "rgba(6,6,14,0.78)";
  ctx.beginPath();
  ctx.roundRect(250, 270, 580, 250, 34);
  ctx.fill();
  ctx.strokeStyle = hexToRgba(accent, 0.9);
  ctx.lineWidth = 6;
  ctx.stroke();
  ctx.font = "52px Anton";
  ctx.fillStyle = "rgba(255,255,255,0.75)";
  ctx.fillText(c.label.toUpperCase(), 540, 323);
  ctx.translate(540, 433);
  ctx.scale(pop, pop);
  ctx.font = "144px Anton";
  const w = ctx.measureText(label).width;
  if (w > 520) ctx.scale(520 / w, 520 / w);
  ctx.fillStyle = done ? accent : "#ffffff";
  ctx.fillText(label, 0, 0);
  ctx.restore();
}

function finish(ctx: Ctx, time: number) {
  // Vignette + film grain give the flat vectors a cinematic finish.
  const v = ctx.createRadialGradient(540, 920, 520, 540, 960, 1260);
  v.addColorStop(0, "rgba(0,0,0,0)");
  v.addColorStop(1, "rgba(0,0,0,0.68)");
  ctx.fillStyle = v;
  ctx.fillRect(0, 0, WIDTH, HEIGHT);
  const r = rng(Math.floor(time * 15) + 99);
  for (let i = 0; i < 360; i++) {
    ctx.fillStyle = i % 2 ? "rgba(255,255,255,0.07)" : "rgba(0,0,0,0.12)";
    ctx.fillRect(r() * WIDTH, r() * HEIGHT, 3, 3);
  }
}

function drawTransition(ctx: Ctx, scene: Scene, local: number) {
  const type = scene.transition ?? "cut";
  if (type === "flash") {
    const a = 1 - clamp(local / 0.3);
    if (a > 0) {
      ctx.fillStyle = `rgba(255,248,230,${a})`;
      ctx.fillRect(0, 0, WIDTH, HEIGHT);
    }
  } else if (type === "black") {
    const a = 1 - clamp(local / 0.35);
    if (a > 0) {
      ctx.fillStyle = `rgba(0,0,0,${a})`;
      ctx.fillRect(0, 0, WIDTH, HEIGHT);
    }
  } else if (type === "blink") {
    const k = easeOut(local / 0.45);
    if (k < 1) {
      ctx.fillStyle = "#000";
      ctx.beginPath();
      ctx.rect(0, 0, WIDTH, HEIGHT);
      ctx.ellipse(540, 960, 1500 * clamp(k * 2.2), 1350 * k + 1, 0, 0, TAU, true);
      ctx.fill("evenodd");
    }
  } else if (type === "whip") {
    const a = 1 - clamp(local / 0.22);
    if (a > 0) {
      const r = rng(5);
      for (let i = 0; i < 60; i++) {
        ctx.fillStyle = `rgba(255,255,255,${0.28 * a * r()})`;
        ctx.fillRect(r() * 600 - 100, r() * HEIGHT, 500 + r() * 800, 4 + r() * 26);
      }
    }
  }
}

export function renderFrame(ctx: Ctx, story: Story, time: number) {
  const total = storyDuration(story);
  const { scene, index, local, start } = sceneAt(story, time);
  const progress = scene.duration ? local / scene.duration : 0;
  const t = start + local;
  const prevCracks = index > 0 ? (story.scenes[index - 1].cracks ?? 0) : 0;
  const cracks = lerp(prevCracks, scene.cracks ?? prevCracks, smooth(progress * 1.4));

  ctx.save();
  ctx.clearRect(0, 0, WIDTH, HEIGHT);

  // Camera
  const cam = scene.camera ?? "push";
  let zoom = scene.zoom ?? 1;
  if (cam === "push") zoom *= 1 + 0.1 * smooth(progress);
  if (cam === "pull") zoom *= 1.16 - 0.14 * easeOut(progress);
  let sx = 0;
  let sy = 0;
  let rot = 0;
  const impact = scene.sfx?.includes("boom") ? Math.max(0, 1 - local / 0.45) : 0;
  const shake = (cam === "shake" ? 7 : 0) + impact * 26;
  if (shake) {
    sx = Math.sin(t * 61) * shake;
    sy = Math.cos(t * 47) * shake;
  }
  if (cam === "tilt") rot = lerp(-0.045, 0.025, smooth(progress));
  if (scene.transition === "whip") sx += (1 - easeOut(local / 0.28)) * 260;

  const focusY = GROUND - 300;
  ctx.translate(540 + sx, focusY + sy);
  ctx.rotate(rot);
  ctx.scale(zoom, zoom);
  ctx.translate(-540, -focusY);

  const travel = (TRAVEL_SPEED[scene.action] ?? 0) * local;
  drawSet(ctx, scene.set, scene.mood, t, travel);

  const released = scene.gold && scene.burdens?.length ? easeIn(clamp((progress - 0.25) / 0.5)) : 0;
  const open = smooth(clamp((progress - 0.15) / 0.6));
  if (scene.prop === "door") drawDoor(ctx, 780, open);
  if (scene.prop === "bell") drawBell(ctx, 800, t, !!scene.sfx?.includes("bell"), "QUIT");

  drawCrowd(ctx, scene.crowd ?? "none", t, scene.mood);

  const lying = scene.action === "fall" || scene.action === "crawl";
  const heroX = scene.prop === "bell" ? 420 : (scene.burdens?.length ? 650 : 540) - (lying ? 110 : 0);
  const sk = skeleton(scene.action, local, progress);
  const grounded = scene.action !== "pullup";

  if (scene.action === "pullup") {
    ctx.fillStyle = "#14141f";
    for (const x of [heroX - 300, heroX + 272]) ctx.fillRect(x, GROUND - 800, 28, 800);
    ctx.fillStyle = "#c9ccd8";
    ctx.fillRect(heroX - 320, GROUND - 720 * HERO_SCALE - 12, 640, 26);
  }

  // Contact shadow
  if (grounded) {
    ctx.save();
    ctx.translate(heroX, GROUND + 10);
    ctx.scale(1, 0.13);
    glow(ctx, 0, 0, 260, "#000000", 0.7);
    ctx.restore();
  }

  if (scene.burdens?.length) drawBurdens(ctx, scene.burdens, { x: heroX + sk.hip.x * HERO_SCALE, y: GROUND + sk.hip.y * HERO_SCALE }, t, released);

  if (scene.gold) {
    const pulse = 0.34 + 0.08 * Math.sin(t * 5);
    glow(ctx, heroX, GROUND - 320, 620, "#ffc14d", pulse * smooth(progress * 2));
  }

  ctx.save();
  ctx.translate(heroX, GROUND);
  ctx.scale(HERO_SCALE, HERO_SCALE);
  drawStickman(ctx, sk, bodyStyle(scene, story, cracks), t);
  if (scene.action === "sit") {
    ctx.fillStyle = "#12101c";
    ctx.fillRect(-90, -62, 150, 62);
  }
  ctx.restore();

  drawWeather(ctx, scene.weather ?? "none", t);
  ctx.restore();

  if (scene.mood === "storm" && scene.weather === "rain") {
    const bolt = (t * 0.7) % 1;
    if (bolt < 0.05) {
      ctx.fillStyle = `rgba(220,240,255,${0.35 * (1 - bolt / 0.05)})`;
      ctx.fillRect(0, 0, WIDTH, HEIGHT);
    }
  }
  finish(ctx, t);

  if (scene.counter) drawCounter(ctx, scene.counter, story.accent, progress);
  if (scene.text) drawText(ctx, scene.text, scene.textStyle ?? "caption", story.accent, local, scene.duration, index === 0, !!scene.counter);
  drawTransition(ctx, scene, local);

  if (story.watermark) {
    ctx.save();
    ctx.font = "34px Anton";
    ctx.textAlign = "center";
    ctx.fillStyle = "rgba(255,255,255,0.42)";
    ctx.fillText(story.watermark, 540, 1530);
    ctx.restore();
  }
  // Thin progress bar: a small retention cue.
  ctx.fillStyle = hexToRgba(story.accent, 0.85);
  ctx.fillRect(0, 0, WIDTH * clamp(time / total), 9);
}
