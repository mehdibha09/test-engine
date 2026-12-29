---
name: storyboard
description: Map script beats to scene templates with beat-exact timing in short.json.
---
# storyboard

## When to use
After the script; also whenever you want to change timing, art, text or sound without touching facts.

## Inputs and outputs
- In: script.json.
- Out: short.json, validated against schema/short.schema.json.

## Method
1. `python -m engine storyboard --project <slug>` (add --force to regenerate; this discards hand edits to short.json).
2. Put lasting art direction in each beat's `scene` object in script.json.
3. Mark exactly one scene `music: drop` (the climax).
4. `make stills P=<slug>` and look at every scene before rendering.

## Numbers (from study/STYLE_BIBLE.md)
- beats per scene: slam 3-6, impact 3-4, normal 5-7, finale up to 9 (1 beat is about 0.6 s at 100 BPM).
- Never two same templates in a row unless the art changes.
- Templates: painted_hook, hero, closeup, word_slam, impact, strobe, counter, sign, tape_finish, blackout.

## Good
- hook, hero, closeup, impact, blackout, hero, word_slam, counter, hero.

## Bad
- Eight `hero` scenes with a different title each (templated, fails policy and attention).

## Common mistakes
- Regenerating short.json and losing edits.
- Forgetting the blackout or blink before the climax.

## Checklist
- [ ] Schema passes
- [ ] One drop scene
- [ ] Stills reviewed
- [ ] Theme differs from previous video
