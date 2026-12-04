#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "$0")" && pwd)"
repo_root="$(cd "$script_dir/../.." && pwd)"
failures=0

assert_contains() {
  local path="$1"
  local needle="$2"
  local label="$3"
  if grep -Fq "$needle" "$path"; then
    printf '[PASS] %s\n' "$label"
  else
    printf '[FAIL] %s\n' "$label"
    printf '  Missing "%s" in %s\n' "$needle" "$path"
    failures=$((failures + 1))
  fi
}

assert_not_contains() {
  local path="$1"
  local needle="$2"
  local label="$3"
  if grep -Fq "$needle" "$path"; then
    printf '[FAIL] %s\n' "$label"
    printf '  Unexpected "%s" in %s\n' "$needle" "$path"
    failures=$((failures + 1))
  else
    printf '[PASS] %s\n' "$label"
  fi
}

adapter="$repo_root/skills/multi-agent-adapter/SKILL.md"
build="$repo_root/skills/build/SKILL.md"
review="$repo_root/skills/requesting-code-review/SKILL.md"
finish="$repo_root/skills/finishing-a-development-branch/SKILL.md"
review_prompt="$repo_root/skills/requesting-code-review/code-reviewer.md"
agent_prompt="$repo_root/agents/code-reviewer.md"

assert_contains "$adapter" "Default Delegation Policy" "adapter makes delegation a standing policy"
assert_contains "$adapter" "cheapest capable worker" "adapter selects lower-cost capable workers"
assert_contains "$adapter" "MATT_MATT_DELEGATION_MODE=inline" "adapter supports explicit inline override"
assert_contains "$adapter" "Instructions:" "task packet includes instructions"
assert_contains "$adapter" "Success criteria:" "task packet includes success criteria"
assert_contains "$adapter" "Side effects:" "task packet includes side-effect constraints"
assert_contains "$adapter" "Return evidence:" "task packet includes return evidence"
assert_contains "$build" "The lead plans the execution order" "build leaves planning with lead"
assert_contains "$build" "independently reruns" "lead independently verifies worker output"
assert_contains "$repo_root/commands/aristotle.md" "automatically delegates bounded tasks" "Aristotle delegates without repeated prompting"
assert_contains "$repo_root/.matt-matt/docs/CONFIG.md" "MATT_MATT_WORKER_MODEL" "project config documents worker override"
assert_contains "$repo_root/.matt-matt/docs/CONFIG.md" "MATT_MATT_REVIEW_MODEL" "project config documents reviewer override"

assert_contains "$review" "Mandatory Pre-PR Review Matrix" "review defines pre-PR matrix"
assert_contains "$review" "Security" "review requires security lens"
assert_contains "$review" "Algorithms and data structures" "review requires algorithm/data-structure lens"
assert_contains "$review" "Analytics and data efficiency" "review requires analytics/data-efficiency lens"
assert_contains "$review" "Overengineering" "review requires overengineering lens"
assert_contains "$review" 'reasoned `not_applicable`' "review requires explicit not-applicable rationale"
assert_contains "$review" "Critical and Important findings block PR" "review findings block submission"
assert_contains "$review" "review_only: true" "review workers are read-only"
assert_contains "$finish" 'Use `requesting-code-review`' "branch finishing invokes pre-PR review"
assert_contains "$finish" "Only then present merge/PR/continue options" "PR options follow review gate"
assert_contains "$review_prompt" "This is review-only" "review prompt prohibits edits"
assert_not_contains "$agent_prompt" ".matt-matt/FRD.md" "legacy FRD review path removed"

if [ "$failures" -gt 0 ]; then
  exit 1
fi
