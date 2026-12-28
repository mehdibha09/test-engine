export const W: number;
export const H: number;

export interface Scene {
  id: string;
  beats?: number;
  [key: string]: unknown;
}
export interface Story {
  meta: { slug: string; title: string; channel?: string; bpm: number; fps?: number; assets: string };
  music?: { file?: string; drop?: number; dropScene?: string; volume?: number };
  scenes: Scene[];
}
export interface Timeline {
  scenes: (Scene & { index: number; start: number; duration: number })[];
  duration: number;
  spb: number;
  dropTime: number;
  musicStart: number;
}
export function buildTimeline(story: Story): Timeline;
export function renderFrame(
  ctx: CanvasRenderingContext2D,
  story: Story,
  timeline: Timeline,
  images: Record<string, CanvasImageSource & { width: number; height: number }>,
  t: number,
): void;
