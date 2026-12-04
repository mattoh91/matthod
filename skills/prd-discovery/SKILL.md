---
name: prd-discovery
description: Use when starting or updating a matt-matt project; gathers problem statement and stories before story planning.
---

# PRD Discovery

Create or update `.matt-matt/docs/PRD.md`.

## Required Frontmatter

```yaml
---
project_mode: POC
project_context: personal
repo_kind: greenfield
frontend: true
story_dag:          # inter-story dependencies (omit if all stories independent)
  story_002: [story_001]
  story_005: [story_001]
---
```

Use `project-intake` first when these fields are unknown.

## Required Sections

- Problem Statement
- Stories table with stable `story_<nnn>` IDs
- Acceptance Notes for each story
- Non-Goals
- For greenfield frontends only: `## Sitemap` with a non-empty Mermaid route graph

## Greenfield Frontend Contract

When frontmatter says `repo_kind: greenfield` and `frontend: true`, `PRD.md` owns the canonical information architecture in a `## Sitemap` section. Use a versioned Mermaid `flowchart` or `graph` with at least one edge, for example:

````markdown
## Sitemap

```mermaid
flowchart TD
    PublicHome --> SignIn
    SignIn --> Dashboard
    Dashboard --> Settings
```
````

Label routes/screens by user meaning, show auth or role boundaries when relevant, and include every first-release destination. Keep journey details and screen behavior in story specs rather than creating a separate canonical UX document.

For `frontend: false`, omit the sitemap. For brownfield repos, audit and reuse the existing route/navigation structure; update the PRD sitemap only when the current story intentionally changes information architecture.

The sitemap is source of truth even when visual exploration uses local HTML or Penpot. External design links and `.matt-matt/brainstorm/` mockups are supporting evidence, not replacement planning state.

## Story Dependency DAG

Whenever you write or update the stories, also emit the machine-readable
`story_dag` block in the frontmatter — this is what lets the harness schedule
stories in parallel instead of nudging through them one at a time (see
`dag-scheduler`). Do not leave dependencies implicit in prose only.

Infer edges from the acceptance notes: if story B consumes, extends, freezes-a-
contract-for, or "clones the pattern" from story A, add `story_B: [story_A]`. A
foundational spike everything builds on is the root. Keep it acyclic; a story
with no upstream simply has no entry (or `[]`). You can draw the whole planned
graph up front: `check-matt-matt-state.sh` validates that every referenced story is
**declared in the PRD stories table** (a folder need not exist yet) and that the
graph is acyclic — so edges to not-yet-scaffolded stories are fine.

After the user approves PRD stories, use `story-planner`.

## Parked Stories

A story can be designed (ADR, maybe research) before its specs exist. List such
stories in PRD frontmatter `parked_stories: [story_nnn]` — `check-matt-matt-state.sh`
then exempts them from the specs/ADR/contracts structural requirements (present
files are still validated). Remove a story from the list once its specs land.
