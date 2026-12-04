---
name: requesting-code-review
description: Use after implementing a story spec or before merge to review work against specs, contracts, tests, and acceptance checks.
---

# Requesting Code Review

Dispatch an independent, review-only reviewer through `multi-agent-adapter` after
the final diff stabilizes and before a PR is created. The lead owns the final
verdict. With `MATT_MATT_REVIEW_MODEL=auto`, use a lead-equivalent reviewer for full,
security-sensitive, migration, data-loss, or cross-cutting work; use a cheaper
capable reviewer only for narrow low-risk changes.

Give the reviewer **wider context than the builder had** — that widened view is
where a reviewer's advantage comes from. Builders search for something that works
and stop when it does; reviewers hunt for the input that breaks it. A reviewer
handed only the builder's brief re-approves the builder's blind spots.

## Reviewer Packet

Include (a superset of the builder's packet):

- implemented spec path (content whole, not summarized)
- the PRD story row and acceptance notes the spec was distilled from (verbatim)
- story plan and ADR
- contracts.json excerpt
- changed files
- tests run
- acceptance checks run
- base/head diff range when available
- model tier and an explicit `review_only: true` integration rule

Ask the reviewer to verify:

- implementation satisfies the **PRD story's acceptance notes**, not just the
  spec distilled from them — the spec may have silently dropped a requirement
- contracts were honored
- acceptance checks were actually run before `passes: true`
- `completed: true` is justified
- at least one deliberate attempt to break it: twin records competing for the
  same slot, denied permissions, boundary counts, empty sets — not a re-run of
  the builder's green tests, which encode the builder's understanding
- user-facing text is treated like an API: every option, offer, or claim it
  makes traces to a code path that actually honors it
- no unrelated scope was added
- docs/config/ADR updates are sufficient

For `full`-weight stories, use `devils-advocate` as the review lens.

## Mandatory Pre-PR Review Matrix

Every review must cover all four lenses. For each lens, return findings with
file/line or command evidence, or a reasoned `not_applicable`. Omitting a lens or
saying only "looks fine" fails the gate.

1. **Security**: trust boundaries; authentication/authorization; input/output
   validation; injection and unsafe execution; secrets; dependency/supply-chain
   risk; privacy/data exposure; migration, reingestion, external-write, rollback,
   and other side-effect safety.
2. **Algorithms and data structures**: correctness of structure/algorithm choice;
   worst-case time and memory; concurrency/ordering; boundary sizes; unnecessary
   copying; and whether a simpler structure gives the same guarantees.
3. **Analytics and data efficiency**: query plans and indexes; N+1 or repeated
   scans; batching, pagination, caching, and column/field pruning; serialization
   and network volume; telemetry cardinality/cost; pipeline rereads, recomputes,
   reingestion, and data freshness behavior.
4. **Overengineering**: speculative abstractions; premature generality;
   unnecessary dependencies, configuration, state, layers, or files; duplicated
   ownership; and the smallest design that still preserves requirements,
   security, operability, and proven extension needs.

Return findings first, ordered Critical, Important, Suggestion, then the four
lens verdicts and verification gaps. Critical and Important findings block PR
submission. After fixes materially change the diff, rerun every affected lens;
security-sensitive changes may not be self-reviewed by their implementation
worker.
