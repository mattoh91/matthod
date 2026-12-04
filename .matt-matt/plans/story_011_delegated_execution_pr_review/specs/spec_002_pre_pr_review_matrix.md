---
story_id: story_011
spec_id: spec_002
title: Mandatory four-lens pre-PR review
completed: true
depends_on:
  - spec_001
contracts:
  provides:
    - matt-matt.review.pre_pr_matrix
  consumes:
    - matt-matt.orchestration.task_packet
acceptance_checks:
  - id: check_001
    category: security
    description: Pre-PR review explicitly covers security, algorithms/data structures, analytics/data efficiency, and overengineering.
    steps:
      - "Step 1: Inspect requesting-code-review and branch-finishing guidance."
      - "Step 2: Verify all four lenses require findings with evidence or a reasoned not-applicable result."
      - "Step 3: Verify critical and important findings block PR submission."
    passes: true
  - id: check_002
    category: integration
    description: The final branch workflow invokes the review after the diff stabilizes and reruns affected lenses after material fixes.
    steps:
      - "Step 1: Run tests/orchestration-review/test-orchestration-review-contract.sh."
      - "Step 2: Verify review is required before merge or PR options are presented."
      - "Step 3: Verify reviewer packets are read-only supersets of builder packets and the lead owns the final verdict."
    passes: true
---

# Mandatory Four-Lens Pre-PR Review

## Implementation Notes

- Add a named pre-PR matrix to `requesting-code-review` and both reviewer prompts.
- Security covers trust boundaries, authn/authz, validation, injection, secrets, dependencies, privacy, and migration/side-effect safety.
- Algorithms/data structures covers correctness, asymptotic time/memory, concurrency, limits, and simpler structures.
- Analytics/data efficiency covers query shape, indexes, N+1 scans, batching, pagination, serialization, telemetry cardinality/cost, and data-pipeline rereads or reingestion.
- Overengineering covers speculative abstractions, unnecessary dependencies/config/state, premature generality, duplication, and whether a smaller design satisfies the same contract.
- Wire the gate into `finishing-a-development-branch` before PR options and into `/review` for proactive review.

## Breaking Inputs

- Reviewer omits one lens because the diff appears unrelated.
- Reviewer says "looks fine" without file/line or command evidence.
- A review fix materially changes query behavior but efficiency is not rerun.
- Security-sensitive changes are reviewed by the same bounded implementation worker.
- Overengineering advice removes necessary security or correctness controls.

## TDD Unit-Test Plan

- Add static assertions for all four review lenses, reasoned not-applicable handling, blocking severity, read-only independence, and placement before PR options.

## Integration / E2E Expectation

When a branch is ready for submission, matt-matt produces a findings-first four-lens verdict; PR submission remains blocked until critical/important issues are fixed and affected review lenses are rerun.

## Owned Files

- `skills/requesting-code-review/SKILL.md`
- `skills/requesting-code-review/code-reviewer.md`
- `agents/code-reviewer.md`
- `skills/finishing-a-development-branch/SKILL.md`
- `skills/review/SKILL.md`
- `commands/review.md`
- `commands/finish.md`
- `README.md`
- `tests/orchestration-review/test-orchestration-review-contract.sh`

## Out Of Scope

- Creating or submitting a PR without user authorization.
- Replacing project-specific security or performance tooling.
