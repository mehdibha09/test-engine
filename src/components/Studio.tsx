"use client";

import { useEffect, useMemo, useState } from "react";
import Preview from "./Preview";
import { TEMPLATES } from "@/engine/templates";
import {
  ACTIONS, CAMERAS, MOODS, SETS, TEXT_STYLES, TRANSITIONS, WEATHER,
  validateStory, storyDuration, type Scene, type Story,
} from "@/engine/types";

export interface Item { id: number; title: string; template: string; spec: Story }
interface Job { id: number; status: "running" | "done" | "failed"; progress: number; error: string | null }

const field = "w-full rounded-lg border border-neutral-700 bg-neutral-950 px-2.5 py-1.5 text-sm text-neutral-100 outline-none focus:border-orange-500";
const card = "rounded-2xl border border-neutral-800 bg-neutral-900/70 p-4";
const ghost = "rounded-lg border border-neutral-700 px-3 py-1.5 text-xs font-semibold text-neutral-300 hover:border-orange-500 hover:text-white disabled:opacity-40";
const primary = "rounded-lg bg-orange-500 px-4 py-2 text-sm font-bold text-black hover:bg-orange-400 disabled:opacity-50";

async function api<T>(url: string, method = "GET", body?: unknown): Promise<T> {
  const res = await fetch(url, { method, headers: body ? { "Content-Type": "application/json" } : undefined, body: body ? JSON.stringify(body) : undefined });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.errors?.join(" ") ?? `Request failed (${res.status})`);
  return data as T;
}

function Select({ label, value, options, onChange }: { label: string; value: string; options: readonly string[]; onChange: (v: string) => void }) {
  return (
    <label className="block text-[11px] uppercase tracking-wide text-neutral-500">
      {label}
      <select className={field} value={value} onChange={(e) => onChange(e.target.value)}>
        {options.map((o) => <option key={o}>{o}</option>)}
      </select>
    </label>
  );
}

