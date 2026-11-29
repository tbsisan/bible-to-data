# AGENTS.md

## What this repo is

Repo for a Bible text analysis project. A local Gospel explorer now accompanies
the planning documents and extraction experiments. See HANDOFF.md for current
status and gospel-explorer-decisions.md for resumable decisions.

## Structure

- `brief.md` — canonical project overview (users, MVP, risks)
- `schema-v3.md` — current extraction schema (the main technical artifact)
- `HANDOFF.md` — full context for resuming work in a new session
- `state.json` — orchestration state (current stage, next action, verdict)
- `workshop_log.md` — append-only log of all passes/work done by ai-incubator sister project
- `external-data/` — raw Bible files, derived outputs, extraction/server/check scripts
- `gospel-explorer/` — static HTML/CSS/JS explorer, local D3 and published dataset
- `gospel-explorer-decisions.md` — important implementation decisions and outcomes

## Key facts

- **No framework build system.** Serve the static app with
  `python3 external-data/scripts/serve_gospel_explorer.py --port 8766`.
  Verify published data offline with
  `python3 external-data/scripts/check_gospel_explorer.py`.
- Some tooling lives in a separate repo that can change files here: `~/Projects/ai-incubator/` (provides `scripts/run_pass.py`, prompt packages).
- Schema v3 is current. v4 field proposals exist in `what-to-extract-*.md` files (untracked).
- The user prioritized a working Gospel treemap over further planning.
- The v2 explorer uses `gospel-coding/` and `gospel_coding.py build`, not the
  legacy OpenRouter pipeline. Teachings have broad-family drilldown, no caps;
  conduct is the default and virtues/vices are a separate dimension.
- V2 coding is direct assistant work. Do not resume OpenRouter extraction or
  delegate Bible analysis without new user authorization. See
  `gospel-coding/REVIEW.md` for interpretive and parallel-key limitations.
- Current workflow stage and next action are authoritative in `state.json`.
- The reader taxonomy (2026-11-26) is live: one counted home per teaching,
  plus explicit “See also” routes that never enter totals, rankings or CSV.
  Definitions, decisions and verification: `taxonomy/reader-release.md`.
  Codebook `[T world ...]` sections are the leaf categories;
  `gospel-coding/teaching-hierarchy.json` groups them into 9 conduct families
  (Love & compassion has four subcategories). Reader evidence changes are in
  `gospel-coding/taxonomy-reader-2026-11-26.json`; v3 is separately archived.
  After changes run `check_gospel_taxonomy.py`, `preview_reader_map.py --check`, and
  `check_gospel_hierarchy.py`; regrouping alone must not change teaching counts.
- Count named independent teachings individually, not hidden under bundles.
  Generic commands must not imply unmentioned teachings. Preserve conditions.
- User counting decision (2026-11-17): divorce/remarriage applications stay
  separate from adultery, with original statements intact. See
  `gospel-coding/unbundling-2026-11-17.json` and run
  `python3 external-data/scripts/check_gospel_unbundling.py` after rebuilding.
- The `external-data/raw-untracked/` and `external-data/derived-untracked/` directories are git-ignored.

## When working here

- Edit markdown docs directly — no build step needed.
- Keep `state.json` in sync if you advance the workflow stage.
- Append to `workshop_log.md` when completing significant passes.
- Prefer `HANDOFF.md` over scattered notes for full context on where things stand.
