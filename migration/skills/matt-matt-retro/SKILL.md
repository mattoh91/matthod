---
name: matt-matt-retro
description: Review a development session or turn a recurring human correction into a verified project safeguard. Use when the user asks for a retrospective, keeps correcting the same mistake, or wants a review correction enforced in local checks and CI.
---

# Learn from corrections

Choose the deliverable from the request. For a session retrospective or
suggestions only, report findings and proposed improvements. When the user
brings a concrete recurring correction (“I keep correcting this import”) or
asks to prevent a repeat, implement and prove the safeguard. An explicit
review-only boundary applies to both. An approved proposal can resume at
implementation.

## Establish what happened

Read the relevant session decisions, review comments, diffs, reverts and check
output within the requested scope. Group examples by the rule they violate.
Cite distinct occurrences before claiming a pattern. A single concrete example
can still support a requested fix. Separate observed failures from suspected
causes. For a mechanical mistake, trace the project's normal local check
command through its CI workflow to see what already runs, including checks
that are present but skipped.

For a retrospective, explain the consequence, the proposed change and how
someone could tell it worked. For judgment calls, give a counterexample and
propose a review criterion. Keep candidate lessons in the reply or use
`recall-and-learn` when staging is requested. Promotion to durable memory or
steering files requires explicit approval for that lesson. Keep credentials
and private transcripts out of stored evidence.

## Prevent a repeat

1. Identify the invariant and where it can be enforced. Reuse or repair an
   existing check first. If it already catches the mistake on the normal
   path, demonstrate that coverage. If an interface, ownership boundary or
   type can rule out the mistake within scope, enforce it there. For a mechanical pattern,
   use the repo's linter or build check with a diagnostic that names the
   supported alternative. For a behavioral failure, exercise the affected
   public boundary in a regression test. Use review judgment where a reliable
   pass/fail condition is unavailable.
2. Put the safeguard on the normal local check path and wire that same command
   into the project's existing CI where applicable. If unrelated legacy
   violations exist, follow the repo's baseline convention so new violations
   fail without hiding them behind a broad exemption.
3. In a disposable fixture or checkout, replay a past offending example from
   the evidence and observe the new check fail for the intended reason. Run
   the corrected or allowed counterpart through the same command and observe
   it pass. Preserve in-progress work. If the historical input is unavailable,
   label any reconstruction and the limits of the proof.
4. Report each correction alongside its source, enforcement location, command
   and red/green results. Identify existing coverage, genuine judgment calls
   and remaining gaps. Distinguish locally exercised CI commands from an
   observed remote CI run. Report partial proof explicitly.
