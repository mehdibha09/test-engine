import { readFile } from "node:fs/promises";
import path from "node:path";
import { MUSIC_DIR, listMusic } from "@/lib/studio";

export async function GET(_: Request, { params }: { params: Promise<{ name: string }> }) {
  const name = decodeURIComponent((await params).name);
  // Only names that are really in the folder can be read.
  if (!(await listMusic()).includes(name)) return new Response("Not found", { status: 404 });
  const data = await readFile(path.join(/*turbopackIgnore: true*/ MUSIC_DIR, name));
  return new Response(new Uint8Array(data), { headers: { "Content-Type": "audio/mpeg" } });
}
