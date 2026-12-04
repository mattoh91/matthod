# matt-matt Config

| Name | Owner | Type | Default | Required | Allowed Values | Used By | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `MATT_MATT_CONTEXT_MODE` | SessionStart/context | enum | `retrieval` | no | `retrieval`, `eager`, or `off` | SessionStart, `/context` | `retrieval` injects a bounded lexical pack; `eager` is the immediate legacy rollback; `off` injects only core orientation/state. |
| `MATT_MATT_CONTEXT_MAX_BYTES` | SessionStart/context | positive integer | `6000` | no | positive integer | retrieval CLI | Full serialized retrieval-pack byte budget. Invalid values degrade to core context and never enable eager mode. |
| `MATT_MATT_CONTEXT_MAX_RESULTS` | SessionStart/context | positive integer | `8` | no | positive integer | retrieval CLI | Maximum distinct result paths. |
| `MATT_MATT_CONTEXT_MAX_EXCERPT_BYTES` | SessionStart/context | positive integer | `800` | no | positive integer | retrieval CLI | Per-result excerpt byte cap. |
| `MATT_MATT_HOOK_EVENT` | lifecycle hooks | string | unset | no | `CodexStop`, `SessionEnd`, `PreCompact`, `manual`, or unset | `hooks/update-state` | Labels session notes written by hook-triggered state refreshes. |
| `MATT_MATT_RESEARCH_BRAIN` | `skills/research-enrichment` | path | unset | no | absolute path to a qmd-indexed research brain, or unset | research-enrichment, `/plato` | When set to a dir that has a `.qmd/` index and `qmd` is on PATH, plato queries that brain (`qmd query`) before web search and cites hits with their note provenance. Unset (or missing qmd/index) → web-first behavior unchanged. |
| `MATT_MATT_DELEGATION_MODE` | `multi-agent-adapter` | string | `auto` | no | `auto` or `inline` | `/aristotle`, `build`, DAG scheduler | `auto` keeps planning/integration with the lead and delegates bounded work when the host supports workers; `inline` keeps all work in the lead session. |
| `MATT_MATT_WORKER_MODEL` | `multi-agent-adapter` | string | `auto` | no | `auto` or a host-supported model id | worker dispatch | `auto` selects the cheapest capable model below the lead tier. An explicit id overrides that choice when the host exposes per-worker model selection. |
| `MATT_MATT_REVIEW_MODEL` | `requesting-code-review` | string | `auto` | no | `auto` or a host-supported model id | pre-PR review | `auto` uses an independent lead-equivalent reviewer for full/high-risk work and a capable lower-cost reviewer only for narrow low-risk work. |
| `MATT_MATT_ALLOW_RISKY_MEMORY` | `scripts/matt-matt-memory-review.sh` | boolean env flag | unset | no | `1` or unset | memory review | Allows promotion of candidates with high-risk flags only when explicitly set. Leave unset by default. |
| `MATT_MATT_CODEX_PLUGIN_FORK` | `scripts/sync-to-codex-plugin.sh` | string | `mattoh91/openai-codex-plugins` | no | GitHub repo slug | Codex plugin sync | Overrides destination fork. |
| `MATT_MATT_CODEX_PLUGIN_DEST` | `scripts/sync-to-codex-plugin.sh` | string | `plugins/matt-matt` | no | repo-relative path | Codex plugin sync | Overrides destination plugin path. |
| `GENAI_API_KEY` | Heineken/Brewery scaffolded runtime | secret string | unset | only for Heineken/Brewery projects | non-empty | `skills/scaffolding-repo/references/brewery-client.py` | Heineken GenAI Gateway/Brewery API key. |
| `ATLASSIAN_MCP_CONFIG` | Heineken project setup | path/string | unset | only for Heineken projects using Atlassian | valid MCP config path or host-native setting | project-intake, documentation | Documents the Atlassian MCP setup used for Jira/Confluence access. |

## Rules

- Project mode is captured in `PRD.md` frontmatter as `project_mode: POC` or `project_mode: MVP`.
- Personal vs Heineken context is captured in `PRD.md` frontmatter as `project_context: personal` or `project_context: heineken`.
- Story-specific settings and tradeoffs belong in the story `ADR.md`.
- Do not publish Confluence documentation without explicit user approval and target page confirmation.
