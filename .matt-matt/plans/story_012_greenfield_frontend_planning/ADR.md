# Story 012 ADR

## ADR-001: Versioned Frontend Planning Without A New Canonical Artifact

Status: Accepted

Problem:

- Greenfield frontend planning can proceed without an explicit route model, leaving agents to invent navigation during implementation.
- A mandatory external design tool would add cost, credentials, and state that later sessions cannot reliably retrieve.
- Mockup approval alone does not prove that the implemented user journey works or remains regression-safe.

Decision:

- Every greenfield PRD explicitly declares `frontend: true` or `frontend: false`.
- A greenfield frontend keeps its canonical sitemap as a Mermaid route graph in `PRD.md`.
- Existing artifacts retain distinct ownership: PRD for information architecture, story ADR for durable design decisions, and story specs for flows, states, responsive behavior, accessibility, and executable checks.
- Use local HTML as the default visual exploration medium.
- Offer Penpot as an optional free/open-source collaborative alternative to Figma.
- Require Playwright evidence for critical implemented browser journeys.

Consequences:

- Frontend scope and navigation omissions fail the state gate before implementation.
- The harness gains UX rigor without restoring a redundant global plan or adding `UX.md`.
- External design work remains useful supporting evidence without becoming the only source of truth.

Research:

- Penpot publishes a free plan and open-source/self-hosted options: https://penpot.app/pricing
- Penpot documents an official MCP integration and secret-key handling: https://help.penpot.dev/mcp/
- Playwright documents screenshot comparison through `toHaveScreenshot()`: https://playwright.dev/docs/test-snapshots

Rejected Options:

- Require Figma or Penpot for every frontend story: too much ceremony and external state for small or solo work.
- Add a canonical `UX.md`: duplicates PRD, ADR, and story-spec ownership.
- Treat approved mockups as validation: they cannot replace tests against the implemented application.
