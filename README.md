# matt-matt

Matthias + Matt Pocock: Matt's development workflow, with Matthias's standalone
add-ons for existing projects, grounded review, and approved learning.

This is the successor to `tif`, not a fork of Matt's skills. The entire published
`mattpocock-skills@mattpocock` plugin stays enabled and upstream-unmodified;
retained add-ons live canonically in `migration/skills/`. There is no required
legacy PRD, story tree, SessionStart interview, or second planning system.

The personal skill previously called `context-memory` is now `recall-and-learn` in
source and the user installation. Its bounded retrieval, freshness checks, and
explicit approval before durable learning remain unchanged. Existing memory is
preserved. The local checkout is `matt-matt`, and its GitHub origin is
[mattoh91/matt-matt](https://github.com/mattoh91/matt-matt).
This does not install a new `matt-matt` plugin namespace.

## The Happy Path

In Codex, start with [`$matt-matt`](migration/skills/matt-matt/SKILL.md)
and describe the result you want. The agent tells you which playbook or skill it
picked and runs it. For example:

- `$matt-matt Why does the export fail on old invoices? Explain only.` → investigate and stop at the explanation.
- `$matt-matt Fix the export failure on old invoices.` → reproduce, fix, and verify.
- `$matt-matt Review my uncommitted export fix for tenant isolation.` → review the actual patch and try to reproduce the failure.
- `$matt-matt Continue the approved invoice-export ticket.` → recover the scope, refresh stale evidence if needed, and build.
- `$matt-matt Set up verification for this project.` → create or extend a project-local verifier, seed a feature map and prove one journey.
- `$matt-matt Check whether our verification recipes still work.` → drive the mapped journeys, repair confirmed drift and report any product failures.
- `$matt-matt Simplify the exporter without changing its output.` → compare the same user journeys before and after the refactor.
- `$matt-matt I keep correcting private imports. Catch them in CI.` → trace a past correction, put the check on the normal lint or test path, and prove it rejects the old mistake and accepts the fix.
- `$matt-matt Check whether a cancelled job can still complete.` → model the transitions, check the rules and replay any counterexample against the code.

You can also invoke the two verification skills directly in Codex.
[`$setup-verification`](migration/skills/setup-verification/SKILL.md) documents
how to launch, check, drive and clean up the app.
[`$maintain-verification`](migration/skills/maintain-verification/SKILL.md)
checks those instructions and the feature map against the current app.
For an existing user-facing feature, Investigate, Plan and Performance look
up the affected journey before a broad repo search. They use its entry points
to focus the work and fall back to project sources when the map is missing
or out of date.
Build, bug fix, refactor and review use the affected entries in the
[feature map](migration/skills/matt-matt/references/feature-map.md) when it
exists. With no map, they use the project's existing checks.

The router also uses [`$statechart`](migration/skills/statechart/SKILL.md)
when a task depends on event order, retries, cancellation, concurrent actors,
or invalid or stuck states. It checks a small TLA+ model and produces a Mermaid
diagram, then feeds the findings back into the selected playbook. You can ask
for a statechart directly. A static-only request produces an unchecked model;
model-checking results apply to the modeled rules and assumptions.

The router, verification skills and statechart work without a pstack installation.
Some checklists adapt ideas from Lauren Tan's pstack. See the
[source and license notice](migration/skills/matt-matt/NOTICE.md).
Statechart includes pstack's checker, diagram generator and tests; its
[notice](migration/skills/statechart/NOTICE.md) records the pinned source
and local adaptations.
Use a named skill directly when you want its exact workflow; the router's
playbooks can run without silently invoking Matt's explicit-only commands.

For a new project, try `$matt-matt I want to build a parcel tracker.`
If the audience or first journey is unclear, the router suggests
`grill-with-docs` and explains which decision it would help settle. When the
work needs tickets, it checks existing tracker conventions and suggests
`setup-matt-pocock-skills` if setup is missing. Once a user journey works,
it suggests `setup-verification` if the app lacks a reusable verifier or
feature map. A “yes” to an offer is enough to start that skill.

For an existing project, point the router at the current ticket or handoff.
It reuses agreed scope, tracker conventions and verification already in place.

| Step | Owner | What happens |
| --- | --- | --- |
| `grill-with-docs` | Matt | Sharpen business intent and record domain language/decisions. |
| `research` / `prototype`, optional | Matt | Resolve an uncertain source/API/design question or test an idea; feed the answer back into the same plan. |
| `to-spec` | Matt | Synthesize the agreed conversation into acceptance criteria and testing decisions; no second interview. Skip a new spec for a small agreed change or an adequate existing spec. |
| `to-tickets`, for larger work | Matt | Agree verifiable vertical slices and real blocking dependencies; no duplicate task tree. |
| `implement` / `implement-spec` | Matt | Use `implement` for scoped work and its `tdd` loop; use `implement-spec` for a ready task graph on an integration branch, with bounded TDD workers. |
| `code-review` | Matt | Standards and Spec evidence. Both implementation skills already invoke it: inspect that result, carry findings forward, and review later changes without repeating an unchanged pass. |
| `devils-advocate`, when warranted | matt-matt | Challenge consequential assumptions, counterexamples, and completion evidence against the actual work and sources. |
| `summon-council`, when requested | matt-matt | Gather independent specialist reviews for a consequential decision and reconcile findings against source and tests. |
| `pr` | Matt | Draft the PR body using Summary, Evidence, and Merge Danger, or the project's required template. |
| `retro` | Matt | On request, inspect the session and propose improvements to the development environment. |
| `matt-matt-retro` | matt-matt | Review a session, or implement and prove a safeguard when you ask to prevent a repeat. A findings-only request returns recommendations. |
| `recall-and-learn` | matt-matt | Stage evidence-backed lessons; promote only with explicit human approval. Also retrieve fresh context when resuming. |

Use the installed skill picker or `$skill-name`. Choose Matt's namespaced entry
when names overlap, especially `mattpocock-skills:pr`. Explicit-only skills may
not appear in the implicit catalog; resolve them from the active installed
plugin's `skills/engineering/` or `skills/productivity/`, not a stale cache copy.
The full published plugin remains available beyond the skills shown here.

Review placement: use the existing evidence-handoff rules at research/prototype
and implementation handoffs. Use `devils-advocate` for consequential assumptions
before committing to a design or delivering it; request `summon-council` when
independent specialist perspectives are useful. The L1/L2/L3 comparison below
maps this coverage to proposed extensions; those labels are not skill commands.

**Outside this generic flow:** a team's `pr-review` remains enabled and follows
that project's policy. It is not a matt-matt flow step or a generic gate added
here. The older standalone personal `pr` writer stays disabled; Matt writes PR
bodies. Writing a body does not authorize publishing, merging, or external writes.

## Working Without Starting Over

- **Brownfield:** use `recall-and-learn` to find the existing approved plan and
  current source pointers, then `brownfield-baseline` for critical journeys,
  regression evidence, and side effects. Do not reinterview settled intent.
  Use targeted grilling only for missing business intent or ambiguous behavior.
- **Reuse evidence:** check the recorded commit/diff, fixtures/environment,
  journeys, and commands. Refresh affected checks and gaps, not every journey.
  Record existing failures and unavailable services as limitations, not passes.
- **Greenfield frontend:** before substantial implementation, agree a sitemap,
  main flows, loading/empty/error states, accessibility, and Playwright browser
  acceptance journeys in the same spec.
- **Delegation:** the lead owns planning, architecture, integration, and final
  verification. Each worker gets context and source/spec pointers, instructions,
  exact success criteria, disjoint write scope, allowed side effects, and required
  verification evidence. Inspect its actual diff and rerun meaningful checks.
  Keep tightly coupled work local; use only host-supported, permitted models.
- **Bugs:** Matt's `diagnosing-bugs` freezes the smallest real failing input or
  scenario. Iterate on that focused reproducer, then rerun the original scenario
  and wider affected regression once green. Do not reopen approved discovery.
- **Operations:** identify schema migrations, backfills, re-ingestion, external
  writes, compatibility, and rollback/restore needs. Use authorized disposable
  fixtures; obtain approval before risky or production operations.

## Why Keep These Add-ons?

| Standalone skill | Motivation |
| --- | --- |
| `matt-matt` | Describe the outcome and run the matching playbook or skill. |
| [`matt-matt-retro`](migration/skills/matt-matt-retro/SKILL.md) | Turn recurring corrections into verified checks, or ask for a retrospective with recommendations only. |
| `setup-verification` | Create the project's verifier, seed its feature map and prove a real user journey. |
| `maintain-verification` | Check the existing verifier and map against the app and repair proven drift. |
| `statechart` | Check lifecycle and protocol rules with TLA+ and draw Mermaid statecharts with counterexample paths. |
| `brownfield-baseline` | Preserve working journeys and safe regression/operational evidence when extending an existing system. |
| `recall-and-learn` | Recall a small, source-checked context set and learn only with approval, without a new memory engine. |
| `devils-advocate` | Find consequential counterexamples that routine Standards/Spec review can miss. |
| `summon-council` | Obtain genuinely independent perspectives for requested, high-impact decisions; disclose sequential fallbacks. |
| `jev-decisions` | Make an explicitly authorized, bounded typed judgment without turning Jev into an automatic router. |

`recall-and-learn` starts with roughly 1,500 tokens of relevant pointers/lessons,
checks current source/tests and Git changes, and expands only when evidence is
missing. Memory is a hint, not proof or an instruction override. Use the existing
memory location; keep candidates separate from approved lessons. Never silently
rewrite steering instructions or create another plan or mandatory artifact tree.

Keep secrets out of prompts, memory, repository files, and displayed output.
Use the official `typesafe-ai` skill for TypeSafe integrations. `jev-decisions`
runs only for an explicit bounded request or approved workflow with approved
non-sensitive state. It does not select the parent model, dispatch workers, or
approve actions automatically. Deterministic rules, dependencies, permissions,
and test verdicts stay in code. Low confidence, missing evidence, or API failure
goes to the lead/human, not a guessed decision.

## Existing Review Coverage And Proposed Extensions

**Today:** everyday coding uses Matt's `code-review` plus the existing
`devils-advocate`. The latter checks security, algorithms/data structures,
data/analytics efficiency, and overengineering proportionally; a lens can be
not applicable with a reason. Findings need source references, a concrete failing
scenario, and a correction or check. Hypotheses are not verified defects.

**Existing review coverage, with additional protocol requirements proposed.**
The installed skills and coordination rules already cover substantial parts of
all three levels. The remaining requirements can extend those workflows;
separate skills are not required.

| Level | Existing coverage | Proposed extension |
| --- | --- | --- |
| L1: Evidence handoff | [Coordination rules](migration/skills/devils-advocate/references/skill-interactions.md) require scoped deliverables, verification evidence, inspection of the actual diff, and meaningful independent reruns by the lead. | A standard handoff record with exact content fingerprints covering the patch, spec, fixtures, and environment, including uncommitted changes. |
| L2: Independent duplicate verification | Matt's `code-review` runs independent Standards and Spec reviewers; [council](migration/skills/summon-council/SKILL.md) runs independent specialist reviewers. Their briefs cover different aspects. | Two agents perform the same task with identical instructions, followed by a third agent reconciling every discrepancy against original sources. |
| L3: Adversarial review | [Devil's advocate](migration/skills/devils-advocate/SKILL.md) challenges assumptions and acceptance evidence. Council excludes other reviewers' findings and desired conclusions, then reconciles objections against source and tests. | A claim-by-claim self-audit, tighter exclusion of prior conclusions from reviewer context, and a fresh final cohort after corrections and retesting. |

The target protocols below retain both existing practices and the proposed
extensions. Additional requirements remain proposals until adopted in the
relevant workflow. Full L3 is intended for high-risk work. Verify what actually
ran from its evidence; invoking an existing review skill alone does not establish
that a full target protocol was followed.

### L1 Target: Evidence Handoff With Fingerprinting

Before dispatch, specify exact deliverables, their destinations, verification
commands/tools, and known shortcuts to avoid. The worker returns either
`artifact verified` with fingerprints, or `artifact missing` with the reason;
mark incomplete deliverables partial. Keep the compact verification artifact in
the existing task location:
delivered paths/diff, acceptance-to-evidence mapping, commands and exit/results,
fixtures/environment, failures, and unrun checks. Fingerprint the exact reviewed
inputs: base/head revisions plus a content hash of the delivered patch, including
staged, unstaged, and relevant untracked content; bind the spec, fixtures, and
environment versions to that record. A commit alone is insufficient for WIP.
The lead checks the fingerprint against the actual artifact/diff, inspects the
work, and independently reruns meaningful checks before accepting it. Changed
inputs invalidate affected evidence. A worker's confidence is not verification.

### L2 Target: Blind Duplicate Verification

Use when source accuracy matters, such as research, extraction, or migration
mapping. Establish a source-grounded control/invariant first. Give two agents
identical instructions to perform the same job independently, blind to each
other's output. Each cites every fact's source and checks its own result against
the source/control. A third agent compares both outputs line by line, resolving
every discrepancy against original sources rather than forcing agreement or
using majority vote. The transcript's accounting example adds two more
identically tasked validators of every final record before acceptance; that is
an example-specific extra safeguard. Disclose unavailable independent execution.

### L3 Target: Full Adversarial Audit

1. **Self-audit:** inventory every claim and classify it as measured,
   source-checked, inferred, or assumed. Test unsupported claims or explicitly
   label them guesses, including behavior, scope, tests, and safety claims.
2. **Cold adversaries:** dispatch independent persona reviewers with distinct
   failure-finding briefs. Give them the work and primary sources, not the
   author's self-audit, draft answers/conclusions, desired verdict, or prior
   reviews. No access to each other's findings during this pass.
3. **Source-check objections:** trace each material objection to source and a
   reproducible check. Separate confirmed defects, unresolved questions, and
   unsupported objections; do not accept criticism merely because it is forceful.
4. **Revise and retest:** address supported findings, rerun affected acceptance
   and regression checks, and update the exact artifact/evidence fingerprint.
5. **Brand-new final cohort:** fresh independent reviewers inspect the revised
   work and sources without earlier drafts or conclusions. Report remaining
   uncertainty honestly; neither this cohort nor model agreement grants approval.

## Install And Maintain

Use your checkout path below, for example `$HOME/Repos/matt-matt`.
Install Matt once through the marketplace, not as duplicate standalone copies:

```sh
codex plugin marketplace add mattpocock/skills
codex plugin add mattpocock-skills@mattpocock
```

Copy the add-ons from `migration/skills/` with
their supporting files. This example skips existing installs
for review instead of overwriting them:

```sh
cd "$HOME/Repos/matt-matt" || exit 1
mkdir -p "$HOME/.codex/skills" || exit 1
for skill in matt-matt matt-matt-retro setup-verification maintain-verification statechart brownfield-baseline recall-and-learn devils-advocate summon-council jev-decisions; do
  src="migration/skills/$skill"
  dst="$HOME/.codex/skills/$skill"
  if [ ! -f "$src/SKILL.md" ]; then
    printf 'Missing source; not installed: %s\n' "$src" >&2
  elif [ -e "$dst" ] || [ -L "$dst" ]; then
    printf 'Review existing install before updating: %s\n' "$dst"
  else
    cp -R "$src" "$dst" || exit 1
  fi
done
```

Statechart needs a supported Node, Bun or Deno runtime, Java 11+ and TLC.
Follow its [runtime guide](migration/skills/statechart/references/runtime.md)
to reuse installed tools or configure the local cache. Copy the complete skill
directory, including its executable launcher and supporting files.

Merge [the user AGENTS template](migration/codex-AGENTS.md) into existing
`~/.codex/AGENTS.md`; preserve unrelated instructions and project policies.
Verify the renamed source and installed metadata/references both use
`recall-and-learn`, then retire the stale `context-memory` installation from
skill discovery without deleting its approved memory. Do not leave both active.

Keep the original installed plugin disabled in the user configuration:

```toml
[plugins."tif@tif-local"]
enabled = false
```

Preserve unrelated configuration. Inspect only the project being migrated for
old steering, standalone copies, or hooks; do not install the old SessionStart
workflow or run a legacy sync script that could re-enable it. Start a fresh chat
and verify skill discovery/invocation after changes. Retained legacy adapters
are renamed/kept for compatibility, not claimed tested across hosts.

Refresh upstream separately with `codex plugin marketplace upgrade mattpocock`.
For user-scope add-on updates, diff `migration/skills/<skill>/` against its
installed directory, preserve local edits/back up the target, then merge only
the reviewed changes and revalidate. Recheck the AGENTS merge and stale name
retirement. Neither update path should re-enable the legacy plugin.

When upgrading from the verification setup playbook, install both verification
skills and the updated router together. Retire the old
`matt-matt/playbooks/setup-verification.md` from the installed router after
preserving any local edits.

Install `matt-matt-retro` alongside the updated router when upgrading from
the old `matt-matt/playbooks/retro.md` checklist. The router now opens the
standalone skill for retrospectives and recurring corrections.

Use [the integration fixture runbook](migration/tests/integration/README.md) for
test commands, setup, evidence, and transport limitations. A fixture pass is not
proof of all-host compatibility or that the full L1/L2/L3 target protocols ran.
Preserve source licenses, copyright notices, and provenance, including Matt's
upstream attribution. This harness does not claim authorship of his plugin or
replace its license.

## Existing Sessions And Memory

Use the new checkout path for new work. On this Mac, the old `tif` checkout path
is a compatibility alias. The older `cutiepie` workspace is a real redirect
directory because Codex rejects symlinked writable roots. Reopen `matt-matt` in
the app: its existing window can cache the old workspace path even after native
project registration is updated. Historical references keep their original paths.
Native Codex
history is stored under `~/.codex/sessions/` (or paginated history storage) using
thread identifiers, not a per-repository `tif` filename to rename. Update project
registration and display names through native APIs; preserve historical messages,
thread IDs, approval records, and transcript contents rather than rewriting logs.
For an old CLI chat, resume explicitly in the renamed checkout:

```sh
codex resume <session-id> --cd "$HOME/Repos/matt-matt"
```

Legacy file memory moves to `~/.matt-matt/`, with an old-root compatibility alias.
Keep approved and candidate records separate. Preserve Claude's original session
files; copy only project memory into the new project memory location, checking
for collisions instead of replacing newer files. A fresh chat may ask you to
approve the new checkout path; old hook approval hashes are not transferred.
