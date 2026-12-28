#!/usr/bin/env node
// CLI renderer: node render.mjs stories/cliff-young.json [--out out/x.mp4] [--music file] [--voice file] [--no-music] [--stills]
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createCanvas, GlobalFonts, loadImage } from '@napi-rs/canvas';
import ffmpegStatic from 'ffmpeg-static';
import { buildTimeline, renderFrame, W, H } from './engine/core.js';
import { RATE, renderSfx } from './engine/audio.js';

const root = path.dirname(fileURLToPath(import.meta.url));
const FFMPEG = process.env.FFMPEG || ffmpegStatic;
const args = process.argv.slice(2);
const opt = (name) => {
  const i = args.indexOf(name);
  return i >= 0 ? args[i + 1] : undefined;
};
const storyPath = args.find((a) => a.endsWith('.json'));
if (!storyPath) {
  console.error('usage: node render.mjs stories/<name>.json [--out f.mp4] [--music f.mp3] [--voice f.mp3] [--no-music] [--stills]');
  process.exit(1);
}

const font = (pkg, file, name) => GlobalFonts.registerFromPath(path.join(root, 'node_modules/@fontsource', pkg, 'files', file), name);
font('anton', 'anton-latin-400-normal.woff2', 'Anton');
font('inter', 'inter-latin-900-normal.woff2', 'Inter');
font('poppins', 'poppins-latin-600-normal.woff2', 'Poppins');

const story = JSON.parse(readFileSync(storyPath, 'utf8'));
const timeline = buildTimeline(story);
const assetDir = path.join(root, story.meta.assets);
const images = {};
for (const file of readdirSync(assetDir)) {
  if (/\.(webp|png|jpe?g)$/i.test(file)) images[path.parse(file).name] = await loadImage(path.join(assetDir, file));
}
// fail early on typos in the story file
for (const scene of story.scenes) {
  for (const name of [scene.bg, ...(scene.layers ?? []).map((l) => l.img)].filter(Boolean)) {
    if (!images[name]) throw new Error(`Scene "${scene.id}" uses missing image "${name}" (looked in ${assetDir})`);
  }
}

const canvas = createCanvas(W, H);
const ctx = canvas.getContext('2d');
mkdirSync(path.join(root, 'out'), { recursive: true });

if (args.includes('--stills')) {
  // one contact sheet: a frame at 75% of every scene (fast layout check)
  const cols = 4;
  const sheet = createCanvas(cols * 360, Math.ceil(timeline.scenes.length / cols) * 640);
  const s = sheet.getContext('2d');
  timeline.scenes.forEach((sc, i) => {
    renderFrame(ctx, story, timeline, images, sc.start + sc.duration * 0.85);
    s.drawImage(canvas, (i % cols) * 360, Math.floor(i / cols) * 640, 360, 640);
  });
  const file = path.join(root, 'out', `${story.meta.slug}-stills.jpg`);
  writeFileSync(file, sheet.toBuffer('image/jpeg', 90));
  console.log('stills ->', file);
  process.exit(0);
}

const out = opt('--out') ?? path.join(root, 'out', `${story.meta.slug}.mp4`);
const fps = story.meta.fps ?? 30;
const frames = Math.round(timeline.duration * fps);

const sfx = renderSfx(timeline);
const sfxFile = path.join(tmpdir(), `sfx-${process.pid}.f32`);
writeFileSync(sfxFile, Buffer.from(sfx.buffer));

let music = args.includes('--no-music') ? null : (opt('--music') ?? story.music?.file);
if (music && !existsSync(path.resolve(root, music))) {
  console.warn(`! music not found: ${music} (run: python3 tools/fetch_music.py) - rendering with SFX only`);
  music = null;
}
const voice = opt('--voice');

const input = ['-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-r', String(fps), '-i', 'pipe:0', '-f', 'f32le', '-ar', String(RATE), '-ac', '1', '-i', sfxFile];
const filters = ['[1:a]aformat=channel_layouts=stereo[sfx]'];
const mix = ['[sfx]'];
let n = 2;
if (music) {
  input.push('-ss', String(opt('--music') ? 0 : timeline.musicStart), '-i', path.resolve(root, music));
  const vol = (story.music?.volume ?? 0.85) * (voice ? 0.35 : 1);
  filters.push(`[${n}:a]atrim=0:${timeline.duration},volume=${vol},afade=t=in:d=0.25,afade=t=out:st=${timeline.duration - 1.2}:d=1.2,aformat=channel_layouts=stereo[mus]`);
  mix.push('[mus]');
  n++;
}
if (voice) {
  input.push('-i', path.resolve(voice));
  filters.push(`[${n}:a]aformat=channel_layouts=stereo[vox]`);
  mix.push('[vox]');
}
filters.push(`${mix.join('')}amix=inputs=${mix.length}:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]`);

const ff = spawn(FFMPEG, [...input, '-filter_complex', filters.join(';'), '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', String(timeline.duration), '-movflags', '+faststart', out], { stdio: ['pipe', 'ignore', 'pipe'] });
let log = '';
ff.stderr.on('data', (d) => (log = (log + d).slice(-4000)));

console.log(`rendering ${frames} frames (${timeline.duration.toFixed(1)}s, ${timeline.scenes.length} scenes)`);
for (let i = 0; i < frames; i++) {
  renderFrame(ctx, story, timeline, images, i / fps);
  const data = ctx.getImageData(0, 0, W, H).data;
  if (!ff.stdin.write(Buffer.from(data.buffer))) await once(ff.stdin, 'drain');
  if (i % (fps * 5) === 0) console.log(`  ${Math.round((i / frames) * 100)}%`);
}
ff.stdin.end();
const [code] = await once(ff, 'close');
rmSync(sfxFile, { force: true });
if (code !== 0) {
  console.error(log);
  process.exit(1);
}
console.log('video ->', out);
