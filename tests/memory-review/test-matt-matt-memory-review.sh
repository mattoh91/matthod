#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "$0")" && pwd)"
repo_root="$(cd "$script_dir/../.." && pwd)"
tmp_root="$(mktemp -d)"
tmp_home="$tmp_root/home"
tmp_project="$tmp_root/project"
mkdir -p "$tmp_home" "$tmp_project"

cleanup() {
  rm -rf "$tmp_root"
}
trap cleanup EXIT

# Exercise dirty-tree handling without depending on the developer checkout.
source "$script_dir/../matt-matt-fixtures.sh"
create_matt_matt_docs_fixture "$tmp_project"
git -C "$tmp_project" init -q
git -C "$tmp_project" remote add origin https://example.invalid/memory-fixture.git
git -C "$tmp_project" add .
git -C "$tmp_project" -c user.name=Fixture -c user.email=fixture@example.invalid commit -qm baseline
printf 'uncommitted fixture change\n' > "$tmp_project/dirty.txt"
cd "$tmp_project"

slug="$(git -C "$tmp_project" remote get-url origin 2>/dev/null \
  | sed -E 's#^[a-zA-Z]+://##; s#^git@##; s#:#/#; s#\.git$##; s#[^A-Za-z0-9._/-]+#-#g; s#[/]+#-#g' \
  | tr '[:upper:]' '[:lower:]')"

if [ -z "$slug" ]; then
  slug="$(basename "$tmp_project" | tr '[:upper:]' '[:lower:]' | sed -E 's#[^a-z0-9._-]+#-#g')"
fi

memory_dir="$tmp_home/.matt-matt/memory/$slug"
mkdir -p "$memory_dir"

(
  cd "$tmp_project"
  HOME="$tmp_home" "$repo_root/hooks/update-state" --hook
)
if grep -Fq '[summary]' "$memory_dir/STATE_AUDIT.md"; then
  printf '[FAIL] update-state treated checker summary as an issue\n' >&2
  exit 1
fi
if [ -f "$memory_dir/CANDIDATES.jsonl" ]; then
  printf '[FAIL] update-state staged a candidate for checker summary/dirty-tree attention\n' >&2
  exit 1
fi
printf '[PASS] update-state ignores checker summary lines\n'

cat > "$memory_dir/CANDIDATES.jsonl" <<'JSONL'
{"id":"learn_test_memory","created_at":"2026-06-29T00:00:00Z","source":{"type":"test","path":"tests/memory-review","excerpt":"test candidate"},"target":"memory","scope":"project","proposal":"Remember that memory promotion is approval gated.","risk_flags":[],"status":"pending","verification":{"command":"scripts/check-matt-matt-state.sh .","result":"pending"}}
{"id":"learn_test_secret","created_at":"2026-06-29T00:00:00Z","source":{"type":"test","path":"tests/memory-review","excerpt":"secret candidate"},"target":"memory","scope":"project","proposal":"Store API token secret in memory.","risk_flags":["secret"],"status":"pending","verification":{"command":"scripts/check-matt-matt-state.sh .","result":"pending"}}
JSONL

HOME="$tmp_home" "$repo_root/scripts/matt-matt-memory-review.sh" > "$tmp_home/list.txt"
grep -Fq "learn_test_memory" "$tmp_home/list.txt"

HOME="$tmp_home" "$repo_root/scripts/matt-matt-memory-review.sh" --approve learn_test_memory > "$tmp_home/approve.txt"
grep -Fq "Promoted learn_test_memory" "$tmp_home/approve.txt"
grep -Fq "Remember that memory promotion is approval gated." "$memory_dir/MEMORY.md"
grep -Fq '"status":"promoted"' "$memory_dir/CANDIDATES.jsonl"

if HOME="$tmp_home" "$repo_root/scripts/matt-matt-memory-review.sh" --approve learn_test_secret > "$tmp_home/secret.txt" 2>&1; then
  printf '[FAIL] risky candidate was promoted without override\n' >&2
  exit 1
fi
grep -Fq "risk flags require manual review" "$tmp_home/secret.txt"
grep -Fq '"status":"requires-user-review"' "$memory_dir/CANDIDATES.jsonl"

printf '[PASS] memory review lists, promotes safe candidates, and blocks risky candidates\n'
