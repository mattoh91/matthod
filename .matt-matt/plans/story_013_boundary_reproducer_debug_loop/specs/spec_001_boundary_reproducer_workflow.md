---
story_id: story_013
spec_id: spec_001
title: Deterministic boundary-reproducer bug-fix workflow
completed: true
depends_on: []
contracts:
  provides:
    - matt-matt.debug.boundary_reproducer
  consumes: []
acceptance_checks:
  - id: check_001
    category: functional
    description: A bug fix freezes one input and focused command at the smallest stable process boundary and keeps broad suites out of repair iterations.
    steps:
      - "Step 1: Run tests/debug-loop/test-boundary-reproducer-contract.sh."
      - "Step 2: Verify the skill requires red proof using the same fixture and command before production edits."
      - "Step 3: Verify non-reproduction moves the boundary outward and stateful side effects are explicit."
    passes: true
  - id: check_002
    category: integration
    description: The debug entrypoint composes localization, boundary reproduction, TDD, widening verification, and failure memory across supported hosts.
    steps:
      - "Step 1: Compile all skills for Codex, Cursor, Claude, and Copilot."
      - "Step 2: Verify /debug routes through systematic-debugging, boundary-reproducer, test-driven-development, verification-before-completion, and capturing-failure-modes."
      - "Step 3: Verify the skill-triggering suite includes a natural-language boundary-reproducer scenario."
    passes: true
  - id: check_003
    category: style
    description: The README explains the observed unharnessed-agent problem behind matt-matt's opinionated affordances.
    steps:
      - "Step 1: Inspect the Why These Affordances Exist table."
      - "Step 2: Verify devils-advocate, summon-council, delegated execution, DAG scheduling, bounded context, memory, frontend, and debug-loop motivations are represented."
      - "Step 3: Verify procedures remain in skills rather than being duplicated into the table."
    passes: true
---

# Deterministic Boundary-Reproducer Bug-Fix Workflow

## Implementation Notes

- Add a self-contained `boundary-reproducer` skill and `/debug` command.
- Integrate it after localization in systematic debugging and before widening verification.
- Preserve the same failing input, state, output, and focused command through each repair iteration.
- Make the widening ladder explicit in TDD, build, verification, and user-facing docs.
- Extend failure-mode capture with the reproducer boundary, fixture, command, and cleanup.
- Add a README motivation table for opinionated matt-matt affordances.

## Bug Reproducer Contract

boundary: matt-matt skill and command contract
input_fixture: static contract assertions representing a slow broad-suite bug-fix workflow
preconditions: source checkout with existing matt-matt skills and command compiler
actual_output: no dedicated boundary reproducer or /debug route
expected_output: deterministic inner loop followed by one widening ladder
reproducer_command: tests/debug-loop/test-boundary-reproducer-contract.sh
side_effects: local plugin cache refresh after source verification
cleanup: test uses read-only assertions and temporary compiler output
widening_gates:
  - story-flow and orchestration contract tests
  - skill compiler tests
  - matt-matt state checker
  - full repository regression set documented in README

## TDD Unit-Test Plan

- Add static contract assertions before creating the skill or command.
- Observe failures for every missing workflow and README-motivation requirement.
- Implement the minimum skill and integrations, then rerun the same command unchanged.
- Validate skill structure independently with the Codex skill validator.

## Breaking Inputs

- Bug appears only with migration or reingestion state.
- Boundary test passes because mocks removed the suspected defect.
- Original input contains credentials or personal data.
- Repair changes the fixture or expected output rather than production behavior.
- Narrow reproducer passes while the original user-visible scenario still fails.
- Three repair hypotheses fail at the same boundary.

## Integration / E2E Expectation

A fresh agent receiving one failing payload and a slow full suite should localize the component, preserve a deterministic focused reproducer, iterate without broad-suite reruns, and widen verification only after the original failure is green.

## Owned Files

- `skills/boundary-reproducer/SKILL.md`
- `commands/debug.md`
- `skills/systematic-debugging/SKILL.md`
- `skills/test-driven-development/SKILL.md`
- `skills/verification-before-completion/SKILL.md`
- `skills/capturing-failure-modes/SKILL.md`
- `skills/build/SKILL.md`
- `skills/using-matt-matt/SKILL.md`
- `tests/debug-loop/test-boundary-reproducer-contract.sh`
- `tests/skill-triggering/prompts/boundary-reproducer.txt`
- `tests/skill-triggering/run-all.sh`
- `README.md`
- `RELEASE-NOTES.md`

## Out Of Scope

- Building a language-specific test runner.
- Running destructive migrations or production reingestion.
- Replacing final integration or regression verification.
