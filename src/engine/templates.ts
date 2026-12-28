// Story formulas distilled from the study (docs/STUDY.md). Fill the fields, get a full short.
import type { Scene, Story } from "./types.ts";

export interface Field {
  key: string;
  label: string;
  value: string;
  max: number;
}

export interface Template {
  id: string;
  name: string;
  why: string;
  fields: Field[];
  build: (v: Record<string, string>) => Story;
}

const base = (title: string, scenes: Scene[]): Story => ({
  title,
  accent: "#ff8a1f",
  watermark: "@NeverErasedVisuals",
  music: { source: "synth", volume: 0.9 },
  scenes,
});

const list = (s: string) => s.split(",").map((x) => x.trim()).filter(Boolean).slice(0, 4).map((x) => x.slice(0, 14));
const int = (s: string, fallback: number) => {
  const n = Number(s.replace(/[, ]/g, ""));
  return Number.isFinite(n) ? Math.min(1e9, Math.max(0, Math.round(n))) : fallback;
};

export const TEMPLATES: Template[] = [
  {
    id: "weight",
    name: "Hidden Weight",
    why: "The formula of your 695K short: a judgement, a hidden burden you can SEE, a turn, a question.",
    fields: [
      { key: "hook", label: "Hook (the judgement)", value: "THEY CALLED\nHIM *SLOW.*", max: 40 },
      { key: "reveal", label: "Mystery line", value: "NOBODY SAW\nWHAT HE *CARRIED.*", max: 60 },
      { key: "burdens", label: "Burdens (comma separated, max 4)", value: "DEBT, DOUBT, GRIEF", max: 60 },
      { key: "turn", label: "Turn line", value: "HE DIDN'T\n*STOP.*", max: 40 },
      { key: "payoff", label: "Payoff", value: "SAME STAIRS.\n*DIFFERENT WEIGHT.*", max: 60 },
      { key: "question", label: "Closing question", value: "WHAT ARE YOU\n*CARRYING?*", max: 60 },
    ],
    build: (v) => {
      const burdens = list(v.burdens);
      return base(`${v.hook} — Hidden Weight`.replace(/[\n*\s]+/g, " ").slice(0, 110), [
        { duration: 2.4, set: "stairs", mood: "cold", action: "drag", text: v.hook, textStyle: "hook", crowd: "laugh", burdens, camera: "push", sfx: ["boom", "chain"], energy: 0.45, cracks: 0.15 },
        { duration: 3.2, set: "stairs", mood: "cold", action: "drag", text: v.reveal, burdens, camera: "pull", transition: "whip", zoom: 1.05, sfx: ["chain"], energy: 0.35, cracks: 0.25, weather: "snow" },
        { duration: 3.4, set: "stairs", mood: "storm", action: "drag", burdens, camera: "tilt", transition: "whip", zoom: 1.12, weather: "rain", sfx: ["chain"], energy: 0.55, cracks: 0.45, text: burdens.slice(0, 2).join(". ") + "." },
        { duration: 3.2, set: "stairs", mood: "storm", action: "fall", burdens, camera: "shake", transition: "flash", weather: "rain", sfx: ["boom", "crack"], energy: 0.2, cracks: 0.75, zoom: 1.15 },
        { duration: 3.6, set: "void", mood: "dark", action: "kneel", burdens, text: "STAY DOWN?", camera: "push", transition: "blink", sfx: ["heartbeat", "riser"], energy: 0.1, cracks: 0.85, zoom: 1.2 },
        { duration: 3.4, set: "void", mood: "dark", action: "rise", text: v.turn, textStyle: "punch", camera: "push", sfx: ["crack", "shine"], energy: 0.65, cracks: 1, gold: true, weather: "embers" },
        { duration: 3.4, set: "stairs", mood: "dawn", action: "climb", burdens, text: "ONE MORE STEP.", transition: "flash", camera: "pull", sfx: ["boom", "chain"], energy: 0.95, cracks: 1, weather: "dust" },
        { duration: 3.2, set: "summit", mood: "dawn", action: "celebrate", text: v.payoff, textStyle: "final", transition: "flash", camera: "push", sfx: ["boom", "shine"], energy: 1, cracks: 1, gold: true },
        { duration: 2.8, set: "summit", mood: "dawn", action: "stand", text: v.question, textStyle: "final", camera: "push", zoom: 0.96, energy: 0.3, cracks: 1, gold: true, weather: "embers" },
      ]);
    },
  },
  {
    id: "bell",
    name: "The Quit Bell",
    why: "Breaking point on screen: an object that ends the pain if he touches it. Built for retention.",
    fields: [
      { key: "hook", label: "Hook question", value: "ONE RING AND\nTHE PAIN *STOPS.*", max: 50 },
      { key: "number", label: "Night number", value: "97", max: 6 },
      { key: "voice", label: "The voice in his head", value: "\"NOBODY WOULD\n*BLAME YOU.*\"", max: 60 },
      { key: "answer", label: "His answer", value: "*NOT TODAY.*", max: 30 },
      { key: "payoff", label: "Final line", value: "TIRED IS NOT\n*FINISHED.*", max: 60 },
    ],
    build: (v) => {
      const night = int(v.number, 97);
      return base(`${v.hook}`.replace(/[\n*\s]+/g, " ").slice(0, 110), [
        { duration: 2.6, set: "void", mood: "night", action: "kneel", prop: "bell", text: v.hook, textStyle: "hook", camera: "push", weather: "rain", sfx: ["bell", "boom"], energy: 0.25, cracks: 0.35 },
        { duration: 3.4, set: "road", mood: "storm", action: "run", weather: "rain", text: "EVERY NIGHT.\n*ALONE.*", transition: "whip", camera: "tilt", sfx: ["boom"], energy: 0.55, cracks: 0.4 },
        { duration: 3, set: "gym", mood: "night", action: "pushup", transition: "whip", zoom: 1.2, counter: { label: "Night", from: 1, to: night }, energy: 0.75, cracks: 0.55 },
        { duration: 3, set: "gym", mood: "dark", action: "pullup", transition: "flash", camera: "pull", text: "NO ONE\nIS *WATCHING.*", energy: 0.85, cracks: 0.65, sfx: ["boom"] },
        { duration: 3.2, set: "road", mood: "storm", action: "fall", transition: "whip", weather: "rain", camera: "shake", sfx: ["crack", "boom"], energy: 0.15, cracks: 0.8, zoom: 1.15 },
        { duration: 4, set: "void", mood: "dark", action: "kneel", prop: "bell", text: v.voice, camera: "push", transition: "blink", sfx: ["heartbeat", "riser"], energy: 0.05, cracks: 0.9 },
        { duration: 3.2, set: "void", mood: "dark", action: "rise", prop: "bell", text: v.answer, textStyle: "punch", sfx: ["crack", "shine"], energy: 0.6, cracks: 1, gold: true, weather: "embers" },
        { duration: 3.4, set: "road", mood: "dawn", action: "run", transition: "flash", camera: "pull", sfx: ["boom"], energy: 1, cracks: 1, gold: true, weather: "dust" },
        { duration: 3, set: "summit", mood: "dawn", action: "stand", text: v.payoff, textStyle: "final", transition: "flash", camera: "push", zoom: 0.98, sfx: ["shine"], energy: 0.4, cracks: 1, gold: true },
      ]);
    },
  },
  {
    id: "counter",
    name: "Day 1 → Day 365",
    why: "Numbers keep people watching: each counter is a promise that the next one is bigger.",
    fields: [
      { key: "hook", label: "Hook", value: "0 VIEWS.\n*DAY ONE.*", max: 40 },
      { key: "doubt", label: "Doubter line", value: "\"WHY ARE YOU\n*STILL TRYING?*\"", max: 60 },
      { key: "label", label: "Counter label", value: "VIDEOS MADE", max: 24 },
      { key: "total", label: "Final number", value: "365", max: 8 },
      { key: "payoff", label: "Final line", value: "EVERYONE STARTS\nAT *ZERO.*", max: 60 },
    ],
    build: (v) => {
      const n = int(v.total, 365);
      const at = (k: number) => Math.round(n * k);
      return base(`${v.hook}`.replace(/[\n*\s]+/g, " ").slice(0, 110), [
        { duration: 2.4, set: "room", mood: "night", action: "sit", text: v.hook, textStyle: "hook", camera: "push", sfx: ["boom"], energy: 0.3, cracks: 0.15, zoom: 1.15 },
        { duration: 3.4, set: "room", mood: "night", action: "sit", crowd: "laugh", text: v.doubt, camera: "pull", transition: "whip", energy: 0.3, cracks: 0.3 },
        { duration: 3.2, set: "road", mood: "cold", action: "walk", counter: { label: v.label, from: 1, to: at(0.12) }, transition: "whip", weather: "snow", energy: 0.55, cracks: 0.45 },
        { duration: 3.2, set: "road", mood: "storm", action: "run", counter: { label: v.label, from: at(0.12), to: at(0.4) }, transition: "flash", weather: "rain", camera: "tilt", sfx: ["boom"], energy: 0.75, cracks: 0.6 },
        { duration: 3.6, set: "room", mood: "dark", action: "kneel", text: "NOTHING\n*CHANGED.*", transition: "blink", sfx: ["heartbeat", "crack", "riser"], energy: 0.08, cracks: 0.85, zoom: 1.3 },
        { duration: 3, set: "void", mood: "dark", action: "rise", text: "*AGAIN.*", textStyle: "punch", sfx: ["crack", "shine"], energy: 0.65, cracks: 1, gold: true, weather: "embers" },
        { duration: 3.6, set: "stairs", mood: "warm", action: "climb", counter: { label: v.label, from: at(0.4), to: n }, transition: "flash", sfx: ["boom"], energy: 0.95, cracks: 1, weather: "dust" },
        { duration: 3.4, set: "summit", mood: "dawn", action: "celebrate", text: v.payoff, textStyle: "final", transition: "flash", camera: "push", sfx: ["boom", "shine"], energy: 1, cracks: 1, gold: true },
      ]);
    },
  },
  {
    id: "door",
    name: "Guess Who He Becomes",
    why: "Open loop from second 0: the viewer must stay to the end to see who walks out.",
    fields: [
      { key: "hook", label: "Hook", value: "WATCH WHO\n*WALKS OUT.*", max: 40 },
      { key: "past", label: "Who he was", value: "HE QUIT\n*EVERYTHING.*", max: 60 },
      { key: "vow", label: "The decision", value: "THEN ONE NIGHT:\n*NO MORE.*", max: 60 },
      { key: "days", label: "Days of work", value: "200", max: 6 },
      { key: "payoff", label: "Final line", value: "SAME MAN.\n*NEW PROOF.*", max: 60 },
    ],
    build: (v) =>
      base(`${v.hook}`.replace(/[\n*\s]+/g, " ").slice(0, 110), [
        { duration: 2.6, set: "void", mood: "night", action: "walk", prop: "door", text: v.hook, textStyle: "hook", camera: "push", sfx: ["boom", "riser"], energy: 0.35, cracks: 0.5 },
        { duration: 3.6, set: "room", mood: "night", action: "sit", text: v.past, transition: "blink", camera: "pull", zoom: 1.15, energy: 0.2, cracks: 0.65 },
        { duration: 3.6, set: "room", mood: "dark", action: "rise", text: v.vow, sfx: ["heartbeat"], energy: 0.3, cracks: 0.75, zoom: 1.2 },
        { duration: 3.2, set: "road", mood: "cold", action: "run", counter: { label: "Day", from: 1, to: int(v.days, 200) }, transition: "flash", weather: "snow", sfx: ["boom"], energy: 0.7, cracks: 0.8 },
        { duration: 2.8, set: "gym", mood: "night", action: "pushup", transition: "whip", zoom: 1.25, energy: 0.85, cracks: 0.85 },
        { duration: 2.8, set: "gym", mood: "warm", action: "punch", transition: "whip", camera: "tilt", sfx: ["boom"], energy: 0.9, cracks: 0.9 },
        { duration: 3.6, set: "void", mood: "dark", action: "walk", prop: "door", camera: "push", transition: "black", sfx: ["riser", "heartbeat"], energy: 0.15, cracks: 1, gold: true },
        { duration: 3.6, set: "summit", mood: "dawn", action: "stand", text: v.payoff, textStyle: "final", transition: "flash", camera: "push", zoom: 0.98, sfx: ["boom", "shine"], energy: 1, cracks: 1, gold: true, weather: "embers" },
      ]),
  },
];

export function buildFromTemplate(id: string, values: Record<string, unknown> = {}): Story | null {
  const template = TEMPLATES.find((t) => t.id === id);
  if (!template) return null;
  const v: Record<string, string> = {};
  for (const f of template.fields) {
    const given = values[f.key];
    v[f.key] = typeof given === "string" && given.trim() ? given.trim().slice(0, f.max) : f.value;
  }
  return template.build(v);
}
