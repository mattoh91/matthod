#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "$0")" && pwd)"
repo_root="$(cd "$script_dir/../.." && pwd)"
skill="$repo_root/skills/boundary-reproducer/SKILL.md"

failures=0

assert_file() {
  local path="$1"
  local label="$2"
  if [ -f "$path" ]; then
    printf '[PASS] %s\n' "$label"
  else
    printf '[FAIL] %s\n' "$label"
    failures=$((failures + 1))
  fi
}

assert_contains() {
  local path="$1"
  local needle="$2"
  local label="$3"
  if [ -f "$path" ] && grep -Fq "$needle" "$path"; then
    printf '[PASS] %s\n' "$label"
  else
    printf '[FAIL] %s\n' "$label"
    printf '  Missing "%s" in %s\n' "$needle" "$path"
    failures=$((failures + 1))
  fi
}

assert_file "$skill" "boundary-reproducer skill exists"
assert_contains "$skill" "process under test" "skill treats the selected boundary as the process under test"
assert_contains "$skill" "same reproducer command" "skill freezes one command for repair iterations"
assert_contains "$skill" "Do not run broad suites inside the repair loop" "skill keeps broad suites out of the inner loop"
assert_contains "$skill" "move the boundary outward" "skill widens the boundary when the bug cannot be reproduced"
assert_contains "$skill" "## Bug Reproducer Contract" "skill keeps reproducer state in the affected story spec"
assert_contains "$skill" "migration or reingestion" "skill captures data side effects"
assert_contains "$skill" "Boundary reproducer" "skill defines the widening ladder"
assert_contains "$skill" "Full regression suite" "skill ends the widening ladder with regression"

assert_contains "$repo_root/commands/debug.md" "matt-matt:systematic-debugging" "debug command starts with root-cause localization"
assert_contains "$repo_root/commands/debug.md" "matt-matt:boundary-reproducer" "debug command routes to the tight loop"
assert_contains "$repo_root/commands/debug.md" "matt-matt:verification-before-completion" "debug command widens verification before completion"

assert_contains "$repo_root/skills/systematic-debugging/SKILL.md" "matt-matt:boundary-reproducer" "systematic debugging hands localized failures to boundary reproducer"
assert_contains "$repo_root/skills/test-driven-development/SKILL.md" "same failing input" "TDD preserves the original failing input"
assert_contains "$repo_root/skills/verification-before-completion/SKILL.md" "Full regression suite" "completion requires the widening ladder"
assert_contains "$repo_root/skills/capturing-failure-modes/SKILL.md" "reproducer command" "failure memory records the fast reproducer"
assert_contains "$repo_root/skills/build/SKILL.md" "matt-matt:boundary-reproducer" "build routes bug fixes through the tight loop"
assert_contains "$repo_root/skills/using-matt-matt/SKILL.md" "/debug" "using-matt-matt documents the debug entrypoint"
assert_contains "$repo_root/README.md" "diagnosing-bugs" "README documents the Matt bug entrypoint"
assert_contains "$repo_root/README.md" "devils-advocate" "README explains adversarial review motivation"
assert_contains "$repo_root/README.md" "summon-council" "README explains council review motivation"
assert_contains "$repo_root/README.md" "recall-and-learn" "README explains bounded context and approved learning"
assert_contains "$repo_root/README.md" "failing input" "README explains the focused debugging loop"

if [ "$failures" -gt 0 ]; then
  exit 1
fi