export default function Studio({ initial, music }: { initial: Item[]; music: string[] }) {
  const [items, setItems] = useState(initial);
  const [selected, setSelected] = useState<number | null>(initial[0]?.id ?? null);
  const [draft, setDraft] = useState<Story | null>(initial[0]?.spec ?? null);
  const [dirty, setDirty] = useState(false);
  const [templateId, setTemplateId] = useState(TEMPLATES[0].id);
  const [values, setValues] = useState<Record<string, string>>({});
  const [open, setOpen] = useState(0);
  const [seek, setSeek] = useState({ time: 0, nonce: 0 });
  const [job, setJob] = useState<Job | null>(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const template = TEMPLATES.find((t) => t.id === templateId)!;

  // Keep the preview on the last valid version while the user is typing.
  const check = useMemo(() => (draft ? validateStory(draft) : null), [draft]);
  const [preview, setPreview] = useState(draft);
  if (check?.ok && preview !== draft) setPreview(draft);

  useEffect(() => {
    if (job?.status !== "running") return;
    const timer = setTimeout(async () => {
      try {
        setJob(await api<Job>(`/api/renders/${job.id}`));
      } catch {
        setJob({ ...job });
      }
    }, 1500);
    return () => clearTimeout(timer);
  }, [job]);

  async function run(fn: () => Promise<void>) {
    setBusy(true);
    setMessage("");
    try {
      await fn();
    } catch (e) {
      setMessage(e instanceof Error ? e.message : "Something went wrong.");
    } finally {
      setBusy(false);
    }
  }

  function choose(item: Item | undefined) {
    setSelected(item?.id ?? null);
    setDraft(item?.spec ?? null);
    setPreview(item?.spec ?? null);
    setDirty(false);
    setJob(null);
    setOpen(0);
    setMessage("");
    setSeek((s) => ({ time: 0, nonce: s.nonce + 1 }));
  }

  const edit = (patch: Partial<Story>) => {
    setDraft((d) => (d ? { ...d, ...patch } : d));
    setDirty(true);
    setJob(null);
  };
  const editScene = (i: number, patch: Partial<Scene>) => edit({ scenes: draft!.scenes.map((s, k) => (k === i ? { ...s, ...patch } : s)) });

  const create = () =>
    run(async () => {
      const item = await api<Item>("/api/stories", "POST", { template: templateId, values });
      setItems((list) => [item, ...list]);
      choose(item);
    });

  async function save() {
    const item = await api<Item>(`/api/stories/${selected}`, "PUT", { spec: draft });
    setItems((list) => list.map((x) => (x.id === item.id ? item : x)));
    setDirty(false);
  }

  const render = () =>
    run(async () => {
      if (dirty) await save();
      setJob(await api<Job>(`/api/stories/${selected}/render`, "POST"));
    });

  const remove = () => {
    if (!confirm("Delete this story?")) return;
    void run(async () => {
      await api(`/api/stories/${selected}`, "DELETE");
      const rest = items.filter((x) => x.id !== selected);
      setItems(rest);
      choose(rest[0]);
    });
  };

  function downloadJson() {
    const url = URL.createObjectURL(new Blob([JSON.stringify(draft, null, 2)], { type: "application/json" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = `story-${selected}.json`;
    a.click();
    URL.revokeObjectURL(url);
  }

  const sceneStart = (i: number) => draft!.scenes.slice(0, i).reduce((s, x) => s + x.duration, 0);

  return (
    <div className="grid grid-cols-[minmax(0,1fr)] gap-5 lg:grid-cols-[300px_minmax(0,360px)_minmax(0,1fr)]">
      <aside className="space-y-5">
        <section className={card}>
          <h2 className="mb-3 font-display text-lg uppercase tracking-wide">New short</h2>
          <div className="grid grid-cols-2 gap-2">
            {TEMPLATES.map((t) => (
              <button key={t.id} onClick={() => { setTemplateId(t.id); setValues({}); }}
                className={`rounded-lg border px-2 py-2 text-xs font-semibold ${t.id === templateId ? "border-orange-500 bg-orange-500/15 text-white" : "border-neutral-700 text-neutral-400 hover:text-white"}`}>
                {t.name}
              </button>
            ))}
          </div>
          <p className="my-3 text-xs text-neutral-400">{template.why}</p>
          <div className="space-y-2">
            {template.fields.map((f) => (
              <label key={`${template.id}-${f.key}`} className="block text-[11px] uppercase tracking-wide text-neutral-500">
                {f.label}
                <textarea className={`${field} resize-none normal-case tracking-normal`} rows={f.value.includes("\n") ? 2 : 1} maxLength={f.max}
                  value={values[f.key] ?? f.value} onChange={(e) => setValues({ ...values, [f.key]: e.target.value })} />
              </label>
            ))}
          </div>
          <p className="mt-2 text-[11px] text-neutral-500">Enter = new line. *Stars* = orange words.</p>
          <button onClick={create} disabled={busy} className={`${primary} mt-3 w-full`}>Generate short</button>
        </section>

        <section className={card}>
          <h2 className="mb-2 font-display text-lg uppercase tracking-wide">Library</h2>
          {items.length === 0 && <p className="text-sm text-neutral-500">No stories yet. Generate your first one.</p>}
          <ul className="max-h-80 space-y-1 overflow-y-auto">
            {items.map((x) => (
              <li key={x.id}>
                <button onClick={() => (!dirty || confirm("Discard unsaved changes?")) && choose(x)}
                  className={`w-full rounded-lg px-3 py-2 text-left text-sm ${x.id === selected ? "bg-orange-500 font-semibold text-black" : "text-neutral-300 hover:bg-neutral-800"}`}>
                  <span className="block truncate">{x.title}</span>
                  <span className="text-[11px] opacity-70">#{x.id} · {storyDuration(x.spec).toFixed(0)}s · {x.template}</span>
                </button>
              </li>
            ))}
          </ul>
        </section>
      </aside>

      <section className="lg:sticky lg:top-4 lg:self-start">
        {preview ? <Preview story={preview} seek={seek} /> : <p className="text-center text-neutral-500">Nothing to preview.</p>}
        {draft && (
          <div className={`${card} mt-4 space-y-3`}>
            <button onClick={render} disabled={busy || job?.status === "running" || !check?.ok} className={`${primary} w-full`}>
              {job?.status === "running" ? `Rendering ${job.progress}%` : "Export MP4 (1080×1920)"}
            </button>
            {job?.status === "running" && (
              <div className="h-2 overflow-hidden rounded bg-neutral-800"><div className="h-full bg-orange-500 transition-all" style={{ width: `${job.progress}%` }} /></div>
            )}
            {job?.status === "done" && (
              <div className="grid grid-cols-2 gap-2 text-center">
                <a className={primary} href={`/api/renders/${job.id}/file`}>Download video</a>
                <a className={ghost} href={`/api/renders/${job.id}/file?type=cover`}>Download cover</a>
              </div>
            )}
            {job?.status === "failed" && <p className="text-sm text-red-400">{job.error}</p>}
            {message && <p role="alert" className="text-sm text-red-400">{message}</p>}
          </div>
        )}
      </section>

      {draft && (
        <section className="space-y-4">
          <div className={card}>
            <div className="mb-3 flex flex-wrap items-center gap-2">
              <h2 className="mr-auto font-display text-lg uppercase tracking-wide">Editor {dirty && <span className="text-orange-400">•</span>}</h2>
              <button className={ghost} disabled={!dirty || busy || !check?.ok} onClick={() => run(save)}>Save</button>
              <button className={ghost} onClick={downloadJson}>JSON</button>
              <button className={`${ghost} hover:!border-red-500`} disabled={busy} onClick={remove}>Delete</button>
            </div>
            {check && !check.ok && <ul className="mb-3 text-sm text-red-400">{check.errors.slice(0, 4).map((e) => <li key={e}>{e}</li>)}</ul>}
            <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
              <label className="col-span-2 block text-[11px] uppercase tracking-wide text-neutral-500">Title
                <input className={field} value={draft.title} maxLength={120} onChange={(e) => edit({ title: e.target.value })} />
              </label>
              <label className="block text-[11px] uppercase tracking-wide text-neutral-500">Watermark
                <input className={field} value={draft.watermark} maxLength={40} onChange={(e) => edit({ watermark: e.target.value })} />
              </label>
              <label className="block text-[11px] uppercase tracking-wide text-neutral-500">Accent
                <input type="color" className={`${field} h-[34px] p-1`} value={draft.accent} onChange={(e) => edit({ accent: e.target.value })} />
              </label>
              <label className="col-span-2 block text-[11px] uppercase tracking-wide text-neutral-500">Music
                <select className={field} value={draft.music.source === "file" ? draft.music.file : ""}
                  onChange={(e) => edit({ music: e.target.value ? { ...draft.music, source: "file", file: e.target.value } : { source: "synth", volume: draft.music.volume } })}>
                  <option value="">Original engine soundtrack (claim-free)</option>
                  {music.map((m) => <option key={m} value={m}>{m} (check the licence)</option>)}
                </select>
              </label>
              <label className="block text-[11px] uppercase tracking-wide text-neutral-500">Volume
                <input type="range" min={0} max={1.5} step={0.05} className="mt-2 w-full accent-orange-500" value={draft.music.volume}
                  onChange={(e) => edit({ music: { ...draft.music, volume: Number(e.target.value) } })} />
              </label>
              <label className="block text-[11px] uppercase tracking-wide text-neutral-500">Start at (s)
                <input type="number" min={0} max={600} className={field} disabled={draft.music.source !== "file"} value={draft.music.start ?? 0}
                  onChange={(e) => edit({ music: { ...draft.music, start: Number(e.target.value) } })} />
              </label>
            </div>
          </div>

          <ol className="space-y-2">
            {draft.scenes.map((s, i) => (
              <li key={i} className="rounded-xl border border-neutral-800 bg-neutral-900/70">
                <button className="flex w-full items-center gap-3 px-4 py-2.5 text-left" onClick={() => { setOpen(open === i ? -1 : i); setSeek((x) => ({ time: sceneStart(i) + s.duration * 0.6, nonce: x.nonce + 1 })); }}>
                  <span className="font-display text-orange-400">{String(i + 1).padStart(2, "0")}</span>
                  <span className="flex-1 truncate text-sm">{s.text?.replace(/[*\n]/g, " ") || <span className="text-neutral-500">{s.action} · {s.set}</span>}</span>
                  <span className="font-mono text-xs text-neutral-500">{s.duration}s</span>
                </button>
                {open === i && (
                  <div className="grid grid-cols-2 gap-2 border-t border-neutral-800 p-4 sm:grid-cols-4">
                    <label className="col-span-2 block text-[11px] uppercase tracking-wide text-neutral-500 sm:col-span-4">On-screen text
                      <textarea rows={2} maxLength={140} className={field} value={s.text ?? ""} onChange={(e) => editScene(i, { text: e.target.value || undefined })} />
                    </label>
                    <Select label="Action" value={s.action} options={ACTIONS} onChange={(v) => editScene(i, { action: v as Scene["action"] })} />
                    <Select label="Place" value={s.set} options={SETS} onChange={(v) => editScene(i, { set: v as Scene["set"] })} />
                    <Select label="Mood" value={s.mood} options={MOODS} onChange={(v) => editScene(i, { mood: v as Scene["mood"] })} />
                    <Select label="Weather" value={s.weather ?? "none"} options={WEATHER} onChange={(v) => editScene(i, { weather: v as Scene["weather"] })} />
                    <Select label="Text style" value={s.textStyle ?? "caption"} options={TEXT_STYLES} onChange={(v) => editScene(i, { textStyle: v as Scene["textStyle"] })} />
                    <Select label="Camera" value={s.camera ?? "push"} options={CAMERAS} onChange={(v) => editScene(i, { camera: v as Scene["camera"] })} />
                    <Select label="Transition in" value={s.transition ?? "cut"} options={TRANSITIONS} onChange={(v) => editScene(i, { transition: v as Scene["transition"] })} />
                    <label className="block text-[11px] uppercase tracking-wide text-neutral-500">Seconds
                      <input type="number" step={0.2} min={0.4} max={15} className={field} value={s.duration} onChange={(e) => editScene(i, { duration: Number(e.target.value) })} />
                    </label>
                    {(["cracks", "energy"] as const).map((key) => (
                      <label key={key} className="col-span-2 block text-[11px] uppercase tracking-wide text-neutral-500">{key === "cracks" ? "Damage (cracks)" : "Music energy"}
                        <input type="range" min={0} max={1} step={0.05} className="w-full accent-orange-500" value={s[key] ?? (key === "energy" ? 0.4 : 0)} onChange={(e) => editScene(i, { [key]: Number(e.target.value) })} />
                      </label>
                    ))}
                    <label className="col-span-2 flex items-center gap-2 text-sm text-neutral-300">
                      <input type="checkbox" className="accent-orange-500" checked={!!s.gold} onChange={(e) => editScene(i, { gold: e.target.checked })} /> Gold scars
                    </label>
                    <div className="col-span-2 flex justify-end gap-2">
                      <button className={ghost} onClick={() => edit({ scenes: draft.scenes.flatMap((x, k) => (k === i ? [x, { ...x }] : [x])) })}>Duplicate</button>
                      <button className={ghost} disabled={draft.scenes.length === 1} onClick={() => edit({ scenes: draft.scenes.filter((_, k) => k !== i) })}>Remove</button>
                    </div>
                  </div>
                )}
              </li>
            ))}
          </ol>
        </section>
      )}
    </div>
  );
}
