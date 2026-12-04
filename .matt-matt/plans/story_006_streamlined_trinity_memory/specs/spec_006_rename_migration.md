---
story_id: story_006
spec_id: spec_006
title: Cute rename and namespace migration
completed: true
depends_on:
  - spec_001
  - spec_002
  - spec_005
contracts:
  provides:
    - matt-matt.rename.migration_plan
  consumes:
    - matt-matt.artifact_authority.matrix
    - matt-matt.trinity.workflow
    - matt-matt.learning.candidate_schema
acceptance_checks:
  - id: check_001
    category: functional
    description: User selects a new brand before namespace changes.
    steps:
      - "Step 1: Present the rename shortlist with CLI prefix, memory path, plugin id, and package-name implications."
      - "Step 2: Record the selected name in story ADR."
      - "Step 3: Verify no code namespace changes occur before approval."
    passes: true
  - id: check_002
    category: functional
    description: Namespace migration updates all public and internal surfaces together.
    steps:
      - "Step 1: Search for matt-matt/matt-matt across manifests, docs, skills, hooks, commands, tests, package metadata, and memory paths."
      - "Step 2: Apply the selected rename with compatibility notes or aliases where needed."
      - "Step 3: Run static JSON, shell, compiler, state, scaffold, adapter, and story-flow tests."
    passes: true
---

# Cute Rename And Namespace Migration

## Implementation Notes

The user selected matt-matt. The namespace appears in:

- `.matt-matt/` active state paths
- `~/.matt-matt/memory/`
- command descriptions
- skills and skill names
- hooks and scripts
- plugin manifests
- package metadata
- README/install docs
- tests and fixtures
- sync scripts

Migration should happen in one broad slice because partial renames are easy to miss.

## Research Findings

No external research is required before presenting options. Namespace availability can be checked after the user narrows the shortlist.

## Rename Decision

| Surface | New Value |
| --- | --- |
| Brand | matt-matt |
| CLI/plugin namespace | `matt-matt` |
| Active state root | `.matt-matt/` |
| Durable memory root | `~/.matt-matt/memory/` |
| Core orientation skill | `using-matt-matt` |
| State checker | `scripts/check-matt-matt-state.sh` |

## Design Guidance

Prefer names that are easy to type, not embarrassing in enterprise repos, and unlikely to collide with common package managers or binaries.

## TDD Unit-Test Plan

- Add a rename coverage test that scans known surfaces for old and new namespace expectations.
- Run existing plugin sync, compile, state, scaffold, story-flow, shell syntax, and JSON parse checks.

## Integration / E2E Expectation

After migration, a fresh install should expose the new brand while existing users get a clear compatibility path or migration note.

## Owned Files

- `README.md`
- `docs/INSTALL.md`
- `docs/README.*.md`
- `skills/**`
- `commands/**`
- `hooks/**`
- `scripts/**`
- `tests/**`
- plugin/package manifests

## Out Of Scope

- Publishing renamed packages or marketplace entries before local tests pass.
