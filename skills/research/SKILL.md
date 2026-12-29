---
name: research
description: Collect checkable source text for a true-story topic before anything is written.
---
# research

## When to use
Starting any new video.

## Inputs and outputs
- In: a topic (person or event).
- Out: projects/<slug>/research.json (title, url, licence, date, full text).

## Method
1. `python -m engine research --topic "Junko Tabei"`
2. Read the article; open its cited references for every number you plan to show.
3. Add extra sources to research.json with a new id (s2, s3) and their text.
4. Reject topics without a clear fall, choice and result.

## Numbers (from study/STYLE_BIBLE.md)
- At least 1 source, ideally 2 independent ones for numbers.
- 3 facts that can be shown as a number or an object (time, height, count, brace, bell).

## Good
- "Akhwari finished in 3:25:27" with the sentence in the source.

## Bad
- A quote remembered from a poster with no source.

## Common mistakes
- Trusting one wiki number without checking it.
- Choosing a living person for a story about something private.

## Checklist
- [ ] Source saved
- [ ] Every planned number found in a source
- [ ] Topic differs in sport/setting from the last two videos
