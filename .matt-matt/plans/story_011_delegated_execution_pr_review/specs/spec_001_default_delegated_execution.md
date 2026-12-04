---
story_id: story_011
spec_id: spec_001
title: Default lead-planned delegated execution
completed: true
depends_on: []
contracts:
  provides:
    - matt-matt.orchestration.task_packet
  consumes: []
acceptance_checks:
  - id: check_001
    category: functional
    description: Build defaults to lead-owned planning and integration with bounded work delegated to cheaper capable workers.
    steps:
      - "Step 1: Inspect build, Aristotle, subagent-development, and multi-agent-adapter guidance."
      - "Step 2: Verify the lead owns decomposition, packet assembly, integration, and final evidence."
      - "Step 3: Verify auto mode delegates bounded work to the cheapest capable worker and falls back inline without repeated user prompting."
    passes: true
  - id: check_002
    category: integration
    description: Every delegated task receives complete task context, instructions, success criteria, gates, side-effect constraints, and return evidence requirements.
    steps:
      - "Step 1: Run tests/orchestration-review/test-orchestration-review-contract.sh."
      - "Step 2: Verify the task-packet contract fields are enforced across adapter and build guidance."
    passes: true
---

# Default Lead-Planned Delegated Execution

## Implementation Notes

- Add a default delegation policy to `multi-agent-adapter`: lead/current model plans and integrates; bounded workers use the cheapest capable lower tier when supported.
- Define explicit retain-with-lead conditions for ambiguity, cross-cutting architecture, security-sensitive work, destructive data operations, and final verification.
- Make `build`, `/aristotle`, and subagent-development entrypoints follow the policy without waiting for the user to request delegation.
- Expand the packet contract with ordered instructions, verbatim success criteria, side effects, and required return evidence.
- Document optional model-selection overrides without hard-coding vendor model names.

## Breaking Inputs

- Host supports workers but not per-worker model selection.
- No cheaper model is capable of the task.
- A nominally bounded task touches shared contracts or overlapping files.
- A worker reports success without command output or diff evidence.
- The task includes a migration, reingestion, external write, or irreversible side effect.

## TDD Unit-Test Plan

- Add a static contract test proving adapter/build/aristotle guidance names the lead responsibilities, automatic lower-cost worker selection, packet fields, and inline fallback.

## Integration / E2E Expectation

Given an approved dependency-ready spec, the lead should form a complete packet and dispatch a suitable worker automatically; after return, the lead inspects the diff and reruns gates before accepting the result.

## Owned Files

- `skills/multi-agent-adapter/SKILL.md`
- `skills/build/SKILL.md`
- `skills/subagent-driven-development/SKILL.md`
- `skills/subagent-driven-spec-development/SKILL.md`
- `commands/aristotle.md`
- `commands/build.md`
- `skills/using-matt-matt/SKILL.md`
- `.matt-matt/docs/CONFIG.md`

## Out Of Scope

- Installing or provisioning vendor models.
- Assuming every host exposes explicit model selection.
