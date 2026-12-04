---
name: preamble
description: Use when starting or resuming work to generate bounded context from matt-matt state, approved memory, and Git provenance.
---

# Preamble

Use when hooks are unavailable or when manually resuming.

1. Use `context-search` with a resume query covering current/incomplete work, dependencies/contracts, architecture, memory/failures, and recent changes.
2. Read full files only for returned `.matt-matt` artifacts or source paths relevant to the user task. Verify worktree freshness before editing.
3. Run `<matt-matt-plugin-root>/scripts/check-matt-matt-state.sh .`, inspect recent commits and Git status, then summarize project mode, current stories, incomplete specs, stale contracts or blockers, and the next command.
4. If Node or retrieval is unavailable, use this deterministic fallback: `.matt-matt/docs/PRD.md`, `.matt-matt/docs/ARCHI.md`, `.matt-matt/docs/CONFIG.md`, active `.matt-matt/plans/` story files, approved `MEMORY.md`/`FAILURES.md`, Git status, and recent commits.

Do not treat the retrieval excerpt as authority. Do not mutate files unless the user explicitly asks.
