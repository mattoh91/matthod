---
story_id: story_010
spec_id: spec_001
title: Richer acceptance-check category vocabulary + completion rollup
completed: true
depends_on: []
contracts:
  provides: []
  consumes: []
acceptance_checks:
  - id: check_001
    category: functional
    description: The checker accepts integration/e2e/security categories and rejects unknown ones.
    steps:
      - "Step 1: Author specs using category integration, e2e, and security."
      - "Step 2: Run check-matt-matt-state.sh."
      - "Step 3: Verify all pass; then set a category to a bogus value and verify it fails."
    passes: true
  - id: check_002
    category: functional
    description: The checker prints a completion rollup summarizing stories complete and specs incomplete.
    steps:
      - "Step 1: Run check-matt-matt-state.sh on a project with a mix of complete and incomplete stories."
      - "Step 2: Verify a summary line reports total stories, complete stories, and incomplete specs."
    passes: true
  - id: check_003
    category: integration
    description: State refresh treats the checker completion rollup as information rather than a stale-state issue or memory candidate.
    steps:
      - "Step 1: Run tests/memory-review/test-matt-matt-memory-review.sh."
      - "Step 2: Verify update-state omits the summary line from STATE_AUDIT issues."
      - "Step 3: Verify no learning candidate is staged for the summary or ordinary dirty-tree attention."
    passes: true
---

# Category Vocabulary + Completion Rollup

## Implementation Notes

- In `validateSpec`, change the allowed set to `functional | integration | e2e | style | security`.
- Add a rollup line to the checker output (in the node block, before exit):
  `- [summary] N stories, C complete, S specs incomplete.` Keep the bash `[ok]` verdict.

## TDD Unit-Test Plan

- Extend `tests/matt-matt-state/test-check-matt-matt-state.sh`: a fixture spec with `category: e2e` passes; `category: bogus` fails; the summary line appears with correct counts.
- Extend `tests/memory-review/test-matt-matt-memory-review.sh` so `update-state` ignores the informational summary when counting issues or staging candidates.

## Integration / E2E Expectation

`check-matt-matt-state.sh` accepts the four new categories and surfaces a completion rollup.

## Owned Files

- `scripts/check-matt-matt-state.sh`
- `tests/matt-matt-state/test-check-matt-matt-state.sh`
- `skills/using-matt-matt/SKILL.md` (document the vocabulary)
- `hooks/update-state`
- `tests/memory-review/test-matt-matt-memory-review.sh`

## Out Of Scope

- Other affordances (specs 002–005).
