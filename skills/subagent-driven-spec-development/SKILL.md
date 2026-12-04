---
name: subagent-driven-spec-development
description: Use when implementing matt-matt story specs with subagents, contracts, TDD, and acceptance-check verification.
---

# Subagent-Driven Spec Development

Implement specs from `.matt-matt/plans/story_*/specs/`.

## Workflow

1. Run `scripts/check-matt-matt-state.sh .`.
2. Read PRD, architecture, config, story ADR, contracts, and specs.
3. Select incomplete specs with complete dependencies.
4. The lead plans the execution order and uses `multi-agent-adapter` in default `auto` mode to delegate bounded tasks to the cheapest capable workers; retain ambiguous, cross-cutting, security-sensitive, migration/reingestion, and final integration work with the lead.
5. Dispatch parallel workers only for specs listed in compatible contract parallel groups and with non-overlapping file scopes.
6. Give each worker the complete task packet: model tier, role, goal, full spec and PRD acceptance notes, ADR/contracts, scope, ordered instructions, success criteria, side effects, gates, and return evidence.
7. Require each worker to use TDD and run acceptance checks.
8. Parent session inspects diffs and independently validates contracts and integration.
9. Update acceptance checks and `completed` flags only after evidence passes.
10. Run documentation, cleanup, and update-state.
