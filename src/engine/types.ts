// Story format of the NEVER ERASED short engine.
// A short = a list of scenes. The same JSON drives the browser preview and the MP4 export.

export const WIDTH = 1080;
export const HEIGHT = 1920;
export const FPS = 30;

export const SETS = ["stairs", "road", "room", "gym", "summit", "void"] as const;
export const MOODS = ["cold", "night", "storm", "warm", "dawn", "dark"] as const;
export const ACTIONS = [
  "stand", "walk", "run", "climb", "drag", "fall", "crawl", "kneel",
  "rise", "pushup", "pullup", "sit", "punch", "celebrate",
] as const;
export const TEXT_STYLES = ["hook", "caption", "punch", "final"] as const;
export const CAMERAS = ["static", "push", "pull", "shake", "tilt"] as const;
export const TRANSITIONS = ["cut", "flash", "black", "whip", "blink"] as const;
export const WEATHER = ["none", "snow", "rain", "embers", "dust"] as const;
export const SFX = ["boom", "whoosh", "crack", "bell", "heartbeat", "riser", "chain", "tick", "shine"] as const;

export type SetName = (typeof SETS)[number];
export type Mood = (typeof MOODS)[number];
export type Action = (typeof ACTIONS)[number];
export type TextStyle = (typeof TEXT_STYLES)[number];
export type Camera = (typeof CAMERAS)[number];
export type Transition = (typeof TRANSITIONS)[number];
export type Weather = (typeof WEATHER)[number];
export type SfxName = (typeof SFX)[number];

export interface Scene {
  duration: number;
  set: SetName;
  mood: Mood;
  action: Action;
  text?: string; // "\n" for line breaks, *word* for accent colour
  textStyle?: TextStyle;
  camera?: Camera;
  transition?: Transition; // how this scene ENTERS
  weather?: Weather;
  sfx?: SfxName[];
  energy?: number; // 0..1 music intensity
  cracks?: number; // 0..1 damage at the END of the scene
  gold?: boolean; // cracks fill with gold (the NEVER ERASED signature)
  burdens?: string[]; // labelled stone blocks chained to the hero
  crowd?: "none" | "watch" | "laugh" | "run";
  counter?: { label: string; from: number; to: number; suffix?: string };
  prop?: "bell" | "door" | "none";
  zoom?: number; // 1 = normal framing
}

export interface Story {
  title: string;
  accent: string; // scarf + highlight colour
  watermark: string;
  music: { source: "synth" | "file"; file?: string; volume: number; start?: number };
  scenes: Scene[];
}

export const MAX_SECONDS = 60;

export function storyDuration(story: Story): number {
  return story.scenes.reduce((sum, s) => sum + s.duration, 0);
}

export function validateStory(input: unknown): { ok: true; story: Story } | { ok: false; errors: string[] } {
  const errors: string[] = [];
  const isObj = (v: unknown): v is Record<string, unknown> => typeof v === "object" && v !== null && !Array.isArray(v);
  if (!isObj(input)) return { ok: false, errors: ["Story must be a JSON object."] };

  const str = (v: unknown, max: number) => typeof v === "string" && v.length <= max;
  const num = (v: unknown, min: number, max: number) => typeof v === "number" && Number.isFinite(v) && v >= min && v <= max;
  const oneOf = (v: unknown, list: readonly string[]) => typeof v === "string" && list.includes(v);

  if (!str(input.title, 120) || !input.title) errors.push("title: required, max 120 characters.");
  if (typeof input.accent !== "string" || !/^#[0-9a-fA-F]{6}$/.test(input.accent)) errors.push("accent: use a #rrggbb colour.");
  if (!str(input.watermark, 40)) errors.push("watermark: max 40 characters.");
  const m = input.music;
  if (!isObj(m) || !oneOf(m.source, ["synth", "file"]) || !num(m.volume, 0, 1.5)) {
    errors.push('music: needs source "synth" | "file" and volume 0..1.5.');
  } else {
    if (m.source === "file" && (!str(m.file, 200) || /[\\/]/.test(m.file as string) || !/\.(mp3|wav|m4a|ogg)$/i.test(m.file as string))) {
      errors.push("music.file: a plain audio file name from the music/ folder.");
    }
    if (m.start !== undefined && !num(m.start, 0, 600)) errors.push("music.start: seconds 0..600.");
  }

  if (!Array.isArray(input.scenes) || input.scenes.length < 1 || input.scenes.length > 30) {
    errors.push("scenes: 1 to 30 scenes.");
    return { ok: false, errors };
  }
  let total = 0;
  input.scenes.forEach((s: unknown, i: number) => {
    const at = `scene ${i + 1}`;
    if (!isObj(s)) return void errors.push(`${at}: must be an object.`);
    if (!num(s.duration, 0.4, 15)) errors.push(`${at}: duration 0.4..15 seconds.`);
    else total += s.duration as number;
    if (!oneOf(s.set, SETS)) errors.push(`${at}: set must be ${SETS.join(", ")}.`);
    if (!oneOf(s.mood, MOODS)) errors.push(`${at}: mood must be ${MOODS.join(", ")}.`);
    if (!oneOf(s.action, ACTIONS)) errors.push(`${at}: action must be ${ACTIONS.join(", ")}.`);
    const opt = (key: string, list: readonly string[]) => {
      if (s[key] !== undefined && !oneOf(s[key], list)) errors.push(`${at}: ${key} must be ${list.join(", ")}.`);
    };
    opt("textStyle", TEXT_STYLES);
    opt("camera", CAMERAS);
    opt("transition", TRANSITIONS);
    opt("weather", WEATHER);
    opt("crowd", ["none", "watch", "laugh", "run"]);
    opt("prop", ["bell", "door", "none"]);
    if (s.text !== undefined && !str(s.text, 140)) errors.push(`${at}: text max 140 characters.`);
    if (s.energy !== undefined && !num(s.energy, 0, 1)) errors.push(`${at}: energy 0..1.`);
    if (s.cracks !== undefined && !num(s.cracks, 0, 1)) errors.push(`${at}: cracks 0..1.`);
    if (s.zoom !== undefined && !num(s.zoom, 0.6, 2.2)) errors.push(`${at}: zoom 0.6..2.2.`);
    if (s.gold !== undefined && typeof s.gold !== "boolean") errors.push(`${at}: gold true/false.`);
    if (s.sfx !== undefined && (!Array.isArray(s.sfx) || s.sfx.length > 6 || !s.sfx.every((x) => oneOf(x, SFX)))) {
      errors.push(`${at}: sfx from ${SFX.join(", ")}.`);
    }
    if (s.burdens !== undefined && (!Array.isArray(s.burdens) || s.burdens.length > 4 || !s.burdens.every((x) => str(x, 14)))) {
      errors.push(`${at}: burdens up to 4 labels of 14 characters.`);
    }
    if (s.counter !== undefined) {
      const c = s.counter;
      if (!isObj(c) || !str(c.label, 24) || !num(c.from, -1e9, 1e9) || !num(c.to, -1e9, 1e9) || (c.suffix !== undefined && !str(c.suffix, 10))) {
        errors.push(`${at}: counter needs label, from, to.`);
      }
    }
  });
  if (total > MAX_SECONDS) errors.push(`Total length ${total.toFixed(1)}s is over ${MAX_SECONDS}s.`);
  return errors.length ? { ok: false, errors } : { ok: true, story: input as unknown as Story };
}
