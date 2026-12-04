---
name: component-functional-testing
description: Use to define or verify spec acceptance checks and component tests for matt-matt story specs.
---

# Component Functional Testing

Testing evidence is attached to specs.

## Rules

- Each spec must have at least one `acceptance_checks` entry.
- Functional checks prove user/system behavior.
- Style checks prove UI/UX requirements.
- TDD unit tests are described in the spec body and implemented before code.
- Set `acceptance_checks[*].passes: true` only after running the described check.
- Set `completed: true` only after every acceptance check passes.
- Frontend specs must test the critical user journey and the relevant loading, empty, error, permission, responsive, and accessibility states.
- Use Playwright for browser-visible e2e paths and screenshot assertions where visual regression matters; do not substitute a mockup approval for implementation evidence.

For frontend acceptance checks, name the route, viewport, user role, starting data state, action, and visible outcome. Cover migration, reingestion, cache invalidation, external calls, or other side effects in setup and cleanup when they can affect repeatability.

At least one `e2e` acceptance check is required for a critical browser journey unless the spec explains why Playwright cannot exercise it. Component tests may cover state permutations, but completion still depends on the user-visible path.

If checks are too vague to execute, update the spec before implementation.
