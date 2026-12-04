---
name: boundary-reproducer
description: Use when a reported bug or wrong output has a likely failing component and broad test suites are slowing repair iterations, or when the exact failure needs a focused deterministic regression harness.
---

# Boundary Reproducer

Use this after `matt-matt:systematic-debugging` has localized the likely failing component. Use `matt-matt:test-driven-development` for the red-green repair and `matt-matt:verification-before-completion` for widening confidence.

## Core Rule

Choose the smallest stable boundary that accepts the failing input and exposes the wrong output. Treat the real code inside that boundary as the process under test. Freeze one input fixture and one reproducer command, then replay them unchanged while testing one repair hypothesis at a time.

Do not run broad suites inside the repair loop. They add latency without telling you whether the current hypothesis repaired the observed transformation.

## Bug Reproducer Contract

When an affected matt-matt story spec exists, add a `## Bug Reproducer Contract` section to that spec. Do not create a new planning artifact or scaffold a story solely for a small ad hoc fix. Without a story spec, keep the same fields in the regression test or temporary working notes and preserve the useful parts in the final test.

```yaml
boundary: stable module, service, endpoint, parser, or worker entrypoint
input_fixture: exact minimized input that triggers the failure
preconditions: config, seed, clock, database/cache state, and dependency versions
actual_output: observed wrong result or side effect
expected_output: required result or invariant
reproducer_command: one focused command
side_effects: writes, events, external calls, migration or reingestion state
cleanup: rollback, transaction, disposable store, or fixture reset
widening_gates:
  - affected module tests
  - nearest integration test
  - original user-visible or API scenario
  - full regression suite
```

Redact credentials and personal data. Prefer a minimal synthetic fixture when it preserves the failure; otherwise retain a sanitized snapshot with provenance.

## Select The Boundary

A good boundary is:

- stable enough to test through its public input/output contract
- narrow enough to run in seconds
- wide enough to include the suspected defect and its meaningful collaborators
- below unrelated UI, network, deployment, or orchestration layers unless one of those layers is the suspected cause

Mock or fake only nondeterministic dependencies outside the selected boundary: clocks, randomness, network calls, queues, third-party writes, or expensive stores. Do not mock internal calls in a way that removes the behavior being investigated.

If the fixed input does not reproduce the observed output, do not change production code. Add boundary instrumentation or move the boundary outward until the test contains the defect. If widening reaches the original system boundary without reproducing it, return to evidence gathering in `matt-matt:systematic-debugging`.

## Freeze The Failure

1. Capture the exact input, preconditions, actual output, and expected output.
2. Minimize the fixture while rerunning the same boundary.
3. Save the exact focused command.
4. Run it before editing production code.
5. Confirm it fails for the observed reason, not because the fixture or harness is broken.

If the code already contains a proposed fix, temporarily demonstrate that the test fails without that fix or against the known-bad revision. A passing-only test is not a proven regression test.

## Repair Loop

For every iteration:

1. State one root-cause hypothesis.
2. Make the smallest change that tests that hypothesis.
3. Run the same reproducer command with the same failing input.
4. Read the complete output and compare the same observable result.
5. Keep the change only when the evidence supports the hypothesis.

Do not silently update the expected result, fixture, seed, clock, or mocks to make the test green. Change the contract only when new evidence proves the original reproduction was inaccurate, and record why.

After three failed repair hypotheses, stop stacking changes. Re-localize the boundary or question the architecture with the user.

## Widening Ladder

Widen only after the boundary reproducer is green, and stop at the first failing gate:

1. **Boundary reproducer** - replay the original fixed input.
2. **Affected module tests** - cover immediate neighbors and one relevant edge case.
3. **Nearest integration test** - verify the next real component boundary.
4. **Original scenario** - replay the reported API, CLI, worker, or user-visible behavior.
5. **Full regression suite** - run once before the completion claim or PR.

A failure at a wider gate becomes new evidence. Either repair it with its own focused reproducer or move the current boundary outward; do not fall back to repeatedly running the whole suite.

## Stateful And Destructive Bugs

Make state part of the input contract. Record database rows, schema/migration version, cache contents, feature flags, event offsets, and reingestion checkpoints when relevant.

Use transactions, disposable databases, temporary directories, fake external writers, or explicit cleanup so the same fixture can be replayed. The lead retains migrations, reingestion, irreversible writes, and production-data operations; do not run them merely to obtain a reproducer.

## Completion Evidence

A bug is fixed only when:

- the original red reproducer is now green
- the regression test remains in the appropriate suite
- each applicable widening gate passes with fresh output
- side effects and cleanup are verified
- the exact reproducer command is available in the spec, test, or failure record
