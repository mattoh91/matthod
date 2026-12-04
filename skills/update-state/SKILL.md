---
name: update-state
description: Use to refresh matt-matt memory and preamble from PRD, story specs, contracts, git status, and state validation.
---

# Update State

Run `hooks/update-state` or `hooks/update-state --hook`.

State refresh reads:

- `.matt-matt/docs/PRD.md`
- `.matt-matt/docs/ARCHI.md`
- `.matt-matt/docs/CONFIG.md`
- `.matt-matt/plans/story_*/ADR.md`
- `.matt-matt/plans/story_*/contracts.json`
- `.matt-matt/plans/story_*/specs/spec_*.md`
- git status and recent commits

State refresh writes:

- `~/.matt-matt/memory/<project-slug>/STATE_AUDIT.md`
- `~/.matt-matt/memory/<project-slug>/PREAMBLE.md`
- `~/.matt-matt/memory/<project-slug>/SESSIONS/<date>.md`
- `~/.matt-matt/memory/<project-slug>/CANDIDATES.jsonl` when stale-state or closeout issues are detected

When `docs/ppt/.drift.json` exists, run `node scripts/deck/drift.mjs check .matt-matt/docs/ARCHI.md docs/ppt/.drift.json` and report a stale slide-deck diagram as a closeout issue (regenerate with `/deck`).

Run `documentation` and `cleanup` before state refresh when ending a session. Run `memory-review` before promoting any candidate into durable memory, skills, docs, or tests.
