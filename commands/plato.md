---
description: "Research and design a matt-matt story"
---

Use `matt-matt:research-enrichment`, `matt-matt:solution-architect`, `matt-matt:story-planner`, and `matt-matt:contract-designer` for research-driven design. Record current evidence, selected/rejected options, security notes, ADR decisions, specs, contracts, and then run `scripts/check-matt-matt-state.sh .` before asking for implementation approval.

When `MATT_MATT_RESEARCH_BRAIN` is configured (see `.matt-matt/docs/CONFIG.md`), `matt-matt:research-enrichment` queries that qmd-indexed brain **before** web search and cites hits with their note provenance; it falls through to web-first research when the brain is unset or unavailable.
