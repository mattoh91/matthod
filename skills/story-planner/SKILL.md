---
name: story-planner
description: Use after PRD stories exist to create .matt-matt/plans/story_<nnn>_<slug>/ ADR, draft specs, and then hand off to contract-designer.
---

# Story Planner

Create story-local planning folders from `PRD.md`.

## Output Shape

For each story:

```text
.matt-matt/plans/story_001_short_slug/
  ADR.md
  contracts.json
  specs/
    spec_001_component_or_flow.md
    spec_002_component_or_flow.md
```

Draft specs before designing contracts. `contracts.json` may start empty or placeholder only during drafting, but planning is not complete until `contract-designer` writes the real file and `scripts/check-matt-matt-state.sh .` passes.

**Right-size to the story's weight (see `using-matt-matt` → Story Weight).** At `spike` weight, emit the lean shape: one spec with `weight: spike` in its frontmatter and inline acceptance checks, **no ADR.md, no contracts.json** (the state checker relaxes both) — hand off straight to build. The full output shape above applies at `full` weight, where ADR and cross-spec contracts earn their keep. Infer weight from `project_mode` + story shape and state it; do not force a spike through full ceremony.

## ADR Requirements

Each story folder has one `ADR.md`.

Record:

- story goal and scope
- implementation sequence when it is not obvious from spec dependencies
- library/module/tool choices
- algorithms and data structures
- design patterns
- contract-shape decisions
- research tasks and conclusions
- important rejected options
- POC/MVP compromises
- documentation and cleanup closeout notes

## Distillation Fidelity

A spec is a distillation of a PRD story, and distillation is where load-bearing
words get dropped — everyone downstream (builders, reviewers) works from the spec,
so an omission here is built and approved faithfully. Rules:

- Carry every requirement from the PRD story's acceptance notes into some spec;
  quote load-bearing phrases verbatim rather than paraphrasing them.
- Every number, count, or limit names exactly what it counts ("documents the
  user pinned", not "the pin count") — an ambiguous referent becomes wrong code
  and a wrong user-facing message.
- If a requirement is deliberately deferred, say so in the spec body; never drop
  it silently.

## Spec Frontmatter

Each spec must include:

```yaml
---
story_id: story_001
spec_id: spec_001
title: Short title
completed: false
depends_on: []
contracts:
  provides: []
  consumes: []
acceptance_checks:
  - id: check_001
    category: functional
    description: High-level e2e or integration outcome this spec must satisfy.
    steps:
      - "Step 1: Do the setup or navigation."
      - "Step 2: Perform the action."
      - "Step 3: Verify the expected result."
    passes: false
---
```

Specs should also include body sections for:

- implementation notes
- research findings when libraries, modules, tools, databases, vector stores, ML algorithms, or frameworks are involved
- design pattern, algorithm, and data-structure guidance
- TDD unit-test plan
- breaking inputs the implementation must survive (twin records with identical
  attributes, denied permissions, mismatched counts, empty sets) — named at
  planning time so the builder's tests cannot share the builder's blind spot
- natural-language integration/e2e expectation, especially when both backend and frontend are involved
- owned files, allowed files, and out-of-scope files

## Frontend Experience Contract

For any spec that creates or changes a frontend, include a `## Frontend Experience Contract` body section with:

- routes/screens and their link to the PRD sitemap
- ordered user flows, entry points, exits, and role/auth boundaries
- success plus loading, empty, error, and permission states
- responsive behavior at the supported viewport classes
- keyboard, focus, semantics, contrast, reduced-motion, and other relevant accessibility behavior
- existing design-system components and token provenance for brownfield work, or the approved visual direction and tokens for greenfield work
- approved visual evidence: local HTML by default, with a Penpot link/export only when higher-fidelity collaboration is useful
- Playwright journeys and screenshot assertions for critical paths, including the user-visible regression being protected

Do not create a separate canonical UX plan. The PRD owns information architecture, the story ADR owns durable design-direction or token decisions, and specs own flows, states, responsive behavior, accessibility, and executable evidence.

For a greenfield frontend, refuse to mark planning complete until `PRD.md` has the required Mermaid sitemap. For brownfield frontend work, name which existing navigation and design-system conventions remain binding.

## Parallelization

Write specs so subagents can work safely:

- explicit dependencies
- non-overlapping file scopes
- contract IDs for every data exchange
- input args and return schemas for functions
- API request/response schemas for endpoints
- event/message schemas for async boundaries
- UI state/props schemas where relevant

## Handoff

After specs are drafted, immediately use `contract-designer`. Planning is not complete until the story state checker passes.
