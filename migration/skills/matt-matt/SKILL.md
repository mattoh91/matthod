---
name: matt-matt
description: Route a project task to a development playbook or a specialized skill when the user asks matt-matt.
---

# Matt-matt

Match the **requested outcome** to a row below. A bare project idea with no
clear first deliverable starts in Plan. Say which route fits and why.
For a playbook, open the linked file. For a named skill, load its installed
instructions.

On **Investigate**, **Plan**, **Performance** or **Statechart** for an existing
user-facing feature, [look up the affected journey](references/feature-map.md#find-a-journey)
before searching broadly through the repo. Use the recipe to locate the
action to investigate, the flows a plan could affect, or the operation to
benchmark. This lookup is read-only. The selected playbook and the user's
request determine which checks to run. If the map is missing, stale or has
no matching entry, continue with current docs, source and project checks.
Skip the lookup for a new project idea or work unrelated to an existing flow.

Follow the selected route and report the evidence and any skipped or
blocked checks. Honor the user's named skill, existing decisions and delivery
boundary. Supporting state analysis below can serve the selected route.
Take a second delivery route only if the user requested both outcomes or the
task changes.

| What the user wants | Playbook or skill |
| --- | --- |
| An explanation or comparison, including why a defect occurs | [Investigate](playbooks/investigate.md) |
| A decision, design or plan before building | [Plan](playbooks/plan.md) |
| Recover status, hand off or continue approved work | [Resume](playbooks/resume.md) |
| Introduce or intentionally change behavior | [Build](playbooks/build.md) |
| Fix incorrect behavior, a crash or a functional regression | [Bug fix](playbooks/bug-fix.md) |
| Change structure while preserving behavior | [Refactor](playbooks/refactor.md) |
| Diagnose slowness or improve a measured performance target | [Performance](playbooks/performance.md) |
| Model a lifecycle or protocol, draw its statechart, or check its transition rules | `$statechart` |
| Assess a patch, PR, risk or design; findings are the deliverable | [Review](playbooks/review.md) |
| Draft a PR description from the actual change | [Draft a PR](playbooks/pr-draft.md) |
| Learn from a session or prevent a mistake the user keeps correcting | `$matt-matt-retro` |
| Create a reusable project verifier and feature map, or add requested coverage | `$setup-verification` |
| Audit or refresh an existing verifier and feature map against the running app | `$maintain-verification` |
| Find out whether changing a playbook improves agent behavior | [Evaluate a playbook](playbooks/evaluate-playbook.md) |

“Explain this crash”, “fix this crash”, and “review my fix” use different
playbooks. “How do I verify this export?” asks for guidance. “Check whether
our verification recipes still work” requests maintenance. If no route fits,
take the smallest direct path to the requested result.

A retrospective through this router uses `$matt-matt-retro`. Honor an explicit
request for Matt Pocock's own `retro` when the user names that version.

## State transitions

During planning, investigation, debugging, implementation, refactoring or
review, use `$statechart` when correctness depends on event order, retries,
cancellation, concurrent actors or reaching an invalid or stuck state.
Name the question a small model will answer, ground it in the relevant
source and requirements, then return its findings to the selected playbook.
For a static-only request, follow its execution boundary and label the
model unchecked. For a code defect, replay a counterexample against the
real code before treating it as confirmed. A simple screen layout, task
checklist or isolated calculation can follow its playbook directly.

## When to suggest a skill

During planning, implementation or takeover, use the request and the relevant
repo instructions, approved work and checks to identify the next useful step.

- **Scope is fuzzy.** If open choices about the user, first journey or success
  criteria would lead to materially different builds, suggest `$grill-with-docs`
  and name the decision it would settle. For one small gap, ask the focused
  question. Reuse decisions already settled in the spec or ticket.
- **Work needs tracking.** If the user wants tickets, or several pieces need
  separate owners or tracked dependencies, check the project's tracker and
  triage conventions. Use existing instructions wherever they live. Suggest
  `$setup-matt-pocock-skills` only when a convention needed for this work is
  missing, and say which one. A small standalone change can proceed directly.
- **A user journey works.** On takeover or once a build first succeeds through
  a real entry point, check for the affected app's reusable verifier and feature
  map, including documented equivalents. If either is missing, suggest
  `$setup-verification` to capture the demonstrated journey and reuse what
  exists. A planned flow or passing unit test alone is too early.

Offer the timely suggestion in plain language with the skill name and the
project evidence. A reply such as “yes” to the offer requests that skill.
Carry on with work already authorized. Revisit suggestions when the project
reaches a new milestone, and respect a previous decline.

Use installed skills for their specialties. Matt's explicit-only workflows
(such as `grill-with-docs`, `to-spec`, `to-tickets`, `implement`, `implement-spec`
and `retro`) run when the user requests them. Otherwise carry out the selected
checklist with the available skills. State any material missing capability.
Routing grants no permission to publish, merge, touch production, call an
external service with private data, or promote durable memory.
