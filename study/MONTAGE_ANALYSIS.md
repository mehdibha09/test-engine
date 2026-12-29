# Montage & Editing Analysis (Stage A)

## 1. Why Baseline Montage Feels Mechanical
- `engine/render.py:29-48` (`timeline()`) forces **every scene duration to integer multiples of `spb` (seconds per beat)**.
- `engine/templates.py:181` sets `jumps=2` by default on `hero()`, causing predictable white-flash zoom snaps every 2 beats regardless of narrative tension.
- Transitions in `engine/gfx.py` are limited to full-screen overlays (`flash`, `blink`, `black`) rather than **action-motivated graphic wipes** seen in the references (`2tyr42rfzG0` boxing glove wipe into childhood; `dElqN1jWfQ4` steam-cloud & ocean-wave wipes; `XMWLmYrZRSA` match-zoom through glass into eye).

## 2. Stage B Montage Toolkit Requirements
1. **Free-time + beat-snap hybrid timeline:** AI director specifies exact timestamps (`start_s`, `duration_s`, or optional `snap_to_beat: true`) — allowing 0.25s rapid action cuts, 5s atmospheric holds with inner motion, and narrative pauses/silence before impact.
2. **Audio J-cuts & L-cuts:** Audio/SFX/voice beds can lead or trail visual cuts independently.
3. **Graphic Matte / Foreground Wipe Transitions:** Support foreground sprite wipes (moving object crossing lens), iris/eye-slit reveals, match-cuts (aligning focal coordinates between outgoing/incoming shots), and light-morph flashes.
