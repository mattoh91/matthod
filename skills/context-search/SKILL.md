---
name: context-search
description: Use when resuming or entering an unfamiliar project to retrieve bounded, relevant matt-matt context before broad repository exploration.
---

# Context Search

Use this before broad repository search when resuming, taking over from another host, or working in an unfamiliar area. It is read-only and does not promote memory, update specs, or capture transcripts.

1. Derive a concise query from the user's task: feature/domain names, current story or spec id, affected behavior, contracts, failures, and validation target.
2. Resolve the matt-matt plugin root. In an installed hook it is printed as `matt-matt plugin root`; in a matt-matt checkout it is the repository root.
3. Run the bounded retrieval CLI against the current project:

```text
node <matt-matt-plugin-root>/scripts/matt-matt-context.mjs --project-root . --query "<task wording>" --format text
```

4. Start with the default 6000-byte pack. Increase `--max-bytes`, `--max-results`, or `--max-excerpt-bytes` only when the task genuinely needs it.
5. Treat hits as locators, not authority. Read the current full source or artifact only for selected paths, verify Git/worktree freshness and content hash, then edit.
6. Run the state checker before implementation when the result involves an active story or contract.

## Retrieval Scope

The CLI includes canonical `.matt-matt/docs` and `.matt-matt/plans`, approved project memory (`MEMORY.md`, `FAILURES.md`, `PROJECT_MEMORY.md`), and Git-tracked source/test/docs/guidance files in the allowlist. It excludes raw sessions, `CANDIDATES.jsonl`, secret-shaped files, private keys, binaries, dependencies, build output, and symlink traversal. A fixed 512 KiB per-file index cap excludes oversized allowlisted files to keep startup bounded.

Redaction is best-effort for common high-confidence credential assignments and private-key blocks; it is not a comprehensive secret scanner.
