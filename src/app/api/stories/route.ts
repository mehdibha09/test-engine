import { NextResponse } from "next/server";
import { sql } from "drizzle-orm";
import { db } from "@/db";
import { stories } from "@/db/schema";
import { buildFromTemplate } from "@/engine/templates";
import { validateStory } from "@/engine/types";

export const dynamic = "force-dynamic";

/** Create a story from { template, values } or from a full { spec }. */
export async function POST(request: Request) {
  const body = await request.json().catch(() => null);
  if (!body || typeof body !== "object") return NextResponse.json({ errors: ["Invalid JSON."] }, { status: 400 });
  const template = typeof body.template === "string" ? body.template.slice(0, 40) : "custom";
  const spec = body.spec ?? buildFromTemplate(template, body.values ?? {});
  const result = validateStory(spec);
  if (!result.ok) return NextResponse.json({ errors: result.errors }, { status: 400 });
  const [{ count }] = await db.select({ count: sql<number>`count(*)::int` }).from(stories);
  if (count >= 100) return NextResponse.json({ errors: ["Library is full (100). Delete a story first."] }, { status: 409 });
  const [row] = await db.insert(stories).values({ title: result.story.title, template, spec: result.story }).returning();
  return NextResponse.json(row, { status: 201 });
}
