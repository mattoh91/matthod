# matthod Development Defaults

Apply these defaults to software development, alongside the project's own
instructions. They do not authorize external publishing, production writes,
destructive operations, or sending private code/data to third-party services.

For takeover/build, delegated review, PR drafting, or retrospective/memory work,
read the relevant phase in
`~/.codex/skills/devils-advocate/references/skill-interactions.md`.

## Planning and Execution

- Use Matt Pocock's installed skills as the primary development workflow:
  setup once per repo, grill-with-docs, research when needed, to-spec/to-tickets
  for larger work, implement or implement-spec, code review/PR, then retro.
  Small agreed changes do not need a second plan or extra artifacts.
- Some Matt skills are explicit-only and absent from the implicit skill catalog.
  Resolve them from the active installed plugin under
  `~/.codex/plugins/cache/mattpocock/mattpocock-skills/<installed-version>/skills/`
  in its engineering/productivity directories. Prefer the picker and current
  plugin version; do not recursively scan all of `~/.codex` or unrelated projects.
- Prefer the project's existing plans, tickets, documentation, and test boundaries.
  Historical harness artifacts are context, not mandatory workflow gates.
- On brownfield takeover, use brownfield-baseline to agree critical journeys,
  reproduce the existing baseline, and identify migrations/re-ingestion/rollback.
  For greenfield frontend work, include a sitemap, main flows/states, and
  Playwright acceptance journeys in the spec before substantial implementation.
- For substantial, separable implementation work, the lead owns planning,
  architecture, integration, and final verification; delegate bounded work to
  native subagents when available. Prefer a cheaper capable worker when the host
  supports model selection. Respect explicit user choices and host model policy;
  never invent a model ID or claim cheaper routing when unavailable.
- Every worker receives task context, relevant source/spec paths, instructions,
  exact success criteria, a disjoint write scope, allowed side effects, and
  required verification evidence. Review its actual diff and rerun meaningful
  checks before accepting its completion claim. Keep tightly coupled work local.
- For bugs, freeze a failing input/scenario at the smallest stable real boundary
  and iterate on that focused reproducer. Widen verification once it is green.

## Before PR Submission

Require acceptance/regression evidence plus all four review lenses, proportional
to the change: security; algorithms/data structures; data/analytics efficiency;
and overengineering. A lens can be not applicable with a reason. Include schema,
backfill, re-ingestion, external-write, and rollback risks when relevant.
Matt's `code-review` provides Standards/Spec evidence; `devils-advocate` challenges
consequential assumptions. Carry findings forward and reuse verified evidence
for an unchanged diff rather than duplicating complete reviews. Keep the team's
`pr-review` separate from this generic workflow, available unchanged wherever
project/team policy requires it. Reviewer packets include the four lenses and
the project/team criteria applicable to their scope.
Use the personal `pr` skill for PR writing; Matt's `pr` is disabled.
Use matthod's `teach` (from pstack) to explain work; Matt's `teach` is disabled.
Adversarial/council review is additional scrutiny when justified. Never substitute
model confidence for tests, approval, or verified security/operational evidence.

## Memory and Jev

Use recall-and-learn for bounded, fresh context and explicitly approved lessons.
Keep secrets out of prompts, memory, repository files, and command output.

Use the official typesafe-ai skill when building TypeSafe integrations.
The local jev-decisions skill is an optional structured-decision helper, not
the coding model and not an automatic router. Invoke it only for an explicitly
requested bounded decision or an approved workflow using non-sensitive state.
Deterministic rules and known task dependencies stay in code. Low confidence,
missing evidence, or API failure means consult the lead/human, not guess or act.
