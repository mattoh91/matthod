---
name: review
description: Use when PR, branch, ticket, or code review feedback needs to be addressed against matt-matt story specs.
---

# Review

Use this for proactive pre-PR review or incoming review feedback without scope creep.

## Inputs

- Current branch and git status
- Review comments or PR/ticket source
- `.matt-matt/docs/PRD.md`, `ARCHI.md`, and `CONFIG.md`
- Relevant story `ADR.md`, `contracts.json`, and specs

## Workflow

1. For proactive review, use `requesting-code-review` and its mandatory four-lens pre-PR matrix after the diff stabilizes.
2. Group findings/comments by concern.
3. Map each concern to a story spec or mark it out of scope.
4. Fix one concern at a time.
5. Run focused tests and affected spec acceptance checks.
6. Rerun affected review lenses after material fixes.
7. Update spec frontmatter only when verification passes.
8. Update story ADR/config/contracts only if the review changes decisions or schemas.
9. Run documentation, cleanup, and update-state.

Do not self-approve, merge, or publish external docs without user approval.
