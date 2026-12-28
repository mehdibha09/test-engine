"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { synthesize, SAMPLE_RATE } from "@/engine/audio";
import { renderFrame } from "@/engine/render";
import { storyDuration, type Story } from "@/engine/types";

export default function Preview({ story, seek }: { story: Story; seek: { time: number; nonce: number } }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const time = useRef(0);
  const raf = useRef(0);
  const audio = useRef<{ ctx?: AudioContext; el?: HTMLAudioElement }>({});
  const [now, setNow] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [fontReady, setFontReady] = useState(false);
  const total = storyDuration(story);

  const draw = useCallback(
    (t: number) => {
      const ctx = canvas.current?.getContext("2d");
      if (!ctx) return;
      ctx.setTransform(0.5, 0, 0, 0.5, 0, 0);
      renderFrame(ctx, story, Math.min(t, Math.max(0, total - 0.001)));
    },
    [story, total],
  );

  const stop = useCallback(() => {
    cancelAnimationFrame(raf.current);
    void audio.current.ctx?.close();
    audio.current.el?.pause();
    audio.current = {};
    setPlaying(false);
  }, []);

  useEffect(() => {
    const font = new FontFace("Anton", "url(/fonts/Anton-Regular.ttf)");
    font.load().then((f) => {
      document.fonts.add(f);
      setFontReady(true);
    }).catch(() => setFontReady(true));
    return stop;
  }, [stop]);

  useEffect(() => {
    stop();
    time.current = Math.min(time.current, total);
    draw(time.current);
  }, [draw, stop, total, fontReady]);

  useEffect(() => {
    if (!seek.nonce) return;
    stop();
    time.current = seek.time;
    setNow(seek.time);
    draw(seek.time);
    // Only react to new seek requests.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [seek.nonce]);

  async function play() {
    if (playing) return stop();
    if (time.current >= total - 0.05) time.current = 0;
    const offset = time.current;
    const useFile = story.music.source === "file" && !!story.music.file;
    const ctx = new AudioContext();
    const [left, right] = synthesize(story, { music: !useFile, sfx: true });
    const buffer = ctx.createBuffer(2, left.length, SAMPLE_RATE);
    buffer.getChannelData(0).set(left);
    buffer.getChannelData(1).set(right);
    const source = ctx.createBufferSource();
    source.buffer = buffer;
    source.connect(ctx.destination);
    let el: HTMLAudioElement | undefined;
    if (useFile) {
      el = new Audio(`/api/music/${encodeURIComponent(story.music.file!)}`);
      el.volume = Math.min(1, story.music.volume * 0.55);
      el.currentTime = (story.music.start ?? 0) + offset;
      void el.play().catch(() => {});
    }
    audio.current = { ctx, el };
    await ctx.resume();
    const began = ctx.currentTime;
    source.start(0, offset);
    setPlaying(true);
    const tick = () => {
      const t = offset + ctx.currentTime - began;
      time.current = Math.min(t, total);
      setNow(time.current);
      draw(time.current);
      if (t >= total) stop();
      else raf.current = requestAnimationFrame(tick);
    };
    raf.current = requestAnimationFrame(tick);
  }

  return (
    <div className="mx-auto w-full max-w-[340px]">
      <div className="overflow-hidden rounded-[2rem] border-[6px] border-neutral-800 bg-black shadow-2xl shadow-orange-950/40">
        <canvas ref={canvas} width={540} height={960} onClick={play} className="block aspect-[9/16] w-full cursor-pointer" aria-label="Video preview" />
      </div>
      <div className="mt-3 flex items-center gap-3">
        <button onClick={play} className="w-24 rounded-full bg-orange-500 py-2 text-sm font-bold text-black hover:bg-orange-400">
          {playing ? "Pause" : "Play"}
        </button>
        <input
          type="range" min={0} max={total} step={0.05} value={Math.min(now, total)} aria-label="Timeline"
          onChange={(e) => {
            stop();
            time.current = Number(e.target.value);
            setNow(time.current);
            draw(time.current);
          }}
          className="flex-1 accent-orange-500"
        />
        <span className="w-20 text-right font-mono text-xs text-neutral-400">{Math.min(now, total).toFixed(1)}/{total.toFixed(1)}s</span>
      </div>
    </div>
  );
}
