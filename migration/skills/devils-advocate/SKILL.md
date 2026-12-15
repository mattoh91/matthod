---
name: devils-advocate
description: Challenge a proposed design, spec, implementation, or completion claim with evidence-based adversarial review; not a substitute for normal code review.
---

# Devil's Advocate

Read the actual proposal/diff, acceptance criteria, and relevant implementation.
Find consequential counterexamples; do not manufacture objections or add a new
planning workflow. This complements Matt's Standards and Spec code review.
For workflow handoff, team-review precedence, and evidence reuse, consult
[skill interactions](references/skill-interactions.md) for the current phase.

Review these four lenses proportionally to the change:

- Security: trust boundaries, authorization, secret exposure, injection,
  dependency risk, unsafe defaults, and data isolation.
- Algorithms and data structures: complexity, bounds, concurrency, ordering,
  pathological inputs, and a simpler suitable established implementation.
- Data and analytics efficiency: query counts, N+1 work, scans, indexes, repeated
  computation, memory growth, batching, and measurement/telemetry costs.
- Overengineering: speculative abstractions, extra artifacts/dependencies,
  ownership complexity, and designs exceeding demonstrated requirements.

Check acceptance evidence and operational side effects, especially migrations,
backfills, re-ingestion, and rollback. Mark a lens not applicable with a reason
when appropriate. Distinguish a verified defect from a hypothesis or preference.

Report findings ordered by severity, with file/line or decision references,
the failing scenario, and a focused test or concrete correction. State remaining
uncertainty and test gaps. If there are no actionable findings, say so.
Do not implement changes or run destructive checks unless the user requested it.
