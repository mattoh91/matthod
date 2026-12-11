# matthod

Matt Pocock's installed plugin owns the development workflow. Read `README.md`
for setup, the happy path, skill ownership, and review capability status.
Standalone additions live under `migration/skills/`; personal defaults are in
`migration/codex-AGENTS.md`. Keep upstream Matt skills unmodified.

For changes to skills or coordination rules, use Matt's `writing-for-agents`.
Run focused tests for the affected behavior and inspect the actual diff. For
offline integration checks, use `migration/tests/integration/README.md`.

Adopt existing approved plans and test boundaries on brownfield work. Use
`brownfield-baseline` when current regression evidence or operational risks are
missing; ask targeted business questions only for unresolved intent.

The old `tif` harness is removed. Git tag `pre-matthod` keeps its last full copy.
Do not restore its hooks, commands, or story workflow, and do not install
duplicate copies of these skills. Preserve unrelated user changes.

`pr-review` is a separate team skill, not part of the generic happy path. Preserve
its installation and any independent project/team requirements.

`recall-and-learn` retrieves bounded, source-checked context and stages lessons;
durable promotion requires explicit approval. Never store secrets or private
transcripts in repository memory. Keep session history as historical evidence.
