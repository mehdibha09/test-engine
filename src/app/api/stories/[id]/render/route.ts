import { NextResponse } from "next/server";
import { eq } from "drizzle-orm";
import { db } from "@/db";
import { stories } from "@/db/schema";
import { validateStory } from "@/engine/types";
import { startRender } from "@/lib/studio";

export async function POST(_: Request, { params }: { params: Promise<{ id: string }> }) {
  const raw = (await params).id;
  const [story] = /^\d{1,9}$/.test(raw) ? await db.select().from(stories).where(eq(stories.id, Number(raw))) : [];
  if (!story) return NextResponse.json({ errors: ["Story not found."] }, { status: 404 });
  const result = validateStory(story.spec);
  if (!result.ok) return NextResponse.json({ errors: result.errors }, { status: 400 });
  const job = await startRender(story.id, result.story);
  if (!job) return NextResponse.json({ errors: ["Another video is rendering. Try again in a minute."] }, { status: 409 });
  return NextResponse.json(job, { status: 202 });
}
