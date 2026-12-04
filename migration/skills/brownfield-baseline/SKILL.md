---
name: brownfield-baseline
description: Establish existing project behavior and a regression baseline before brownfield feature work or taking over an already planned project.
---

# Brownfield Baseline

Use the project's existing specs, tickets, decisions, and test commands. Do not
require a new PRD, a matt-matt story folder, or a second implementation plan.
Reuse a recorded baseline when its source/diff, fixtures/environment, journeys,
and commands are still relevant. Inspect subsequent changes and refresh only the
affected checks or uncovered risks; state stale or unavailable evidence clearly.

1. Inspect project instructions, current Git changes, entrypoints, and existing
   tests. Identify the active plan and what has already been approved; ask only
   for missing intent. Never assume another agent's private session is accessible.
2. Propose the main working user journeys or public API/CLI behaviors. Confirm
   business-critical journeys and ambiguous expected behavior with the user.
   Keep known facts, assumptions, and unverified behavior distinct.
3. Run a safe existing baseline and record the commit, environment/fixtures,
   command, result, and coverage gaps. An existing failure is not a new regression.
   Use synthetic fixtures or authorized disposable copies, not production writes.
4. Add missing high-value acceptance/regression checks with approval for the
   selected scope. Use Playwright for browser journeys when appropriate, and
   API/CLI tests for non-browser projects. Cover stable user-visible outcomes;
   avoid brittle implementation-detail assertions and exhaustive startup suites.
5. Inventory side effects: schema migrations, backfills, re-ingestion, indexes,
   caches, queues, external writes, and compatibility. Document required setup,
   idempotency, rollback/restore, and destructive or irreversible steps in the
   existing spec/ticket. Ask before running risky or production operations.
6. Agree the focused check for development iterations and the wider regression
   gate before merge. A failing baseline, unavailable service, or missing journey
   remains an explicit limitation, never an invented pass.

Keep the baseline in the current spec/ticket or existing test documentation.
Create a separate baseline document only when several tasks need to share it.
For greenfield frontend work, put the sitemap, key flows, error/loading/empty
states, accessibility, and browser acceptance journeys in the agreed spec.

Hand the approved scope and baseline to Matt's implementation workflow. For a
reported failure, use `diagnosing-bugs` and its fixed-input focused reproducer.
