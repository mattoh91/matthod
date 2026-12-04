# matt-matt Architecture

```mermaid
flowchart TD
    U["User build request"] --> P[".matt-matt/docs/PRD.md stories"]
    P --> I["project-intake detects greenfield/brownfield and personal/Heineken"]
    I --> S[".matt-matt/plans/story_*/specs/spec_*.md"]
    S --> C["contract-designer writes contracts.json"]
    C --> V["check-matt-matt-state validates specs, dependencies, and contracts"]
    V --> L["Lead plans execution and assembles task packets"]
    L --> W["Cheaper capable workers implement bounded tasks"]
    W --> T["Lead integrates + reruns TDD and acceptance gates"]
    T --> D["documentation step"]
    D --> H{"Heineken project?"}
    H -->|yes, approved| CF["Confluence GenAILab documentation"]
    H -->|no or not approved| LD["local docs"]
    CF --> CL["cleanup"]
    LD --> CL
    CL --> R["Pre-PR risk review matrix"]
    R --> US["update-state + memory refresh"]
```

## Components

| Component | Responsibility | Inputs | Outputs |
| --- | --- | --- | --- |
| `project-intake` | Detect greenfield/brownfield and personal/Heineken context. | Repo files, git remote, user confirmation. | Scaffold choice, repo review, Heineken setup tasks. |
| `prd-discovery` | Convert the user's idea into PRD stories. | User prompt and repo context. | `.matt-matt/docs/PRD.md`. |
| `story-planner` | Create story-local ADRs and draft specs. | PRD stories, architecture, config, repo review. | `.matt-matt/plans/story_*/ADR.md` and `specs/spec_*.md`. |
| `contract-designer` | Design story contracts after specs are drafted. | Story specs. | `contracts.json` and patched spec contract references. |
| `check-matt-matt-state.sh` | Mechanically validate story state. | `.matt-matt/docs/*`, `.matt-matt/plans/story_*/*`. | State report and exit code. |
| `/socrates` | Gather requirements and unresolved decisions. | User request, repo state, existing matt-matt state. | PRD stories and open questions. |
| `/plato` | Research and design consequential choices. | PRD stories, repo context, current public evidence when needed. | ADR decisions, specs, contracts, architecture updates. |
| `/aristotle` | Implement with empirical validation. | Approved story state, specs, contracts, codebase. | Code changes, tests, acceptance check updates, completed specs. |
| `/finish` | Close out a session. | Implemented specs, git diff, docs, state checker output. | Documentation, cleanup, state audit, memory candidates. |
| `memory-review` | Promote only approved learning. | `CANDIDATES.jsonl`, user approval, verification command. | Durable memory/failure entries or explicit manual patch tasks. |
| `build` | Compatibility entrypoint for implementing incomplete specs. | Valid story state, specs, contracts, codebase. | Code changes, tests, acceptance check updates, completed specs. |
| `multi-agent-adapter` | Select lead/worker/reviewer tiers and preserve complete task-packet context across hosts. | Approved specs, PRD story, ADR, contracts, repo context, host capabilities. | Self-contained worker/reviewer packets and inline fallback. |
| `requesting-code-review` | Run the mandatory pre-PR risk matrix after the final diff stabilizes. | Final diff, story artifacts, tests and acceptance evidence. | Findings-first security, algorithms/data-structures, analytics/data-efficiency, and overengineering verdicts. |
| `documentation` | Produce local or Heineken docs. | PRD, specs, contracts, architecture, research, decisions. | Local docs or approved Confluence page draft/publish. |
| `cleanup` | Remove stale/orphaned state and refresh memory. | Git diff, story state, generated files. | Clean state report, refreshed memory/preamble. |

## Target Workflow: Story 006

```mermaid
flowchart TD
    U["User idea or change request"] --> S["/socrates: intake and requirements Q&A"]
    S --> P["PRD story and unresolved questions"]
    P --> L["/plato: research, architecture, ADR, specs, contracts"]
    L --> V["check-matt-matt-state planning gate"]
    V --> A{"User approves implementation?"}
    A -->|yes| R["/aristotle or /build: TDD and e2e validation"]
    R --> F["/finish: docs, cleanup, state refresh"]
    F --> M["Memory review: stage lessons and skill/test/doc improvements"]
    M --> AP{"User approves promotion?"}
    AP -->|yes| D["Durable memory, skills, tests, or docs updated"]
    AP -->|no| X["Candidate remains pending or is discarded"]
    D --> N["Next SessionStart injects curated context"]
    X --> N
```

Story 006 keeps the current story-scoped state model but makes the user-facing flow easier to remember:

| Phase | Command Intent | Primary Artifact Owners |
| --- | --- | --- |
| Socrates | Ask only unresolved questions and capture requirements. | `PRD.md` plus story open questions. |
| Plato | Research current options and design the solution. | Story `ADR.md`, specs, and `contracts.json`. |
| Aristotle | Prove behavior with tests and acceptance checks. | Tests, Playwright/e2e evidence, spec `passes`, and spec `completed`. |
| Finish | Document, clean, refresh state, and stage learning. | Docs, cleanup report, memory candidates, and preamble. |

## Diagram Guidance

- Use a high-level dataflow or layer diagram for most projects.
- Add C4 L1/L2 only when external actors/services or deployable containers need explicit boundaries.
- Add sequence diagrams only for the most important flows.
- Prefer draw.io-compatible XML or Mermaid source for durable architecture docs.
