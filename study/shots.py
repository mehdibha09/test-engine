"""Builds study/references/<video_id>.md: observed shot descriptions (from the extracted frames) plus measured audio per window.
Usage: python study/shots.py /path/to/analysis_dir   (the folder written by study/analyze.py and study/asr.py)"""
import json
import sys
from pathlib import Path

import numpy as np

AN = Path(sys.argv[1]); OUT = Path(__file__).parent / "references"

V = {}
V["Sktw77x2T0s"] = dict(shots=[
 (0,1.23,"Desert seen from above, black crevice, hiker's boots at the bottom edge","Camera tilts down/pushes toward the ground","WHOLE OR ALIVE? painted on the sand"),
 (1.23,2.47,"Ground cracks through the lettering; hands fly up","White flash on each beat, debris, crack grows","same, broken apart"),
 (2.47,4.9,"Red slot canyon from above; climber falls with a boulder","Fall into depth, rock chips, flashes every 0.6 s","-"),
 (4.9,12.2,"POV of hands/legs wedged by the boulder; face close-up over the rock","Alternates POV and front view on the beat; small push-ins","-"),
 (12.2,14.65,"Black, then a blurred eye-shaped opening","Eye-blink transition (lids open, refocus)","-"),
 (14.65,20.5,"Arm straining at the boulder, side view pushing, POV of boots, he looks up","One action per shot, slow push","-"),
 (20.5,25.5,"Camera rockets straight up out of the canyon to a sky at dusk then night","Continuous zoom-out over ~5 s","NOBODY KNEW / HE WAS HERE in the sky"),
 (25.5,30.07,"Night: backpack contents laid on the rock; rope and carabiner","Torch-light vignette, items appear","-"),
 (30.07,35.4,"Knife chips the boulder; blade snaps; empty bottle","Impact stars, shake","-"),
 (35.5,40.0,"Black, then purple low point: knife, eyes reflected in the blade","Fade from black, slow push","-"),
 (40.0,42.6,"Black silhouette shoving the boulder on flashing orange/cream/red","Silhouette strobe, background flips about every 0.3-0.6 s, white lightning crack","-"),
 (42.6,46.45,"Huge boot steps down; he walks out of the canyon with a bandaged arm","Stomp with dust, flashes on beats","-"),
 (46.45,50.1,"Canyon vista, abseil, desert walk, hand reaching to the sun","Wide shots, radial blur, blink to black","-"),
 (50.1,55.0,"POV: helicopter and rescuer, then helicopter leaves over the canyon","Rotated POV, zoom-out","-"),
 (55.0,57.4,"Ice axes on a snow wall (years later)","Two axe hits on beats","-"),
 (57.4,59.9,"Climber raises axes; mountain seen from afar","Pull back; letters fill in line by line","YOU ARE / THE WAY / OUT.")],
 hook="0-1 s: a two-option question painted on the ground beside a lethal crevice, boots in POV. By 3 s the ground has broken and he is falling: the question is made physical before the viewer can swipe.",
 script="Question, accident, trapped, isolation card, failed tries, low point, decision (silhouette montage), escape, rescue, years-later summit, second-person payoff. No narration; two text cards and the hook carry the words. Ends on a new image, not a loop.")
V["XMWLmYrZRSA"] = dict(shots=[
 (0,0.95,"Back of red shirt number 7 under one spotlight","Slow push","-"),
 (0.95,1.55,"Fist closing beside shorts","Insert, hand clenches","-"),
 (1.55,4.0,"Face lit from above, eyes open","Push-in, brows drop","-"),
 (4.0,9.5,"Walk out of the tunnel into stadium light; arch reveal","Follow shot, then pull back","-"),
 (9.5,13.0,"Boots and ball; rival silhouettes; crowd arms","Crash pans, dark wipes","-"),
 (13.0,16.85,"Hand with a drink, bubbles, extreme eye close-up, run-up","Match-zoom through the glass into the eye","-"),
 (16.85,21.07,"Dribble past sliding defenders; red/white speed-line impact frame; top-down view","Impact frame 19.27, motion blur","-"),
 (21.07,24.07,"More dribbling against navy stadium","Tracking","-"),
 (24.07,26.47,"Giant words behind the player, tiled outline copies, torn-paper rip","One word group per 0.6 s","GREATEST / OF ALL / TIME"),
 (26.47,29.0,"Speed-line silhouette kick, ball flies to the goal","Ball grows toward camera","-"),
 (29.0,32.7,"Looks up; ball in flight; crowd","Ball-follow camera","-"),
 (32.7,36.45,"Bicycle kick in stages; impact frame","Slow build then speed-line hit at 36.07","-"),
 (36.45,38.5,"Net ripples; lands; celebration pose on impact frame then stadium","Flash, pose","-")],
 hook="0-1 s: hide the face (back of the shirt, one light). By 3 s the face is revealed staring into camera. Curiosity comes from withholding.",
 script="No narration. A Portuguese funk vocal in the music track is the only speech-like audio. Structure: ritual, entrance, opposition, rising skill, GOAT title slam, miss, bigger attempt, goal. Ends on a celebration (no loop).")
