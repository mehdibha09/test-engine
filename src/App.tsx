import { useEffect, useState } from 'react';
import { usePlayer, type Images } from './studio/usePlayer';
import { ChannelKit, StyleGuide } from './studio/Guide';
import type { Story } from '../engine/core.js';
import pilot from '../stories/cliff-young.json';

const assetUrls = import.meta.glob('../assets/cliff-young/*.webp', { eager: true, query: '?url', import: 'default' }) as Record<string, string>;

const loadImg = (src: string) =>
  new Promise<HTMLImageElement>((res, rej) => {
    const img = new Image();
    img.onload = () => res(img);
    img.onerror = rej;
    img.src = src;
  });

const button = 'rounded-xl px-4 py-2 text-sm font-bold transition disabled:opacity-40 cursor-pointer disabled:cursor-default';
const TABS = ['Studio', 'Style DNA', 'Channel kit'] as const;

function Studio({ images, onImages }: { images: Images; onImages: (i: Images) => void }) {
  const [story, setStory] = useState<Story>(pilot as unknown as Story);
  const [draft, setDraft] = useState(() => JSON.stringify(pilot, null, 2));
  const [music, setMusic] = useState<File | null>(null);
  const [jsonError, setJsonError] = useState('');
  const p = usePlayer(story, images, music);

  const apply = () => {
    try {
      const next = JSON.parse(draft) as Story;
      if (!next.meta?.bpm || !next.scenes?.length) throw new Error('Needs meta.bpm and at least one scene.');
      setStory(next);
      setJsonError('');
    } catch (e) {
      setJsonError((e as Error).message);
    }
  };

  const addImages = async (files: FileList | null) => {
    if (!files) return;
    const added: Images = {};
    for (const f of Array.from(files)) added[f.name.replace(/\.\w+$/, '')] = await loadImg(URL.createObjectURL(f));
    onImages({ ...images, ...added });
  };

  const save = () => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([draft], { type: 'application/json' }));
    a.download = `${story.meta.slug}.json`;
    a.click();
  };

  const current = [...p.timeline.scenes].reverse().find((s) => p.time >= s.start)?.id;

  return (
    <div className="grid gap-8 lg:grid-cols-[minmax(0,360px)_1fr]">
      <section className="mx-auto w-full max-w-[360px]">
        <canvas ref={p.canvasRef} width={1080} height={1920} className="aspect-[9/16] w-full rounded-3xl bg-black shadow-2xl ring-1 ring-white/10" />
        <input
          type="range"
          aria-label="Timeline"
          className="mt-3 w-full accent-orange-500"
          min={0}
          max={p.timeline.duration}
          step={0.033}
          value={p.time}
          disabled={p.recording}
          onChange={(e) => p.seek(Number(e.target.value))}
        />
        <div className="flex items-center justify-between gap-2">
          <button className={`${button} bg-orange-500 text-black hover:bg-orange-400`} onClick={() => (p.playing ? p.stop() : p.play())}>
            {p.playing ? (p.recording ? 'Cancel export' : 'Pause') : '▶ Play'}
          </button>
          <span className="text-xs tabular-nums text-slate-400">
            {p.time.toFixed(1)} / {p.timeline.duration.toFixed(1)}s
          </span>
          <button className={`${button} bg-white/10 hover:bg-white/20`} disabled={p.playing} onClick={() => p.play(true)}>
            {p.recording ? 'Recording…' : '⬇ Export video'}
          </button>
        </div>
        <p className="mt-2 text-xs text-slate-500">Export records in real time, so keep this tab visible. For the best quality use render.mjs.</p>
        {p.error && <p className="mt-2 text-sm text-red-400">{p.error}</p>}
      </section>

      <section className="min-w-0 space-y-5">
        <div className="flex flex-wrap gap-2">
          {p.timeline.scenes.map((s) => (
            <button
              key={s.id}
              onClick={() => p.seek(s.start + s.duration * 0.8)}
              className={`cursor-pointer rounded-lg border px-3 py-1.5 text-xs ${current === s.id ? 'border-orange-500 bg-orange-500/20' : 'border-white/10 hover:bg-white/10'}`}
            >
              {s.id} <span className="text-slate-500">{s.duration.toFixed(1)}s</span>
            </button>
          ))}
        </div>

        <div className="grid gap-3 sm:grid-cols-2">
          <label className="rounded-xl border border-dashed border-white/20 p-4 text-sm">
            <b>Add music</b>
            <span className="block truncate text-xs text-slate-400">{music?.name ?? 'Not included in this page. Pick an MP3 from your Drive.'}</span>
            <input type="file" accept="audio/*" className="mt-2 w-full text-xs" onChange={(e) => setMusic(e.target.files?.[0] ?? null)} />
            <span className="mt-1 block text-xs text-slate-500">The pilot is timed to FUNK UNIVERSO (95 BPM).</span>
          </label>
          <label className="rounded-xl border border-dashed border-white/20 p-4 text-sm">
            <b>Add your images</b>
            <span className="block text-xs text-slate-400">Use the file name (without extension) in “bg” or “img”. Cutouts need a transparent background.</span>
            <input type="file" accept="image/*" multiple className="mt-2 w-full text-xs" onChange={(e) => addImages(e.target.files)} />
          </label>
        </div>

        <div>
          <div className="mb-2 flex items-center justify-between gap-2">
            <h2 className="font-display text-2xl">Story template</h2>
            <div className="flex gap-2">
              <button className={`${button} bg-white/10 hover:bg-white/20`} onClick={save}>Save JSON</button>
              <button className={`${button} bg-emerald-500 text-black hover:bg-emerald-400`} onClick={apply}>Apply changes</button>
            </div>
          </div>
          <textarea
            aria-label="Story JSON"
            spellCheck={false}
            value={draft}
            onChange={(e) => setDraft(e.target.value)}
            className="h-96 w-full rounded-xl border border-white/10 bg-black/40 p-4 font-mono text-xs leading-relaxed text-slate-200"
          />
          {jsonError && <p className="mt-1 text-sm text-red-400">{jsonError}</p>}
          <p className="mt-1 text-xs text-slate-500">
            Text styles: hook, caption, pop, banner, ground. Effects: rain, dust, embers, confetti, lightning, speedlines, spotlight, sunburst. Wrap a word in *stars* to
            highlight it.
          </p>
        </div>
      </section>
    </div>
  );
}

