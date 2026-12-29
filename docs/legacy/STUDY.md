> **Historical (previous engine).** Kept for reference; see `../../README.md` and `../PRODUCTION_GUIDE.md` for the current process.

# Study of the 5 reference Shorts

## What this study is based on (read first)

YouTube blocked video download from the build server (HTTP 429, "Sign in to confirm you're not a bot"),
with every yt-dlp player client tried. What **was** available: the public title and channel name, the
1080x1920 cover, and YouTube's auto-generated frames from inside each video (about 4 distinct moments per Short).

| Seen directly | Not verified |
|---|---|
| Art style, colour, framing, hook lettering, watermark, titles, covers | Duration, cut timing, how things move, music, sound effects, voice, descriptions, tags, view counts |

Anything about motion or audio below is **our design choice**, not a measurement of their videos.
To get the measured numbers, run this on your own computer:

```bash
python -m shorts study https://www.youtube.com/shorts/Sktw77x2T0s https://www.youtube.com/shorts/XMWLmYrZRSA \
  https://www.youtube.com/shorts/dElqN1jWfQ4 https://www.youtube.com/shorts/2tyr42rfzG0 \
  https://www.youtube.com/shorts/baMwZD7Tink --cookies-from-browser chrome
```
It writes cut times, average shot length, tempo, cuts-on-beat % and a contact sheet for each.

## Short by short (all by **VictoryPeak**, @VictoryPeakAnimate)

| Title | Opening image | Frames seen inside | What it teaches |
|---|---|---|---|
| There Was No Way Out | "WHOLE OR ALIVE?" painted on desert ground beside a huge crevice; a foot at the bottom edge | man trapped by a boulder in a red slot canyon; climber in orange raising his arm on snow | The hook is a **choice question** that is part of the landscape |
| One Miss Changes Nothing | back of a red **7** shirt under one spotlight | same player's face under top light; side close-up in stadium; bicycle kick | Hide the face first, then reveal, then the big action |
| One Ring and the Pain Stops | huge "WHY DOESN'T HE STOP?" with a tiny runner on the letters | ambulance pouring water on him; night scene with a bell under a lamp; shouting close-up with "STAY HARD" | Hook question + tiny hero; bell = visible temptation to quit |
| One Round Left | boxer mid-punch, crowd signs, coloured spotlights | young boxer in headgear; a child with a floating feather; an older man in a suit | Peak first, then flash back to childhood and the mentor |
| Never Give Up | big word **EVERYONE** over a sunset road with runners | raised arm close-up; exhausted on a cold street; pull-up bar with a record counter | A **number on screen** makes effort measurable |

## The visual system

- **Drawing:** semi-realistic 2D, dark ink lines, 2-3 tone cel shading.
- **Signature:** characters have a warm-white sticker outline with a soft glow, so they pop off the background.
- **Light:** one dominant source (sunset, spotlight, lamp), coloured rim light, dark vignette.
- **Colour:** one mood per scene (orange struggle, navy night, cold grey low point).
- **Framing:** vertical, subject centred, strong depth (road, canyon, spotlight leading the eye).
- **Text:** condensed heavy capitals, built *into* the world (painted on ground, filling the sky).
- **Atmosphere:** dust, rain, feathers, light cones.
- **Brand:** same watermark, centred, low-middle, on every frame.

## Titles and thumbnails

- 3 to 5 words, Title Case, no emoji, no hashtags in the visible title.
- A title states tension or a rule ("One Round Left"), and usually does not name the hero.
- The cover is a frame of the video. Frame 0 has to work as a thumbnail on its own.
- One search result for "One Round Left" showed hashtags `#MikeTyson #Boxing #Motivation #NeverGiveUp #Animation #discipline #sports`.

## How each finding is used in the engine

| Finding | Engine feature |
|---|---|
| Painted hook | `hook_ground` template + `text.painted_hook` (perspective warp, weathered paint) |
| Sticker outline | `assets.Sprite(outline=True)` |
| Living characters | `rig.warp` (puppet deformation), 4-pose run cycle, breathing, limps |
| Flashback to childhood / low point | `flashback`, `montage` |
| Number on screen | captions such as "250 METERS", "65,000 PEOPLE" |
| Mood per scene | `fx.grade` presets |
| Watermark | `channel.json` → every frame |
