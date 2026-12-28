import { NextResponse } from "next/server";
import { eq } from "drizzle-orm";
import { db } from "@/db";
import { stories } from "@/db/schema";
import { validateStory } from "@/engine/types";

const parseId = (v: string) => (/^\d{1,9}$/.test(v) ? Number(v) : null);
const missing = () => NextResponse.json({ errors: ["Story not found."] }, { status: 404 });

export async function PUT(request: Request, { params }: { params: Promise<{ id: string }> }) {
  const id = parseId((await params).id);
  if (id === null) return missing();
  const body = await request.json().catch(() => null);
  const result = validateStory(body?.spec);
  if (!result.ok) return NextResponse.json({ errors: result.errors }, { status: 400 });
  const [row] = await db
    .update(stories)
    .set({ spec: result.story, title: result.story.title, updatedAt: new Date() })
    .where(eq(stories.id, id))
    .returning();
  return row ? NextResponse.json(row) : missing();
}

export async function DELETE(_: Request, { params }: { params: Promise<{ id: string }> }) {
  const id = parseId((await params).id);
  if (id === null) return missing();
  const [row] = await db.delete(stories).where(eq(stories.id, id)).returning({ id: stories.id });
  return row ? NextResponse.json(row) : missing();
}
