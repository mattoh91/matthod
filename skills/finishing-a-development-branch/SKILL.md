---
name: finishing-a-development-branch
description: Use after a story spec or branch slice is implemented to verify, document, clean up, refresh state, and present integration options.
---

# Finishing A Development Branch

## Workflow

1. Run focused tests and affected spec acceptance checks.
2. Update spec acceptance flags and `completed` only when evidence passes.
3. Update story `ADR.md`, `contracts.json`, `ARCHI.md`, or `CONFIG.md` only when the work changed them.
4. Use `documentation`.
5. Use `cleanup`.
6. Rerun affected integration/e2e gates and `scripts/check-matt-matt-state.sh .` so the candidate diff is stable.
7. Use `requesting-code-review` for the mandatory pre-PR matrix: security, algorithms/data structures, analytics/data efficiency, and overengineering. Each lens needs evidence or a reasoned `not_applicable`.
8. Fix Critical and Important findings, rerun affected tests and review lenses, and repeat until no blocking findings remain.
9. Use `update-state`.
10. Commit coherent changes when requested or when the workflow requires it.
11. Only then present merge/PR/continue options.

Never claim the story or spec is complete from unit tests alone.
Never offer or create a PR while the pre-PR matrix is missing a lens, has unresolved Critical/Important findings, or is stale after material fixes.
