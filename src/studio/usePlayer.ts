import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { buildTimeline, renderFrame, type Story } from '../../engine/core.js';
import { RATE, renderSfx } from '../../engine/audio.js';

export type Images = Record<string, HTMLImageElement>;

/** Preview + real time export of one story on a canvas. */
export function usePlayer(story: Story, images: Images, music: File | null) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const timeline = useMemo(() => buildTimeline(story), [story]);
  const [time, setTime] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [recording, setRecording] = useState(false);
  const [error, setError] = useState('');
  const audio = useRef<AudioContext | null>(null);
  const musicBuffer = useRef<AudioBuffer | null>(null);
  const stopFn = useRef<() => void>(() => {});
  const timeRef = useRef(0);

  const draw = useCallback(
    (t: number) => {
      const ctx = canvasRef.current?.getContext('2d');
      if (!ctx) return;
      try {
        renderFrame(ctx, story, timeline, images, t);
        setError('');
      } catch (e) {
        setError(`Render error: ${(e as Error).message}`);
      }
    },
    [story, timeline, images],
  );

  useEffect(() => {
    let alive = true;
    Promise.all(['100px Anton', '900 80px Inter', '600 36px Poppins'].map((f) => document.fonts.load(f))).finally(
      () => alive && draw(timeRef.current),
    );
    return () => {
      alive = false;
    };
  }, [draw]);

  useEffect(() => {
    musicBuffer.current = null;
    if (!music) return;
    let alive = true;
    const ac = (audio.current ??= new AudioContext());
    music
      .arrayBuffer()
      .then((b) => ac.decodeAudioData(b))
      .then((b) => alive && (musicBuffer.current = b))
      .catch(() => setError('Could not decode that audio file.'));
    return () => {
      alive = false;
    };
  }, [music]);

  const stop = useCallback(() => stopFn.current(), []);

  const play = useCallback(
    async (record = false) => {
      stopFn.current();
      const canvas = canvasRef.current;
      if (!canvas) return;
      const ac = (audio.current ??= new AudioContext());
      await ac.resume();
      const from = record || timeRef.current >= timeline.duration - 0.05 ? 0 : timeRef.current;
      const out = ac.createGain();
      out.connect(ac.destination);

      const sfxData = renderSfx(timeline);
      const sfx = ac.createBuffer(1, sfxData.length, RATE);
      sfx.getChannelData(0).set(sfxData);
      const sources: AudioBufferSourceNode[] = [];
      const start = (buffer: AudioBuffer, offset: number, volume: number) => {
        const src = ac.createBufferSource();
        const gain = ac.createGain();
        gain.gain.value = volume;
        src.buffer = buffer;
        src.connect(gain).connect(out);
        src.start(0, offset);
        sources.push(src);
      };
      start(sfx, from, 1);
      // the story's beat/drop offset only applies to the story's own track
      if (musicBuffer.current) start(musicBuffer.current, timeline.musicStart + from, story.music?.volume ?? 0.85);

      let recorder: MediaRecorder | null = null;
      let cancelled = false;
      if (record) {
        const dest = ac.createMediaStreamDestination();
        out.connect(dest);
        const stream = new MediaStream([...canvas.captureStream(30).getVideoTracks(), ...dest.stream.getAudioTracks()]);
        const type = ['video/mp4;codecs=avc1,mp4a.40.2', 'video/webm;codecs=vp9,opus', 'video/webm'].find((m) =>
          MediaRecorder.isTypeSupported(m),
        );
        recorder = new MediaRecorder(stream, { mimeType: type, videoBitsPerSecond: 8_000_000 });
        const chunks: Blob[] = [];
        recorder.ondataavailable = (e) => chunks.push(e.data);
        recorder.onstop = () => {
          setRecording(false);
          if (cancelled) return;
          const a = document.createElement('a');
          a.href = URL.createObjectURL(new Blob(chunks, { type }));
          a.download = `${story.meta.slug}.${type?.startsWith('video/mp4') ? 'mp4' : 'webm'}`;
          a.click();
          setTimeout(() => URL.revokeObjectURL(a.href), 10_000);
        };
        recorder.start(500);
        setRecording(true);
      }

      const t0 = ac.currentTime - from;
      let raf = 0;
      const finish = (complete: boolean) => {
        cancelAnimationFrame(raf);
        cancelled = !complete;
        sources.forEach((s) => s.stop());
        out.disconnect();
        if (recorder && recorder.state !== 'inactive') recorder.stop();
        stopFn.current = () => {};
        setPlaying(false);
      };
      const loop = () => {
        const t = ac.currentTime - t0;
        timeRef.current = Math.min(t, timeline.duration);
        setTime(timeRef.current);
        draw(timeRef.current);
        if (t >= timeline.duration) finish(true);
        else raf = requestAnimationFrame(loop);
      };
      stopFn.current = () => finish(false);
      setPlaying(true);
      loop();
    },
    [timeline, story, draw],
  );

  useEffect(() => () => stopFn.current(), [story, images]);

  const seek = useCallback(
    (t: number) => {
      stopFn.current();
      timeRef.current = t;
      setTime(t);
      draw(t);
    },
    [draw],
  );

  return { canvasRef, timeline, time, playing, recording, error, play, stop, seek };
}
