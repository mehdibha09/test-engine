import Studio from "@/components/Studio";
import { listMusic, listStories, seedIfEmpty } from "@/lib/studio";

export const dynamic = "force-dynamic";

export default async function HomePage() {
  await seedIfEmpty();
  const [rows, music] = await Promise.all([listStories(), listMusic()]);
  const initial = rows.map(({ id, title, template, spec }) => ({ id, title, template, spec }));
  return <Studio initial={initial} music={music} />;
}
