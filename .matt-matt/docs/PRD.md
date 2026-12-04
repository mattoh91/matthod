---
project_mode: MVP
project_context: personal
repo_kind: brownfield
story_dag:
  story_009: [story_008]
  story_010: [story_008, story_009]
  story_011: [story_006]
  story_012: [story_006]
  story_013: [story_006]
---

# matt-matt Product Requirements

## Problem Statement

matt-matt is a personal SWE harness that should turn a user's plain-language build request into story-scoped ADRs, specs, contracts, implementation, documentation, and cleanup without redundant state files.

The harness should guide agents through one current path:

1. Capture product intent and stories in `PRD.md`.
2. Create one `.matt-matt/plans/story_<nnn>_<slug>/` folder per story.
3. Draft story specs with machine-readable frontmatter and high-level acceptance checks.
4. Design `contracts.json` after specs are drafted.
5. Build incomplete specs with TDD, integration/e2e verification, documentation, cleanup, and state refresh.

## Users

- Primary user: a developer using Claude Code, Codex, Cursor, Copilot, Gemini, or another agent host.
- Secondary user: a fresh agent session or subagent that must resume without hidden conversation context.

## Stories

| ID | Story | Acceptance Notes |
| --- | --- | --- |
| story_001 | As a developer, I want matt-matt to replace global completion state with story-local ADRs, specs, and contracts. | The state checker validates `.matt-matt/plans/story_*/ADR.md`, `contracts.json`, and `specs/spec_*.md`; story specs own completion. |
| story_002 | As a developer, I want a new session to detect greenfield/brownfield and personal/Heineken context before planning. | Brownfield projects get repo review and architecture diagrams; Heineken projects get Brewery client and Atlassian/Confluence workflow prompts. |
| story_003 | As a developer, I want story specs to be subagent-ready. | Each spec documents completion state, dependencies, contracts, TDD expectations, and functional/style acceptance checks in frontmatter. |
| story_004 | As a developer, I want contracts designed after specs exist. | `contract-designer` writes `contracts.json`, aligns spec contract references, and validates missing/extra inputs and outputs before build. |
| story_005 | As a developer, I want end-session documentation and cleanup. | The harness updates docs, prepares/publishes Heineken Confluence docs with approval, removes stale state, and refreshes memory/preamble. |
| story_006 | As a developer, I want the harness streamlined around a Socrates, Plato, and Aristotle workflow with approval-gated self-improving memory and a new cute brand. | Redundant planning ownership is reduced, commands and hooks map clearly to requirements, research-driven design, empirical validation, closeout, and memory promotion, and rename options are reviewed before namespace migration. |
| story_007 | As a developer, I want an opt-in slide-deck output from the documentation skill that renders a polished, value-oriented HTML presentation with a verified architecture diagram. | A dedicated `/deck` command produces a `docs/ppt/deck.html` styled with `ui-ux-pro-max`, embedding a hand-authored draw.io architecture SVG; a Playwright neatness gate verifies the diagram before the deck is accepted; the deck stays opt-in (`/finish` and `/document` never generate it) and ARCHI.md remains the canonical markdown source. |
| story_008 | As a developer, I want planning weight to scale with the deliverable so small stories aren't buried in ceremony. | A story-level `weight: spike \| full` field (in spec frontmatter, default `full`); at `spike` weight `check-matt-matt-state.sh` makes `ADR.md` and `contracts.json` optional; weight is auto-inferred from `project_mode` + story shape and stated for one-line override, not hand-assigned. |
| story_009 | As a developer, I want matt-matt to schedule independent stories in parallel instead of nudging me through them one at a time. | Machine-readable story-level `depends_on` (in PRD frontmatter); a DAG scheduler dispatches every ready story (deps complete) to its own subagent running `/plato → /aristotle → verify`, serializing dependents; spike stories auto-advance, full stories stay gated; a thin Mermaid `docs/dag.md` + terminal board visualize live state. |
| story_010 | As a developer, I want the planning affordances dogfooding surfaced, so the checker fits how planning actually happens. | Richer acceptance-check `category` vocabulary (functional/integration/e2e/style/security); content-hash contract staleness (not mtime); `parked` stories exempt from the specs requirement; first-class cross-story/upstream contract references (validated, not silently ignored); `repo_map` + a warning when `.matt-matt/` is un-versioned; a completion rollup on the summary line. |
| story_011 | As a developer, I want matt-matt to automatically use the lead model for planning and integration, delegate bounded execution to cheaper capable workers with complete task packets, and run a consistent risk review before PR submission. | The lead owns decomposition, worker selection, context-rich instructions, integration, and final evidence without requiring repeated user prompting; every pre-PR review explicitly covers security, algorithms/data structures, analytics/data efficiency, and overengineering, with findings or a reasoned not-applicable result for every lens. |
| story_012 | As a developer planning a greenfield frontend, I want matt-matt to require a versioned sitemap and executable UX evidence without requiring Figma. | Greenfield PRDs explicitly classify frontend scope; frontend projects include a Mermaid sitemap, story specs capture flows/states/responsive/accessibility behavior, local HTML is the default visual tool, Penpot is optional, and Playwright validates critical journeys. |
| story_013 | As a developer fixing a bug, I want matt-matt to isolate the smallest failing process boundary and replay one deterministic input during repair instead of repeatedly running broad suites. | `/debug` localizes the defect, records a story-local Bug Reproducer Contract when applicable, proves red with one focused command, repeats that command unchanged during repair, and widens once through module, integration, original-scenario, and full-regression gates. |

## Success Criteria

- No active matt-matt instructions point agents to stale planning surfaces outside the current story-folder model.
- `scripts/check-matt-matt-state.sh .` validates story specs, contracts, ADRs, dependencies, and completion flags.
- `SessionStart` injects PRD, story state, active story ADRs/specs/contracts, architecture, config, and memory.
- `/brainstorm` creates PRD stories and story folders, then runs contract design before implementation approval.
- `/build` scans incomplete specs and implements the next valid story/spec work.
- End-session skills run documentation and cleanup before state refresh.
- Research-dependent specs record current evidence from primary docs, GitHub repositories, arXiv papers, and security references before implementation choices are accepted.
- Memory self-improvement is staged with provenance, security review, and user approval before it mutates durable memory, skills, tests, or docs.
- Build work defaults to lead-owned planning and integration with bounded execution delegated to cheaper capable workers when the host supports it.
- PR submission is gated by explicit security, algorithms/data-structures, analytics/data-efficiency, and overengineering review evidence.
- Greenfield frontend planning is blocked until PRD information architecture and story-level UX/e2e evidence are explicit, without adding another canonical plan file.
- Bug-fix iterations use a deterministic boundary reproducer before broader verification, with migrations, reingestion, external writes, and cleanup captured as input state rather than hidden side effects.

## Non-Goals

- Maintaining a separate global feature list.
- Maintaining a global implementation plan.
- Preserving old plan/spec document locations.
- Publishing Heineken Confluence pages without explicit user approval.
- Automatically applying self-improvement memories, skill changes, or namespace renames without user review.
