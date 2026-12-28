// Server-only helpers: seeding, music folder and the background render job.
import { spawn } from "node:child_process";
import { mkdir, readdir, rm, writeFile } from "node:fs/promises";
import path from "node:path";
import { asc, desc, eq, sql } from "drizzle-orm";
import { db } from "@/db";
import { renders, stories } from "@/db/schema";
import { TEMPLATES, buildFromTemplate } from "@/engine/templates";
import type { Story } from "@/engine/types";

export const RENDER_DIR = path.join(process.cwd(), "renders");
export const MUSIC_DIR = path.join(process.cwd(), "music");

const state = globalThis as typeof globalThis & { __renderJob?: number | null };

export async function listStories() {
  return db.select().from(stories).orderBy(desc(stories.updatedAt), asc(stories.id)).limit(100);
}

/** Put one example of each template in an empty studio. */
export async function seedIfEmpty() {
  await db.transaction(async (tx) => {
    await tx.execute(sql`select pg_advisory_xact_lock(424242)`);
    const [{ count }] = await tx.select({ count: sql<number>`count(*)::int` }).from(stories);
    if (count > 0) return;
    await tx.insert(stories).values(
      TEMPLATES.map((t) => {
        const spec = buildFromTemplate(t.id)!;
        return { title: spec.title, template: t.id, spec };
      }),
    );
  });
}

export async function listMusic(): Promise<string[]> {
  try {
    return (await readdir(MUSIC_DIR)).filter((f) => /\.(mp3|wav|m4a|ogg)$/i.test(f)).sort();
  } catch {
    return [];
  }
}

export async function getRender(id: number) {
  const [row] = await db.select().from(renders).where(eq(renders.id, id));
  if (row?.status === "running" && state.__renderJob !== row.id) {
    // The server restarted while this job was running.
    const failed = { status: "failed" as const, error: "Render was interrupted. Start it again." };
    await db.update(renders).set(failed).where(eq(renders.id, id));
    return { ...row, ...failed };
  }
  return row;
}

export async function startRender(storyId: number, spec: Story) {
  if (state.__renderJob != null) return null;
  state.__renderJob = -1; // reserve the slot before the first await
  try {
    const [job] = await db.insert(renders).values({ storyId }).returning();
    state.__renderJob = job.id;
    await mkdir(RENDER_DIR, { recursive: true });
    const specFile = path.join(RENDER_DIR, `${job.id}.json`);
    await writeFile(specFile, JSON.stringify(spec));

    const child = spawn(
      process.execPath,
      ["--no-warnings", "--experimental-strip-types", "scripts/render.ts", specFile, "-o", path.join(RENDER_DIR, `${job.id}.mp4`)],
      { cwd: process.cwd(), stdio: ["ignore", "pipe", "pipe"] },
    );
    let buffer = "";
    let errors = "";
    let saved = 0;
    child.stdout.on("data", (chunk) => {
      buffer += chunk;
      const lines = buffer.split("\n");
      buffer = lines.pop() ?? "";
      for (const line of lines) {
        const pct = Number(line.match(/^PROGRESS (\d+)/)?.[1]);
        if (pct >= saved + 4) {
          saved = pct;
          void db.update(renders).set({ progress: Math.min(99, pct) }).where(sql`${renders.id} = ${job.id} and ${renders.status} = 'running'`).catch(() => {});
        }
      }
    });
    child.stderr.on("data", (chunk) => (errors = (errors + chunk).slice(-600)));
    const timer = setTimeout(() => child.kill("SIGKILL"), 8 * 60_000);
    let finished = false;
    const finish = async (ok: boolean, message: string) => {
      if (finished) return;
      finished = true;
      clearTimeout(timer);
      try {
        await db.update(renders)
          .set(ok ? { status: "done", progress: 100 } : { status: "failed", error: message || "Render failed." })
          .where(eq(renders.id, job.id));
        await rm(specFile, { force: true });
      } finally {
        state.__renderJob = null;
      }
    };
    child.on("error", (e) => void finish(false, e.message).catch(() => {}));
    child.on("close", (code) => void finish(code === 0, errors.trim()).catch(() => {}));
    return job;
  } catch (e) {
    state.__renderJob = null;
    throw e;
  }
}
