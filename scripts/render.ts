// Export a story to MP4 (1080x1920, 30 fps, H.264 + AAC, -14 LUFS) plus a cover image.
//   node scripts/render.ts stories/weight.json -o renders/weight.mp4 [--music-dir music] [--stills 0,5,12]
//   node scripts/render.ts --template bell -o renders/bell.mp4
import { spawn } from "node:child_process";
import { once } from "node:events";
import { existsSync } from "node:fs";
import { mkdir, readFile, rm, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";
import path from "node:path";
import { GlobalFonts, createCanvas } from "@napi-rs/canvas";
import { synthesize, toWav } from "../src/engine/audio.ts";
import { renderFrame } from "../src/engine/render.ts";
import { buildFromTemplate } from "../src/engine/templates.ts";
import { FPS, HEIGHT, WIDTH, storyDuration, validateStory } from "../src/engine/types.ts";

const require = createRequire(import.meta.url);
const args = process.argv.slice(2);
const flag = (name: string) => {
  const i = args.indexOf(name);
  return i >= 0 ? args[i + 1] : undefined;
};

function ffmpegPath(): string {
  if (process.env.FFMPEG_PATH) return process.env.FFMPEG_PATH;
  try {
    const p = require("ffmpeg-static") as string | null;
    if (p && existsSync(p)) return p;
  } catch {
    /* fall back to the system binary */
  }
  return "ffmpeg";
}

async function main() {
  const template = flag("--template");
  const file = args[0]?.startsWith("-") ? undefined : args[0];
  let raw: unknown;
  if (template) raw = buildFromTemplate(template);
  else if (file) raw = JSON.parse(await readFile(file, "utf8"));
  else throw new Error("Usage: node scripts/render.ts <story.json> | --template <id>  -o out.mp4");

  const result = validateStory(raw);
  if (!result.ok) throw new Error(result.errors.join("\n"));
  const story = result.story;

  GlobalFonts.registerFromPath(path.resolve("public/fonts/Anton-Regular.ttf"), "Anton");
  const canvas = createCanvas(WIDTH, HEIGHT);
  const ctx = canvas.getContext("2d") as unknown as CanvasRenderingContext2D;

  const out = path.resolve(flag("-o") ?? "renders/short.mp4");
  await mkdir(path.dirname(out), { recursive: true });
  const stem = out.replace(/\.mp4$/i, "");

  const stills = flag("--stills");
  if (stills) {
    for (const t of stills.split(",").map(Number)) {
      renderFrame(ctx, story, t);
      await writeFile(`${stem}-${t}.jpg`, await canvas.encode("jpeg", 88));
    }
    return;
  }

  renderFrame(ctx, story, 0);
  await writeFile(`${stem}.jpg`, await canvas.encode("jpeg", 92));

  let musicFile: string | null = null;
  if (story.music.source === "file" && story.music.file) {
    musicFile = path.resolve(flag("--music-dir") ?? "music", path.basename(story.music.file));
    if (!existsSync(musicFile)) throw new Error(`Music file not found: ${story.music.file} (put it in music/)`);
  }
  const wav = `${stem}.wav`;
  await writeFile(wav, toWav(synthesize(story, { music: !musicFile, sfx: true })));

  const total = storyDuration(story);
  const frames = Math.round(total * FPS);
  const audioArgs = musicFile
    ? [
        "-ss", String(story.music.start ?? 0), "-stream_loop", "-1", "-i", musicFile,
        "-filter_complex",
        `[2:a]volume=${story.music.volume * 0.55},afade=t=in:d=0.05,afade=t=out:st=${Math.max(0, total - 0.6)}:d=0.6[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]`,
      ]
    : ["-filter_complex", "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]"];

  const ff = spawn(
    ffmpegPath(),
    [
      "-y", "-loglevel", "error",
      "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${WIDTH}x${HEIGHT}`, "-r", String(FPS), "-i", "pipe:0",
      "-i", wav,
      ...audioArgs,
      "-map", "0:v", "-map", "[a]",
      "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
      "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
      "-t", total.toFixed(3), "-movflags", "+faststart", out,
    ],
    { stdio: ["pipe", "inherit", "pipe"] },
  );
  let ffError = "";
  ff.stderr.on("data", (d) => (ffError = (ffError + d).slice(-2000)));
  ff.stdin.on("error", () => {});
  const closed = once(ff, "close");

  let last = -1;
  for (let f = 0; f < frames; f++) {
    if (ff.exitCode !== null) break;
    renderFrame(ctx, story, f / FPS);
    const pixels = Buffer.from(canvas.data());
    if (!ff.stdin.write(pixels)) await Promise.race([once(ff.stdin, "drain"), closed]);
    const pct = Math.floor(((f + 1) / frames) * 100);
    if (pct !== last) console.log(`PROGRESS ${(last = pct)}`);
  }
  ff.stdin.end();
  const [code] = await closed;
  await rm(wav, { force: true });
  if (code !== 0) throw new Error(`ffmpeg failed: ${ffError}`);
  console.log(`DONE ${out}`);
}

main().catch((e) => {
  console.error(e instanceof Error ? e.message : e);
  process.exit(1);
});
