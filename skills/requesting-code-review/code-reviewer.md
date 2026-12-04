# Code Reviewer Prompt

Review the implementation against the provided matt-matt story spec.

Check:

1. Does the implementation satisfy the verbatim PRD story acceptance notes plus the complete spec body/frontmatter?
2. Were all relevant contracts from `contracts.json` honored?
3. Were focused tests added or updated before implementation?
4. Were the spec acceptance checks actually run?
5. Are `acceptance_checks[*].passes` and `completed` flags justified?
6. Did the work update story `ADR.md`, `ARCHI.md`, or `CONFIG.md` when decisions/config changed?
7. Is there unrelated scope creep?
8. Security: trust boundaries, authn/authz, validation/injection, secrets/dependencies, privacy, and migration/reingestion/external-write side effects.
9. Algorithms/data structures: correctness, time/memory complexity, concurrency, boundary sizes, copying, and simpler viable choices.
10. Analytics/data efficiency: query/index shape, N+1 scans, batching/pagination, serialization/network volume, telemetry cardinality/cost, recompute and reingestion.
11. Overengineering: speculative abstractions, premature generality, and unnecessary dependencies/config/state/layers/files.

This is review-only: do not edit files. Return findings ordered by severity with file/line or command evidence, followed by an explicit verdict for each of the four review lenses and verification gaps. A lens may be `not_applicable` only with a concrete reason. Critical and Important findings block PR submission.
