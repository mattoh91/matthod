# Story 011 ADR

## ADR-001: Lead-Owned Orchestration With Capability-Tiered Workers

Status: Accepted

Problem:

- Users repeatedly have to tell a strong model to plan the work, delegate execution to cheaper models, and include the task context, instructions, and success criteria.
- Existing matt-matt guidance preserves packet fidelity but does not make model-tier selection or delegation the default.

Decision:

- Treat `lead`, `worker`, and `reviewer` as capability roles rather than hard-coded model names.
- The current lead owns requirements interpretation, decomposition, dependency ordering, task-packet assembly, integration, and final verification.
- In `auto` mode, delegate bounded, dependency-ready tasks to the cheapest capable worker below the lead tier when the host supports model selection and worker dispatch.
- Keep ambiguous architecture, cross-cutting integration, security-sensitive decisions, destructive migrations, and final completion claims with the lead or a lead-equivalent reviewer.
- Every worker packet explicitly carries its model tier, role, goal, full context, ordered instructions, success criteria, gates, side-effect constraints, and return evidence.
- Fall back inline without asking the user when the host cannot dispatch or cannot select a suitable worker.

Consequences:

- Users do not need to restate the delegation pattern on every task.
- Lower-cost execution remains bounded by stronger-model planning and integration.
- Model renames do not require matt-matt changes; users can override host model ids in config.

## ADR-002: Four-Lens Review Is A Pre-PR Gate

Status: Accepted

Problem:

- Generic code review language does not reliably trigger security, algorithms/data-structures, analytics/data-efficiency, or overengineering review before PR submission.

Decision:

- After the final diff stabilizes and before PR creation, require one findings-first review covering all four lenses.
- Each lens must report findings with evidence or a reasoned `not_applicable`; silent omission is a failed gate.
- Critical and important findings block PR submission. Fixes that materially change the diff rerun affected lenses.
- Review workers are read-only and independent. The lead integrates findings and owns the final verdict.

Consequences:

- Review depth becomes a standing harness behavior rather than a repeated prompt.
- Overengineering is checked alongside risk and efficiency, so review does not reward complexity for its own sake.
