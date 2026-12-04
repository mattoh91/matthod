---
story_id: story_012
spec_id: spec_001
title: Greenfield frontend planning contract
completed: true
depends_on: []
contracts:
  provides:
    - matt-matt.frontend.planning_contract
  consumes: []
acceptance_checks:
  - id: check_001
    category: functional
    description: Greenfield repos explicitly classify frontend scope and frontend projects provide a non-empty Mermaid sitemap.
    steps:
      - "Step 1: Run tests/matt-matt-state/test-check-matt-matt-state.sh."
      - "Step 2: Verify missing frontend classification fails for greenfield fixtures."
      - "Step 3: Verify frontend true fails without a route graph and passes with one."
    passes: true
  - id: check_002
    category: integration
    description: matt-matt planning guidance keeps frontend UX evidence in PRD, ADR, and story specs with local HTML, optional Penpot, and Playwright.
    steps:
      - "Step 1: Run tests/story-flow/test-story-flow-contract.sh."
      - "Step 2: Run tests/scaffolding-repo/test-scaffold-contract.sh."
      - "Step 3: Verify sitemap, UX-state, visual-tool, credential, and browser-evidence assertions pass."
    passes: true
---

# Greenfield Frontend Planning Contract

## Implementation Notes

- Extend project intake and PRD discovery with explicit greenfield frontend classification.
- Gate `frontend: true` greenfield PRDs on a non-empty Mermaid `## Sitemap`.
- Keep brownfield projects backward compatible while requiring changed frontend stories to name existing navigation and design-system constraints.
- Extend story planning, architecture, and functional-testing guidance with UX flows, states, responsive behavior, accessibility, side effects, and Playwright evidence.
- Document local HTML as the default visual option and Penpot as an optional collaborative alternative.

## TDD Unit-Test Plan

- Prove the checker rejects unspecified, missing, and empty frontend planning state before changing production logic.
- Prove valid frontend and non-frontend greenfield fixtures pass.
- Add static skill/scaffold contract assertions before changing planning guidance.

## Breaking Inputs

- Greenfield API-only project that should not be forced to add a sitemap.
- Greenfield frontend PRD with a heading but no route edge.
- Brownfield frontend project without historical matt-matt frontend metadata.
- Penpot workspace that becomes unavailable or whose MCP key is missing.
- Browser journey with migrations, reingestion, cache invalidation, or external-write side effects.

## Integration / E2E Expectation

A new greenfield frontend session records its route graph before story approval; the resulting specs name critical user journeys and Playwright evidence so later implementation can demonstrate that previously working behavior remains working.

## Owned Files

- `scripts/check-matt-matt-state.sh`
- `tests/matt-matt-state/test-check-matt-matt-state.sh`
- `tests/matt-matt-fixtures.sh`
- `skills/scaffolding-repo/template/.matt-matt/docs/PRD.md`
- `skills/project-intake/SKILL.md`
- `skills/prd-discovery/SKILL.md`
- `skills/brainstorming/SKILL.md`
- `skills/brainstorming/visual-companion.md`
- `skills/story-planner/SKILL.md`
- `skills/solution-architect/SKILL.md`
- `skills/component-functional-testing/SKILL.md`
- `skills/using-matt-matt/SKILL.md`
- `README.md`

## Out Of Scope

- Installing or hosting Penpot.
- Creating product-specific mockups for matt-matt itself.
- Requiring a new canonical UX artifact.
