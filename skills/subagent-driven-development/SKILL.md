---
name: subagent-driven-development
description: Compatibility entrypoint for implementing matt-matt story specs with workers or inline fallback.
---

# Subagent-Driven Development

This skill now executes story specs from `.matt-matt/plans/story_*/specs/`.

## Workflow

1. Run `scripts/check-matt-matt-state.sh .`.
2. Read the PRD, architecture, config, story `ADR.md`, `contracts.json`, and specs.
3. Select incomplete specs whose dependencies are complete.
4. The lead plans and decomposes the work, then uses `multi-agent-adapter` in default `auto` mode for all worker dispatch decisions; the user does not need to request cheaper capable workers explicitly.
5. Dispatch in parallel only when specs have non-overlapping files and contracts.
6. Give each worker a self-contained task packet with:
   - spec markdown and frontmatter, passed whole (never a summary — see
     `multi-agent-adapter` → Packet Fidelity)
   - the PRD story row the spec implements, verbatim
   - relevant contract schemas
   - allowed/out-of-scope files
   - selected model tier, role, goal, and ordered instructions
   - success criteria quoted verbatim and the evidence required for each
   - migrations, reingestion, external writes, cleanup, and other side-effect constraints
   - TDD expectations
   - acceptance checks and gate commands
   - required return evidence: changed files, commands/results, unresolved risks, and follow-ups
7. Parent session inspects the diff rather than trusting the worker report, runs integration gates, and updates spec frontmatter only when verified. The final review compares the work against the spec and PRD story text, not against the packet.
8. Run documentation, cleanup, and state refresh.

## Completion Rule

`completed: true` means every acceptance check in that spec has `passes: true` and the verification evidence was produced in the current work.