export default function App() {
  const [tab, setTab] = useState<(typeof TABS)[number]>('Studio');
  const [images, setImages] = useState<Images | null>(null);

  useEffect(() => {
    Promise.all(Object.entries(assetUrls).map(async ([path, url]) => [path.split('/').pop()!.replace('.webp', ''), await loadImg(url)] as const)).then(
      (entries) => setImages(Object.fromEntries(entries)),
    );
  }, []);

  return (
    <div className="min-h-screen bg-[#0b0f1e] text-slate-100">
      <header className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-5 py-6">
        <h1 className="font-display text-3xl tracking-wide">
          RELENTLESS <span className="text-orange-500">INK</span> <span className="text-slate-500">ENGINE</span>
        </h1>
        <nav className="flex gap-1 rounded-xl bg-white/5 p-1">
          {TABS.map((t) => (
            <button key={t} onClick={() => setTab(t)} className={`${button} ${tab === t ? 'bg-white text-black' : 'text-slate-300'}`}>
              {t}
            </button>
          ))}
        </nav>
      </header>
      <main className="mx-auto max-w-6xl px-5 pb-16">
        {/* the studio stays mounted so edits survive tab switches */}
        <div hidden={tab !== 'Studio'}>{images ? <Studio images={images} onImages={setImages} /> : <p>Loading art…</p>}</div>
        {tab === 'Style DNA' && <StyleGuide />}
        {tab === 'Channel kit' && <ChannelKit />}
      </main>
    </div>
  );
}
