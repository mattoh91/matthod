---
name: writing-plans
description: Compatibility skill; use story-planner to create story-local ADR.md, specs, and contracts under .matt-matt/plans/.
---

# Writing Plans

This skill no longer writes a global implementation plan. Use `story-planner`.

Required flow:

1. Read `.matt-matt/docs/PRD.md`.
2. Create or update the story `ADR.md`.
3. Draft `specs/spec_<nnn>_<slug>.md` files.
4. Use `contract-designer`.
5. Run `scripts/check-matt-matt-state.sh .`.
