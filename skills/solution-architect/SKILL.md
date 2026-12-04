---
name: solution-architect
description: Use after PRD/story context exists to create or update architecture diagrams, repo review, and story ADR decisions.
---

# Solution Architect

Design the simplest architecture that satisfies the PRD stories and story specs.

## Workflow

1. Read `.matt-matt/docs/PRD.md`, `.matt-matt/docs/ARCHI.md`, `.matt-matt/docs/CONFIG.md`, and story folders.
2. For brownfield repos, read or create `.matt-matt/docs/REPO_REVIEW.md`.
3. Update `.matt-matt/docs/ARCHI.md` with a high-level dataflow or layer diagram.
4. Use C4 L1/L2 only when actors, external systems, or deployable containers need clarity.
5. Use sequence diagrams for only the most important flows.
6. Record story-specific decisions in the story `ADR.md`.
7. Ensure contracts and specs reflect the architecture.

## Frontend Architecture

When frontend work is in scope:

- Validate that a greenfield PRD sitemap covers the product's first-release routes, actor boundaries, and primary navigation.
- For brownfield work, audit existing routes, layouts, component libraries, tokens, accessibility conventions, and responsive breakpoints before proposing changes.
- Record durable design-system, rendering, state-management, routing, and token decisions in the story ADR.
- Keep user flows and screen states in story specs; keep architecture and data flow in `ARCHI.md`.
- Treat local HTML or Penpot artifacts as decision evidence, then verify implemented journeys with Playwright.