V["dElqN1jWfQ4"] = dict(shots=[
 (0,2.45,"Road from above, tiny runner on giant letters; camera tilts to horizon","Text warps into perspective as camera tilts","WHY DOESN'T HE STOP?"),
 (2.45,5.2,"Giant running shoes, then side-view run past desert","Low angle, dust puffs","-"),
 (5.2,8.85,"Support van pours water on him; steam cloud wipes the frame","Cloud used as transition","-"),
 (8.85,12.8,"Aerial road; POV hands, sun flare grows","Drone pull, heat blur","-"),
 (12.8,19.0,"Blink to black; he is on the ground, POV of his hands","Eye-blink, double vision","-"),
 (19.0,24.5,"Night flashback: man at a brass bell, boats on shoulders","Parallax water, light cone; wave wipes the frame","-"),
 (24.5,33.0,"Blinks; hands taping a broken ankle","Iris/eye transitions","-"),
 (33.5,40.0,"Rain, a brass bell with a sign; his hand reaches for it","Slow 6 s push-in on the bell","RING TO QUIT"),
 (40.0,46.45,"Fist instead of bell; rocks shatter; he stands, runs; day turns to night","Impact, silhouettes, time-lapse sky","-"),
 (46.45,52.55,"Same run cycle through forest, storm, lightning, mountain road","Background swaps on the beat while the runner holds position","-"),
 (52.55,58.0,"Finish line with tape toward camera; breaks it","Approach, flash, tape tears","STAY HARD on the tape; NEVER STOP"),
 (58.0,59.9,"Back to the road of the first frame","Seamless loop (first/last frame pixel diff 5.6/255)","WHY DOESN'T HE STOP?")],
 hook="0-1 s: a huge question with the hero tiny on top of the letters. By 3 s the camera has tilted to the horizon and cut to giant shoes hitting the road.",
 script="No narration. Question, grind, collapse, memory of quitting temptation, injury, bell dilemma, decision, montage, finish, loop back to the question so the replay reads as the answer.")
V["2tyr42rfzG0"] = dict(shots=[
 (0,2.45,"Boxer mid-fight, crowd signs, coloured spot beams; gloves fly at camera","Push/pull with punches","crowd banners only"),
 (2.45,9.75,"Glove wipes the frame into childhood: boy with a pigeon, bully, birds scatter","Glove-wipe match cut; slow push","-"),
 (9.75,12.8,"Old trainer behind the young man shadow-boxing","Push-in to face","-"),
 (12.8,20.0,"Sparring as a child, headgear; shadow of the bully looms","Light dims as fear rises","-"),
 (20.0,28.0,"Memory flash between red gloves; corner of the gym","Glove-curtain transitions, long pull-out","-"),
 (28.0,30.6,"Black, a vertical slit of light opens on opponent then bully","Eye-shaped reveal","-"),
 (30.6,41.0,"Gym sparring, he fights back","Low angles, dodge and counter","-"),
 (41.0,44.7,"A light wipe turns the gym into the pro arena mid-punch","Time-skip morph wipe","-"),
 (44.7,50.6,"Knockout, referee count","Glove wipe, flash","-"),
 (50.6,52.3,"Crowd standing, empty chair","Flash in","-"),
 (52.3,54.9,"White-out, then the old trainer smiling; fade to black","Slow push, fade","-")],
 hook="0-1 s: peak action first (mid-punch, gloves at lens). By 3 s a glove swallows the frame and lands in childhood: how did he get here.",
 script="No narration, no title cards. Peak, flashback, mentor, fear, breakthrough, champion, empty chair (mentor gone), memory. Emotion carried by images; payoff is quiet.")
