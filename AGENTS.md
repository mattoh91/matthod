# matt-matt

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

The root `skills/`, `commands/`, `hooks/`, host adapters, and `.matt-matt/` contain
the retained compatibility harness and historical project state. They are not
mandatory gates for Matt-managed work. Do not enable legacy hooks or install
duplicate skills while updating the Codex hybrid. Preserve historical state and
unrelated user changes. The renamed compatibility adapters need their own host
verification before anyone claims cross-host support.

`pr-review` is a separate team skill, not part of the generic happy path. Preserve
its installation and any independent project/team requirements.

`recall-and-learn` retrieves bounded, source-checked context and stages lessons;
durable promotion requires explicit approval. Never store secrets or private
transcripts in repository memory. Keep session history as historical evidence.
