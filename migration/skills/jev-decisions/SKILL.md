---
name: jev-decisions
description: Call Jev for an explicitly requested bounded choice, score, or yes/no judgment using approved non-sensitive state; does not generate code or execute the decision.
---

# Jev Decisions

The official `typesafe-ai` skill explains current API contracts and integration
design. Read it and the relevant live docs before designing a new judgment.
This helper supplies local secret-safe execution, not an automatic Codex router.

Useful decisions include choosing a skill or worker tier from a fixed available
set, ranking retrieved candidates, or scoring a defined risk/quality rubric.
These are advisory applications, not validated routing policies. Known dependency
edges, permissions, precise calculations, and pass/fail tests remain deterministic.
Jev does not switch the parent model, dispatch agents, approve migrations, or
replace security review. The caller owns execution and must obey host policies.

1. Confirm the decision, available options/rubric, and approved data scope. Send
   only relevant non-sensitive state. Do not upload private code, logs, personal
   data, memory, or credentials without explicit approval for that scope.
2. Build a request with `state`, `model: "jev-latest"`, and named typed `questions`.
   Use complete instructions and criteria, not question IDs as hidden context.
3. Validate locally first. With JSON on standard input:

   ```sh
   python3 <skill-dir>/scripts/jev_decide.py
   ```

   Add `--send` only after the data scope is approved. The helper uses
   `TYPESAFE_API_KEY` or a file selected by `--key-file` / `TYPESAFE_API_KEY_FILE`;
   the local default is `~/Downloads/.jev-key`. Never display/source the file,
   put the key in command arguments, or ask the user to paste it into chat.
   Key files must be readable only by their owner.
4. Review the returned typed values and uncertainty. Low confidence, ambiguous
   evidence, or API failure means escalate to the lead/user or use existing
   deterministic behavior. Do not invent a universal confidence threshold;
   validate any automated policy against labeled representative tasks first.

The helper sends one request to the fixed TypeSafe HTTPS endpoint, with a bounded
timeout and no automatic retries or redirects. It prints only validated answers
and usage, never the state, headers, key, or raw server error body.

For a connectivity check that sends no project data:

```sh
python3 <skill-dir>/scripts/jev_decide.py --smoke-test --send
```
