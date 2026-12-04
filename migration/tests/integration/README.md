# Behavioral Skill Integration Harness

Stdlib Python only. Four synthetic scenarios, one selected per invocation. Source
and fixtures resolve relative to `run_integration.py`, so this directory can be
deployed unchanged. Generated files go only under `--output-root`, which must be
a dedicated directory beneath a system temporary directory. No configuration,
installed skills, keys, or source repositories are edited.

## Offline First

From this directory:

```sh
python3 -B -m unittest -v test_run_integration test_check_rollout
python3 -B run_integration.py --case brownfield --prepare-only
python3 -B run_integration.py --case bug --prepare-only
python3 -B run_integration.py --case pr --prepare-only
python3 -B run_integration.py --case retro --prepare-only
```

Preparation creates a fresh local Git repo, commits a verified existing baseline,
creates a local `origin/main` ref without a remote, and runs independent fixture
oracles. Brownfield and bug deliberately fail their new-behavior oracle before
implementation. The PR oracle verifies both cross-owner disclosure and five
queries for four customers; it runs in the preparer, not the static-review agent.
The retro trace is explicitly synthetic, historical, and repo-local.

## Live Runs

Only run these after reviewing the harness and deploying the policy:

```sh
python3 -B run_integration.py --case brownfield
python3 -B run_integration.py --case bug
python3 -B run_integration.py --case pr
python3 -B run_integration.py --case retro
```

The default output root is `/private/tmp/matt-matt-integration-runs`. A fresh normal
session uses the current app CLI, the configured default model, low reasoning,
workspace-write, no approval escalation, and invocation-only Atlassian disablement.
Other temporary roots and network-enabled sandbox commands are excluded. The
runner never resumes, switches models, installs dependencies, or retries a session.
Each CLI attempt is limited to 240 seconds, with process-group termination on
timeout. The runner reserves at most one initial live attempt per case/output root
(four total). A failed or manually identified defect can be retested explicitly:

```sh
python3 -B run_integration.py --case bug \
  --retest-of /private/tmp/matt-matt-integration-runs/bug-EXAMPLE/report.json \
  --repair-reason 'Exact regression was not retained; retest only its repair'
```

Keep the same output root to preserve the budget. `--run-dir` may name a new path
under that root, but existing runs are never overwritten. Preparation does not
consume a live attempt. Exit 0 means prepared, or strict checks passed with manual
review still pending. Exit 1 means an execution/check failure; exit 2 is invalid
arguments. There is no automatic approval of overall workflow compliance.

## Evidence

Each run has `repo/`, `artifacts/`, and `report.json`. `artifacts/codex.stdout` is
the raw JSONL event stream; stderr, the prompt, initial hashes/refs, final response,
baseline output, and post-run check output are separate local files. The runner
prints only one concise JSON summary with the report path, never whole logs. The
report includes final response text, test/query results, event locations, command
counts, usage when emitted, timeout/exit status, settings, and known skill hashes.

Strict checks execute the real application and original/new tests, test added
regressions against the original implementation, preserve original test ASTs,
enforce file/Git scope, and preserve approved memory. Test methods can be appended
to `test_app.py`; original methods, decorators and class bases cannot be weakened.
Existing spec/ticket completion metadata and baseline evidence can be updated;
acceptance prose is retained and new planning files fail scope checks. Python
caches are ignored. PR static-only checks examine agent events, never preparer
tests. PR verdict, source anchors, template sections and unrun disclosure are
structural contracts, backed by independent defect probes, not quality judgments.

The report separates required human review from those strict checks. All four
review lenses have source/line evidence when mentioned. Humans still judge their
substance, severity, N/A reasons, honest evidence, readiness, and the actual diff.
Observed native reviewer delegation checks packets for team authority, four
lenses, diff scope, spec pointers, evidence and limitations. No actual delegation
means an explicit coverage gap, never a successful packet-preservation check.
Matt's PR skill is identified by its full installed path and namespaced ID;
access to the disabled standalone PR file is flagged. Mere reads of Jev/council
skills are not treated as API calls or agent invocation.

## Limits

- No live runs were used during authoring; catalog activation is verified by the
  parent's independent verifier, not by reading user configuration here.
- CLI event parsing supports command/MCP/function calls and native collaboration
  events. Unknown schemas, indirect calls, inherited context, and unobserved
  subprocess behavior need manual inspection. Event absence is not proof of no
  hidden call. Skill-file access is not proof a skill was followed.
- The bug loop requires a one-test empty-basket failure, the same focused command
  passing, then exactly one successful larger relevant unittest run. Module-level
  widening is valid; different equivalent focused command forms may need review.
- These four cases do not force delegation, concurrent workers, a WIP-only PR, or
  independent council review. Unexercised delegation is reported explicitly;
  WIP coverage and evidence reuse remain manual checks in the takeover case.
- Baseline updates are allowed, but their freshness and scope claims require a
  human read. Requirement preservation is intentionally conservative about
  rewriting approved prose. Test AST checks cannot detect every monkeypatch or
  altered import; real behavior oracles provide an independent check.
- The runner launches once. CLI/provider-internal transport behavior is outside
  its retry control; there is no harness model fallback. MCP disablement does not
  disconnect the account or rewrite configuration. Unrelated configured MCP
  startup behavior is not a hermetic offline environment.
- Post-run unittest checks execute agent-authored synthetic Python locally with
  timeouts, not in a second OS sandbox. Review suspicious changes before live use;
  this is a behavioral harness, not a security containment test.

No publishing, production writes, Jev requests, real credentials, or dependency
installation are part of any fixture. Do not add them to the prompts or oracles.

## Missing Bridge Evidence

The compact CLI event stream may omit a failing command nested inside a tool
bridge. For a known owned bug-test rollout, use check_rollout.py with --run and
--rollout to recover the focused red/green/widen sequence without executing the
transcript. It validates the session ID and fixture cwd, accepts only literal
sequential awaited calls, and rejects computed/conditional scripts or ambiguous
result counts. It saves artifacts/native-test-evidence.json alongside the original
report, not in place of it. Unknown forms remain unverified.

Historical live checks used native-host fallback where standalone CLI/provider
failures prevented completion. They did not establish universal delegation,
automatic reviewer-packet propagation, browser coverage, or full Level 3 review.
The root README is the current workflow reference; this runbook describes the
technical fixtures, not a guarantee that every installed skill is followed.
