# Story 013 ADR

## ADR-001: Boundary Reproducer Before Broad Verification

Status: Accepted

Problem:

- Agents often run unit, integration, and regression suites after every bug-fix edit, producing slow feedback without proving that the reported input is represented.
- A broad-suite failure identifies a symptom but may not isolate the component transformation that produces the wrong output.
- Stateful failures can disappear when database, cache, migration, reingestion, time, or external-write preconditions are omitted.

Decision:

- Add `/debug` as the bug-fix entrypoint.
- Use `systematic-debugging` to localize the likely failing component before repair.
- Add `boundary-reproducer` to treat the smallest stable input/output boundary as the process under test.
- Freeze the exact failing input, observable output, preconditions, side effects, cleanup, and focused command in the affected story spec when one exists.
- Replay the same fixture and command for each one-hypothesis repair iteration.
- Exclude broad suites from the inner repair loop.
- After the reproducer turns green, widen once through affected module tests, nearest integration, original scenario, and full regression.
- Keep migrations, reingestion, irreversible writes, and production-data operations under lead ownership.

Consequences:

- Repair iterations receive fast, causal feedback.
- The original report becomes a durable regression test rather than an informal completion claim.
- Full regression remains required for final confidence but is no longer an inner-loop tax.
- No new global planning artifact is introduced.

## ADR-002: Explain Opinionated Affordances In The README

Status: Accepted

Problem:

- Command and skill names describe mechanics but not the repeated unharnessed-agent failures they were introduced to correct.
- Without motivation, future maintainers may remove constraints as ceremony or duplicate them elsewhere.

Decision:

- Add one README table mapping opinionated commands and skills to the observed problem and matt-matt response.
- Include adversarial review, council review, delegated execution, DAG scheduling, bounded context, memory review, frontend planning, and boundary reproduction.
- Keep the table explanatory rather than normative; detailed procedures remain in their skills.

Consequences:

- Users can choose expert shortcuts based on the failure mode they are experiencing.
- Maintainers can assess whether an affordance still earns its complexity.
