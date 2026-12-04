---
name: multi-agent-adapter
description: Use whenever matt-matt dispatches subagents, reviewers, implementers, or parallel workers across Claude Code, Codex, Cursor, Copilot, Gemini, or unknown hosts.
---

# Multi-Agent Adapter

Use this skill as the runtime dispatch contract for story specs.

## Task Packet

Every dispatched task packet includes:

- Model tier: `lead`, `worker`, or `reviewer`, plus the selected host model when explicit selection is supported.
- Role: implementer, reviewer, explorer, debugger, or custom role.
- Goal: one concrete spec or review outcome.
- Scope: allowed files, symbols, contracts, and behavior.
- Out of scope: what not to touch.
- Context: the spec file whole, the PRD story row it implements (verbatim), contracts, ADR decisions, config, failing tests, review comments.
- Inputs: contract schemas, function args, API payloads, UI state/props, external payloads.
- Instructions: ordered execution steps, required skills, TDD order, and tool or edit restrictions.
- Success criteria: acceptance criteria quoted verbatim, including what evidence proves each criterion.
- Output contract: exact response format.
- Gates: TDD tests, acceptance checks, lint/typecheck/build commands.
- Side effects: migrations, reingestion, external writes, destructive actions, cleanup, and approval boundaries.
- Return evidence: files changed, commands run with results, unresolved risks, and follow-up work.
- Integration rules: whether the worker may edit files or report only.

Workers must not rely on hidden conversation history.

## Packet Fidelity

Distilling context into a packet is where load-bearing words get dropped. Rules:

- Pass the spec file content whole, never a summary of it. A worker built from a
  summary faithfully builds the summary's omissions.
- Quote acceptance criteria and contract fields verbatim from the spec; do not
  paraphrase them into the packet.
- Every number, count, or limit in a packet names exactly what it counts
  ("documents the user pinned", not "the pin count") — ambiguous referents become
  wrong code.
- A reviewer's packet must be a superset of the builder's packet, adding the PRD
  story row and ADR decisions. A reviewer graded only against the builder's brief
  inherits the brief's omissions and approves the wrong thing.

## Default Delegation Policy

Do not wait for the user to repeat "plan with the strong model, then use cheaper
subagents." Unless `MATT_MATT_DELEGATION_MODE=inline`, the current lead automatically:

1. Reads the approved story artifacts and plans the execution order.
2. Decomposes work into bounded tasks with explicit packet fields.
3. Delegates dependency-ready tasks to the cheapest capable worker below the
   lead tier when the host exposes worker dispatch and model selection.
4. Inspects returned diffs and evidence, integrates across tasks, reruns gates,
   and owns the final completion claim.

Good worker tasks are narrow implementation slices, focused tests, mechanical
refactors, bounded repository research, and documentation updates with explicit
inputs and outputs. Keep requirements interpretation, architecture, ambiguous
debugging, cross-cutting integration, security-sensitive decisions, destructive
migrations/reingestion, and final verification with the lead. If no cheaper
model is capable, use a lead-equivalent worker or run inline; do not degrade a
task merely to satisfy delegation.

Model names are host configuration, not matt-matt policy. `MATT_MATT_WORKER_MODEL` may name
a host-supported model; `auto` means cheapest capable below the lead. Review
selection follows `MATT_MATT_REVIEW_MODEL`: full-weight, security-sensitive, migration,
or cross-cutting work gets an independent lead-equivalent reviewer by default.
When a host cannot select models, use its worker default and preserve the same
packet and lead-owned integration contract.

## Host Mapping

| Host | Adapter Behavior |
| --- | --- |
| Claude Code | Use native `Task` with named agent types and the configured worker/reviewer model when available. |
| Codex | Use generic workers when multi-agent support is available; include named-agent prompt content and capability tier in the message, and select a model only when the host exposes that control. |
| Cursor | Run inline using the same packet. |
| Copilot CLI | Run inline unless a reliable worker surface is explicitly available. |
| Gemini CLI | Run inline. |
| Unknown host | Prefer inline fallback. |

## Parallel Dispatch

Dispatch multiple workers only when:

- specs are dependency-ready
- file scopes do not overlap
- contract providers/consumers are clear
- parent session can integrate results

After workers return, run integration gates and update specs only after checks pass.
