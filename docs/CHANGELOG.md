# Changelog

Newest first. Derived from the Git history; commit hashes are in `git log`.

## Story shots and "She Needed To Win" (branch `idea`)
- Removed the stick-puppet modules and the "Under the Ice" Short that had been pushed to `idea` by mistake.
- Added illustrated characters (`engine/cast.py`), parallax sets (`engine/sets.py`), a synthesized score (`engine/score.py`),
  the `shot` template, `whip`/`zoom` transitions and seven effects. See `docs/STORY_SHOTS.md`.

## Repository cleanup (single-branch `main`)
- Merged Stage A (`production-engine`) into `main` with a standard merge commit; no engine code changed.
- Reduced the repository to one branch, `main`. Recovery tags: `backup-before-main-cleanup-main`, `backup-before-main-cleanup-production-engine`.
- Moved previous-engine and superseded notes to `docs/legacy/` (`LEGACY_README`, `STUDY`, `TEMPLATE`, `TOOLS`, `CHECKPOINT`).
- Moved per-video reference measurements to `study/references/` (`study/shots.py` writes there).
- Added `docs/PRODUCTION_GUIDE.md` and `docs/REPOSITORY_STRUCTURE.md`; updated `README.md` and `AGENTS.md`.

## Stage A (2026-12-29)
- Baseline verification, technical audit, architecture proposal (not implemented), channel strategy with the verified `@TheyGotBackUps` identity, roadmap.
- Reference-study analyses in `study/` and three proof-of-concept frames in `docs/samples/`.

## Engine and samples (2026-12-29)
- Study of the five reference Shorts and the style bible.
- Topic-to-Short pipeline: Skia scenes, beat-synced montage, voice, captions, QC.
- Three rendered sample Shorts with scripts, sources, art and voices.
- Skills, agent guide, channel strategy, tools and licences.

## Previous engine (2026-12-28)
- Python shorts engine with illustrated rigged animation, Derek Redmond sample, YouTube package.
- Rebrand to THEY GOT BACK UP; YouTube and Facebook launch package; render out-of-memory fix.
- Story-driven music edit per scene; soundtrack-only export.
- Earlier "Never Erased" and "Relentless Ink" prototypes (merged into `main`).
