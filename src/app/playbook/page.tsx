export const metadata = { title: "Playbook — Never Erased" };

// Numbers captured with yt-dlp during the study (see docs/STUDY.md).
const STUDY = [
  ["Never Give Up", "VictoryPeak", "2.56M", "55s", "Giant words: EVERYONE STOPS"],
  ["One Ring and the Pain Stops", "VictoryPeak", "700K", "60s", "Giant question: WHY DOESN'T HE STOP?"],
  ["They Called Him Weak…", "Your channel", "696K", "28s", "Judgement: THEY CALLED HIM WEAK."],
  ["Who's Inside You?", "VictoryPeak", "428K", "51s", "GUESS WHO. (stickman → person)"],
  ["One Round Left", "VictoryPeak", "406K", "55s", "Mid-fight action, no text"],
  ["There Was No Way Out", "VictoryPeak", "155K", "60s", "Written in the world: WHOLE OR ALIVE?"],
  ["One Miss Changes Nothing", "VictoryPeak", "7K", "39s", "Slow, dark, no text"],
];

const BEATS = [
  ["0–2.5s", "Hook", "A judgement or question, fully readable on frame 0, over motion."],
  ["2.5–9s", "Hidden cost", "Show the burden as an object. Label it."],
  ["9–15s", "Escalation", "Worse weather, closer camera, a number that climbs."],
  ["15–19s", "Break", "Fall. Music drops out. Heartbeat. The quit option."],
  ["19–23s", "Turn", "Rise. Cracks fill with gold. Music returns."],
  ["23–29s", "Payoff + question", "One line to keep, then a question that earns a comment."],
];

export default function Playbook() {
  return (
    <div className="mx-auto max-w-4xl space-y-8 py-4">
      <section>
        <h1 className="font-display text-4xl uppercase">The playbook</h1>
        <p className="mt-2 text-neutral-400">
          Verdict: publish on your existing channel, <b className="text-white">NEVER ERASED</b> (@Mehdi_bha009). It already has about 398 subscribers
          and a short near 700K views. A new channel would throw that away.
        </p>
      </section>
      <section>
        <h2 className="mb-3 font-display text-2xl uppercase text-orange-400">What was studied</h2>
        <div className="overflow-x-auto rounded-2xl border border-neutral-800">
          <table className="w-full text-left text-sm">
            <thead className="bg-neutral-900 text-neutral-400">
              <tr>{["Short", "Channel", "Views", "Length", "Opening"].map((h) => <th key={h} className="px-3 py-2">{h}</th>)}</tr>
            </thead>
            <tbody>
              {STUDY.map((row) => (
                <tr key={row[0]} className="border-t border-neutral-800">
                  {row.map((cell, i) => <td key={i} className="px-3 py-2">{cell}</td>)}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="mt-2 text-xs text-neutral-500">Small sample, different upload dates: treat patterns as hypotheses to test, not laws.</p>
      </section>
      <section>
        <h2 className="mb-3 font-display text-2xl uppercase text-orange-400">The 29-second structure</h2>
        <ol className="space-y-2">
          {BEATS.map(([time, name, what]) => (
            <li key={name} className="grid gap-1 rounded-xl border border-neutral-800 bg-neutral-900/70 p-4 sm:grid-cols-[90px_170px_1fr]">
              <span className="font-mono text-sm text-neutral-500">{time}</span>
              <b>{name}</b>
              <span className="text-neutral-400">{what}</span>
            </li>
          ))}
        </ol>
      </section>
      <section className="rounded-2xl border border-orange-900 bg-orange-950/30 p-5">
        <h2 className="font-display text-xl uppercase">Before you upload</h2>
        <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-neutral-300">
          <li>Use the engine soundtrack or YouTube’s Audio Library. The tracks in your Drive can be claimed unless you hold a licence, and YouTube lists speed-only edits of songs as reused content.</li>
          <li>Change the story every time. Mass-produced near-copies risk YouTube’s inauthentic-content monetisation rules.</li>
          <li>Post 3–4 per week, one template at a time, and compare “viewed vs swiped away” in Studio.</li>
        </ul>
      </section>
    </div>
  );
}
