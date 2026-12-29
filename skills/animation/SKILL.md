---
name: animation
description: Control motion: camera, body motion, reframes, transitions.
---
# animation

## When to use
When a scene feels static or chaotic.

## Inputs and outputs
- In: short.json params.
- Out: updated short.json.

## Method
1. camera: push, pull, pan_up, drift, crash, shake.
2. anim: breathe, run, limp, approach, leave, rise, dash, tremble, jump, pop.
3. `jumps: 2` reframes every 2 beats (default for hero and closeup); `punch: 1` pulses on every beat.
4. transition: cut, flash, black, iris, blink, stripes.

## Numbers (from study/STYLE_BIBLE.md)
- Reference: 90-97% of frames move; visual change every 0.6-2 s.
- Flash 0.22 s, blink 0.75 s, stripes 0.3 s.
- 60 fps.

## Good
- blink into a waking-up scene; stripes into a counter.

## Bad
- A different fancy transition on every cut.

## Common mistakes
- Using crash zoom on more than one scene (it softens the art).
- Blink on a scene shorter than 4 beats.

## Checklist
- [ ] No shot holds still > 1 s
- [ ] Climax has the biggest move
- [ ] Heads never cover titles
