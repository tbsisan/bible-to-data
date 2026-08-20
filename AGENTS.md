# AGENTS.md

## What this repo is

Repo for a Bible text analysis project. Currently in planning stage, no source code, no build system, no tests, etc. All files are markdown docs, text, one JSON state file, and external data.

## Structure

- `brief.md` — canonical project overview (users, MVP, risks)
- `schema-v3.md` — current extraction schema (the main technical artifact)
- `HANDOFF.md` — full context for resuming work in a new session
- `state.json` — orchestration state (current stage, next action, verdict)
- `workshop_log.md` — append-only log of all passes/work done by ai-incubator sister project
- `external-data/` — raw Bible files (git-ignored), derived outputs, scripts placeholder

## Key facts

- **No code to build, test, lint, or format.** Do not look for package.json, Makefile, etc.
- Some tooling lives in a separate repo that can change files here: `~/Projects/ai-incubator/` (provides `scripts/run_pass.py`, prompt packages).
- Schema v3 is current. v4 field proposals exist in `what-to-extract-*.md` files (untracked).
- Next planned action: verify prompt package, then pilot extraction on Luke 10–15.
- Current stage: `prompt-package-refinement` (see `state.json`).
- The `external-data/raw-untracked/` and `external-data/derived-untracked/` directories are git-ignored.

## When working here

- Edit markdown docs directly — no build step needed.
- Keep `state.json` in sync if you advance the workflow stage.
- Append to `workshop_log.md` when completing significant passes.
- Prefer `HANDOFF.md` over scattered notes for full context on where things stand.
