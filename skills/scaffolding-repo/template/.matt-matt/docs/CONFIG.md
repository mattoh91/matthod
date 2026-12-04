# Project Config

| Name | Owner | Type | Default | Required | Allowed Values | Used By | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `MATT_MATT_CONTEXT_MODE` | SessionStart/context | enum | `retrieval` | no | `retrieval`, `eager`, or `off` | SessionStart, `/context` | `retrieval` injects a bounded lexical pack; `eager` is the immediate legacy rollback; `off` injects only core orientation/state. |
| `MATT_MATT_CONTEXT_MAX_BYTES` | SessionStart/context | positive integer | `6000` | no | positive integer | retrieval CLI | Full serialized retrieval-pack byte budget. Invalid values degrade to core context and never enable eager mode. |
| `MATT_MATT_CONTEXT_MAX_RESULTS` | SessionStart/context | positive integer | `8` | no | positive integer | retrieval CLI | Maximum distinct result paths. |
| `MATT_MATT_CONTEXT_MAX_EXCERPT_BYTES` | SessionStart/context | positive integer | `800` | no | positive integer | retrieval CLI | Per-result excerpt byte cap. |
| `MATT_MATT_ALLOW_RISKY_MEMORY` | matt-matt memory review | boolean env flag | unset | no | `1` or unset | memory review | Allows promotion of high-risk memory candidates only when explicitly set. Leave unset by default. |
| `MATT_MATT_DELEGATION_MODE` | matt-matt orchestration | string | `auto` | no | `auto` or `inline` | `/aristotle`, `build` | In auto mode the lead plans/integrates and delegates bounded tasks when the host supports workers. |
| `MATT_MATT_WORKER_MODEL` | matt-matt orchestration | string | `auto` | no | `auto` or host model id | worker dispatch | Auto selects the cheapest capable worker below the lead tier when supported. |
| `MATT_MATT_REVIEW_MODEL` | matt-matt review | string | `auto` | no | `auto` or host model id | pre-PR review | Auto uses a lead-equivalent reviewer for full/high-risk work. |
| `GENAI_API_KEY` | Heineken/Brewery projects | secret string | unset | only when Brewery client is enabled | non-empty | Brewery client | Heineken GenAI Gateway/Brewery API key. |
| `ATLASSIAN_MCP_CONFIG` | Heineken projects | path/string | unset | only when Atlassian MCP is enabled | host-specific | documentation workflow | Documents Jira/Confluence MCP setup. |

## Rules

- Add every environment variable, model name, retry count, timeout, threshold, feature flag, and tunable setting here.
- Story-specific decisions belong in `.matt-matt/plans/story_*/ADR.md`.
