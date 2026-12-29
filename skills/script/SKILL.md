---
name: script
description: Turn research into beats: on-screen words, optional narration, claims with exact quotes.
---
# script

## When to use
After research.

## Inputs and outputs
- In: research.json.
- Out: script.json (title, subject, theme, mode, beats[kind, text, narration, claims, scene]).

## Method
1. Run `python -m engine script --project <slug>` (LLM if LLM_BASE_URL is set, otherwise an extractive draft you MUST rewrite).
2. Structure: hook, setup, pressure, fall, temptation to quit, decision, slam, montage, measurable number, climax, payoff that answers the hook.
3. Each factual line gets a claim whose quote is an exact substring of the source.
4. Read it aloud; cut every word the picture already says.

## Numbers (from study/STYLE_BIBLE.md)
- On screen: 1-3 words per line, max 3 lines.
- Narrated mode: max 14 words per scene, 60-90 words total.
- Music mode (reference style): 0 narrated words.
- Title: 3-6 words, Title Case, no name, no emoji.
- Duration 30-55 s; 10-15 beats.

## Good
- Hook: WHY DIDN'T HE STOP?
- Ending that echoes the hook: ...TO FINISH.

## Bad
- Hook: "Today I will tell you about a runner".
- A claim nobody can check: "He was in unbearable pain for 40 km".

## Common mistakes
- Narrating what is visible.
- Burying the question after second 3.
- Inventing dialogue.

## Checklist
- [ ] Hook readable on frame 0
- [ ] Every claim quoted
- [ ] Low point before climax
- [ ] Last line can loop into first
