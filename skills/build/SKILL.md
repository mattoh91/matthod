---
name: build
description: Use when the user asks to build, deliver, implement, or continue the next matt-matt story spec from .matt-matt/plans/story_*/specs/.
---

# Build

Use this as matt-matt's delivery entrypoint.

## Workflow

1. Run `scripts/check-matt-matt-state.sh .`; stop on missing, invalid, blocked, or stale contract state.
2. Read `.matt-matt/docs/PRD.md`, `.matt-matt/docs/ARCHI.md`, `.matt-matt/docs/CONFIG.md`, and story folders under `.matt-matt/plans/`.
3. Select the next spec with `completed: false` whose dependencies are complete.
4. The lead plans the execution order, identifies bounded tasks, and retains ownership of architecture, cross-cutting integration, risky side effects, and final verification.
5. Use `multi-agent-adapter` in its default `auto` mode: dispatch bounded tasks to the cheapest capable worker when supported, otherwise continue inline without asking the user to restate the delegation policy.
6. Provide each worker or inline task with model tier, role, goal, scope/out-of-scope, the full spec, verbatim PRD acceptance notes, story `ADR.md`, `contracts.json`, ordered instructions, success criteria, side-effect constraints, gate commands, and required return evidence.
7. Implement with TDD:
   - write focused failing tests
   - implement the smallest useful change
   - run focused tests
   - run the spec's acceptance checks

   - for a bug fix, use `matt-matt:systematic-debugging` to localize and `matt-matt:boundary-reproducer` to freeze one fast red-green loop; do not rerun broad suites inside each repair iteration
8. The lead inspects worker diffs, integrates the work, and independently reruns affected contract, integration, and acceptance gates.
9. Set each acceptance check `passes: true` only after it actually passes.
10. Set spec `completed: true` only after all acceptance checks pass.
11. Run `documentation`, then `cleanup`, then `update-state`.

## Stop Conditions

- Story state checker fails.
- `contracts.json` is missing or stale.
- A spec lacks executable acceptance checks.
- Consumed/provided contracts do not align.
- Required config or MCP setup is missing.
- A delegated task is ambiguous, cross-cutting, security-sensitive, or has destructive/migration/reingestion side effects that were not retained by the lead or explicitly approved.
