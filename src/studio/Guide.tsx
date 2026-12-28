import avatar from '../../assets/brand/avatar.webp';

const card = 'rounded-2xl border border-white/10 bg-white/5 p-6';

const DNA: [string, string][] = [
  ['Canvas', 'Vertical 9:16, 1080×1920. One subject, centred, readable on a phone.'],
  ['Linework', 'Flat vector cartoon, thick dark outline, 2–3 step cel shading.'],
  ['Sticker edge', 'Thin cream or white rim around characters lifts them off the background.'],
  ['Depth', 'Separate background and character layers that move at different speeds.'],
  ['Atmosphere', 'Vignette, light cones, rain, dust, confetti. A frame is never flat.'],
  ['Type', 'Huge condensed hook, or small bold white caps with black outline near the top.'],
  ['Hook', 'First frame is a question or a claim: “WHOLE OR ALIVE?”, “GUESS WHO.”'],
  ['Story', 'Real person → struggle → refusal to quit → payoff → motto banner.'],
  ['Mystery format', 'Faceless mannequin plus facts (“262”, “228 LBS.”), then the illustrated reveal.'],
  ['Watermark', 'Handle in the lower quarter, above the Shorts interface.'],
];

export function StyleGuide() {
  return (
    <div className="space-y-6">
      <div className={card}>
        <h2 className="font-display text-3xl">Style DNA of your 6 references</h2>
        <p className="mt-2 text-sm text-slate-400">
          All six are by @VictoryPeakAnimate. YouTube blocked video downloads from the build server, so this comes from
          the public first-frame, 25%, 50% and 75% images. Motion, voice and exact cut timing were not observed.
        </p>
        <dl className="mt-5 grid gap-4 sm:grid-cols-2">
          {DNA.map(([k, v]) => (
            <div key={k} className="border-l-2 border-orange-500 pl-3">
              <dt className="text-sm font-bold text-amber-300">{k}</dt>
              <dd className="text-sm text-slate-300">{v}</dd>
            </div>
          ))}
        </dl>
      </div>
      <div className={card}>
        <h3 className="font-display text-2xl">Use the style, not their work</h3>
        <p className="mt-2 text-sm text-slate-300">
          Make your own characters, scripts and art. Don’t reuse their frames, watermark or exact episode titles.
        </p>
      </div>
    </div>
  );
}

const IDEAS = [
  ['Cliff Young', 'He Came In Farm Boots', 'Ready: rendered in this repo'],
  ['Terry Fox', 'One Leg. A Marathon A Day.', 'Perseverance'],
  ['Derek Redmond', 'His Father Jumped The Barrier', 'Olympic moment'],
  ['John Stephen Akhwari', 'He Finished Last. On Purpose?', 'Curiosity hook'],
  ['Wilma Rudolph', 'They Said She’d Never Walk', 'Comeback'],
  ['Joe Simpson', 'Left For Dead On The Mountain', 'Survival'],
];

export function ChannelKit() {
  return (
    <div className="space-y-6">
      <div className={`${card} flex flex-wrap items-center gap-5`}>
        <img src={avatar} alt="Relentless Ink avatar" className="h-28 w-28 rounded-full" />
        <div className="min-w-0">
          <h2 className="font-display text-4xl">
            RELENTLESS <span className="text-orange-500">INK</span>
          </h2>
          <p className="text-slate-300">@RelentlessInk · True stories of people who would not quit.</p>
          <p className="mt-1 text-xs text-slate-500">
            The handle returned “not found” when checked. Confirm inside YouTube. Backups: @TheUnbrokenInk, @TheLongShuffle,
            @InkAndGrit.
          </p>
        </div>
      </div>
      <div className={card}>
        <h3 className="font-display text-2xl">New channel, not the stickman one</h3>
        <p className="mt-2 text-sm text-slate-300">
          This is a different art style and audience. Mixing them confuses both subscribers and recommendations. Keep the
          stickman channel for stickman content.
        </p>
      </div>
      <div className={card}>
        <h3 className="font-display text-2xl">First episodes</h3>
        <ul className="mt-3 divide-y divide-white/10">
          {IDEAS.map(([who, title, note]) => (
            <li key={who} className="flex flex-wrap justify-between gap-2 py-2 text-sm">
              <span>
                <b>{title}</b> <span className="text-slate-400">· {who}</span>
              </span>
              <span className="text-amber-300">{note}</span>
            </li>
          ))}
        </ul>
        <p className="mt-3 text-xs text-slate-500">Fact-check each story before scripting.</p>
      </div>
    </div>
  );
}