V["baMwZD7Tink"] = dict(shots=[
 (0,2.5,"Sunset road, walkers stand still, he keeps coming; giant word behind","Push; he walks into lens until his shoe fills frame","EVERYONE / STOPS"),
 (2.5,4.82,"Bright school gym, he hangs on a bar","Fade to dark","-"),
 (4.82,12.2,"Record gym with LED counter from 0","Smoke puffs, counter runs, stripe wipes","RECORD 4,020 / counter"),
 (12.2,15.3,"He drops to one hand; face close-up","Push-in","-"),
 (15.3,22.5,"Flashbacks: boat carry in surf, raw hand on bar, underwater test","Flashes between memory and hand","-"),
 (22.5,28.3,"Heavy man quitting a run on a cold street; hand slipping","Dark to flash","-"),
 (28.3,35.3,"Silhouette in a kitchen watching TV; turns to profile; black","Long push-in, fade to black, music gap","-"),
 (35.3,37.8,"Hand grips the bar one finger at a time","One word per beat: 35.35, 35.95, 36.57 (0.6 s apart)","NEVER / GIVE / UP"),
 (37.8,47.5,"Counter climbs 3,987 to 4,030, record passed","Alternating wide, face, counter insert","3,987 ... 4,030"),
 (47.5,50.0,"Lets go, collapses to the floor","Held shot","-"),
 (50.0,54.9,"Walks toward the counter; board changes","Push-in, blink to black","STAY HARD on the LED board")],
 hook="0-1 s: EVERYONE (then STOPS) behind a lone walker while everyone else stands. By 3 s cut to the failed version of him on a bar.",
 script="No narration. Claim, record attempt, struggle, flashbacks to failures, low point, three-word rule, number beats the record, quiet aftermath.")

def clock(t): return f"{int(t)//60}:{t%60:05.2f}"

for vid, d in V.items():
    m = json.loads((AN / vid / "m.json").read_text())
    info = json.loads((AN / vid / "info.json").read_text())
    asr = json.loads((AN / vid / "asr.json").read_text())
    db = m["db_half"]
    rows = []
    for a, b, visual, anim, text in d["shots"]:
        lv = db[int(a * 2):max(int(a * 2) + 1, int(b * 2))]
        hits = [t for t in m["strong_onsets"] if a <= t < b]
        sil = [f"silence {x}-{y}" for x, y in m["silences"] if x < b and y > a]
        snd = f"{np.mean(lv):.0f} dBFS RMS" + (f"; hits {', '.join(str(h) for h in hits[:6])}{'...' if len(hits) > 6 else ''}" if hits else "") + ("; " + ", ".join(sil) if sil else "")
        rows.append(f"| {clock(a)}-{clock(b)} | {visual} | {anim} | {text} | none | {snd} |")
    cuts = np.diff([0] + m["cuts"] + [m["duration"]])
    md = f"""# {info['title']} ({vid})

https://www.youtube.com/shorts/{vid} by {info['uploader']} ({info['uploader_id']}, {info['channel_follower_count']:,} subscribers at download)

## Measured
| item | value |
|---|---|
| file | 1080x1920, {m['fps']:.0f} fps, H.264 + AAC 44.1 kHz stereo |
| duration | {m['duration']:.2f} s |
| detected changes (PySceneDetect adaptive; includes flash pulses) | {len(m['cuts'])}; segment median {np.median(cuts):.2f} s, mean {cuts.mean():.2f} s, max {cuts.max():.2f} s |
| frames that move (mean abs diff > 0.6/255) | {np.mean(np.array(m['diffs']) > .6):.0%} |
| loudness | {m['lufs']:.1f} LUFS integrated, true peak {m['true_peak']:+.1f} dBTP, LRA {m['lra']} LU |
| music tempo (librosa estimate) | {m['tempo']:.1f} BPM; {m['cuts_on_beat']:.0%} of changes within 80 ms of a detected beat |
| views / likes / comments | {info['view_count']:,} / {info['like_count']:,} / {info['comment_count']} (upload date {info['upload_date']}) |

## Packaging
- Title: **{info['title']}** (no hashtags in the title, {len(info['tags'] or [])} tags)
- Description: {info['description']!r}
- First frame: {d['shots'][0][2]}. On-screen: {d['shots'][0][4]}

## Shot by shot
| time | visual | animation | on-screen text | narration | sound (measured) |
|---|---|---|---|---|---|
""" + "\n".join(rows) + f"""

Sound notes: "hits" are onsets above the 97th percentile of onset strength. They mix drum hits and sound effects;
a finished stereo mix cannot be split reliably, so individual effect names are **estimates**.

## Speech and subtitles
faster-whisper `small`, detected language `{asr['lang']}`. Voice-activity detection (Silero) and listening to the transcript:
{'the only words are sung Portuguese funk lyrics inside the music, not a narrator.' if vid=='XMWLmYrZRSA' else 'no speech. Whisper output is noise hallucination (e.g. "Dramatic music"); YouTube auto-subtitles show only [music].'}

## Hook
{d['hook']}

## Script
{d['script']} Words per minute of narration: 0 (none).
"""
    (OUT / f"{vid}.md").write_text(md)
    print("wrote", vid)
