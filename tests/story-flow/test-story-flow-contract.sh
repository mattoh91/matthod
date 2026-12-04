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

assert_contains "$repo_root/skills/project-intake/SKILL.md" "greenfield" "intake detects greenfield"
assert_contains "$repo_root/skills/project-intake/SKILL.md" "brownfield" "intake detects brownfield"
assert_contains "$repo_root/skills/project-intake/SKILL.md" "Heineken" "intake detects Heineken"
assert_contains "$repo_root/skills/project-intake/SKILL.md" "Brewery" "intake includes Brewery client"
assert_contains "$repo_root/skills/project-intake/SKILL.md" "Atlassian MCP" "intake includes Atlassian MCP"
assert_contains "$repo_root/skills/project-intake/SKILL.md" "REPO_REVIEW.md" "brownfield creates repo review"
assert_contains "$repo_root/skills/project-intake/SKILL.md" "Detect before asking" "intake detects before asking"
assert_contains "$repo_root/skills/project-intake/SKILL.md" "Ask 1-2 questions at a time" "intake limits question count"
assert_contains "$repo_root/skills/project-intake/SKILL.md" "POC or MVP mode" "intake asks for POC or MVP"
assert_contains "$repo_root/skills/project-intake/SKILL.md" "treat them as binding" "intake asks about brownfield conventions"
assert_contains "$repo_root/skills/project-intake/SKILL.md" "GenAILab Confluence parent page" "intake asks Confluence target"
assert_contains "$repo_root/skills/project-intake/SKILL.md" "Jira project" "intake asks Jira target"
assert_contains "$repo_root/skills/project-intake/SKILL.md" "frontend: true" "intake records whether greenfield work has a frontend"

assert_contains "$repo_root/skills/prd-discovery/SKILL.md" "## Sitemap" "PRD discovery owns the frontend sitemap"
assert_contains "$repo_root/skills/prd-discovery/SKILL.md" "Mermaid" "PRD discovery requires a versioned Mermaid sitemap"

assert_contains "$repo_root/skills/story-planner/SKILL.md" ".matt-matt/plans/story_001_short_slug/" "story-planner defines story folder"
assert_contains "$repo_root/skills/story-planner/SKILL.md" "completed: false" "story-planner defines completed flag"
assert_contains "$repo_root/skills/story-planner/SKILL.md" "acceptance_checks" "story-planner defines acceptance checks"
assert_contains "$repo_root/skills/story-planner/SKILL.md" "contract-designer" "story-planner hands off to contract designer"
assert_contains "$repo_root/skills/story-planner/SKILL.md" "Frontend Experience Contract" "story-planner defines frontend UX evidence"
assert_contains "$repo_root/skills/story-planner/SKILL.md" "loading, empty, error, and permission" "story-planner covers non-happy-path UI states"
assert_contains "$repo_root/skills/story-planner/SKILL.md" "Playwright" "story-planner requires frontend journey verification"

assert_contains "$repo_root/skills/brainstorming/visual-companion.md" "Penpot" "visual companion recommends an open design workspace"
assert_contains "$repo_root/skills/brainstorming/visual-companion.md" "local HTML" "visual companion keeps an executable local default"
assert_contains "$repo_root/skills/brainstorming/visual-companion.md" "MCP key" "visual companion protects Penpot credentials"

assert_contains "$repo_root/skills/contract-designer/SKILL.md" "contracts.json" "contract-designer writes contracts"
assert_contains "$repo_root/skills/contract-designer/SKILL.md" "provider" "contract-designer defines providers"
assert_contains "$repo_root/skills/contract-designer/SKILL.md" "consumers" "contract-designer defines consumers"
assert_contains "$repo_root/skills/contract-designer/SKILL.md" "scripts/check-matt-matt-state.sh ." "contract-designer runs state checker"

assert_contains "$repo_root/skills/research-enrichment/SKILL.md" "GitHub" "research enrichment includes GitHub repos"
assert_contains "$repo_root/skills/research-enrichment/SKILL.md" "arXiv" "research enrichment includes arXiv papers"
assert_contains "$repo_root/skills/research-enrichment/SKILL.md" "security advisories" "research enrichment includes security evidence"
assert_contains "$repo_root/skills/research-enrichment/SKILL.md" "retrieval dates" "research enrichment records dates"
assert_contains "$repo_root/skills/research-enrichment/SKILL.md" "rejected options" "research enrichment records rejected options"

assert_contains "$repo_root/skills/build/SKILL.md" "completed: false" "build scans incomplete specs"
assert_contains "$repo_root/skills/build/SKILL.md" "acceptance checks" "build verifies acceptance checks"
assert_contains "$repo_root/skills/build/SKILL.md" "documentation" "build runs documentation"
assert_contains "$repo_root/skills/build/SKILL.md" "cleanup" "build runs cleanup"

assert_contains "$repo_root/commands/socrates.md" "matt-matt:brainstorming" "socrates command routes to brainstorming"
assert_contains "$repo_root/commands/plato.md" "matt-matt:research-enrichment" "plato command routes to research"
assert_contains "$repo_root/commands/plato.md" "matt-matt:contract-designer" "plato command routes to contract designer"
assert_contains "$repo_root/commands/aristotle.md" "matt-matt:build" "aristotle command routes to build"
assert_contains "$repo_root/commands/aristotle.md" "Playwright" "aristotle command requires UI e2e evidence"
assert_contains "$repo_root/commands/finish.md" "matt-matt:update-state" "finish command refreshes state"
assert_contains "$repo_root/commands/finish.md" "matt-matt:memory-review" "finish command reviews memory candidates"
assert_contains "$repo_root/skills/memory-review/SKILL.md" "explicit user approval" "memory review requires approval"
assert_contains "$repo_root/hooks/update-state" "CANDIDATES.jsonl" "update-state stages learning candidates"
assert_contains "$repo_root/scripts/matt-matt-memory-review.sh" "MATT_MATT_ALLOW_RISKY_MEMORY" "memory review blocks risky promotion by default"

assert_contains "$repo_root/skills/documentation/SKILL.md" "Confluence" "documentation supports Confluence"
assert_contains "$repo_root/skills/documentation/SKILL.md" "GenAILab" "documentation targets GenAILab"
assert_contains "$repo_root/skills/documentation/SKILL.md" "approval" "documentation requires approval"
assert_contains "$repo_root/skills/cleanup/SKILL.md" "orphaned" "cleanup checks orphaned state"
assert_contains "$repo_root/skills/cleanup/SKILL.md" "stale contracts" "cleanup checks stale contracts"
assert_contains "$repo_root/skills/cleanup/SKILL.md" "scripts/check-matt-matt-state.sh ." "cleanup runs state checker"

assert_contains "$repo_root/README.md" "grill-with-docs" "README documents the Matt planning entrypoint"
assert_contains "$repo_root/README.md" "to-spec" "README documents specs"
assert_contains "$repo_root/README.md" "to-tickets" "README documents ticket breakdown"
assert_contains "$repo_root/README.md" "implement-spec" "README documents graph implementation"
assert_contains "$repo_root/README.md" "brownfield-baseline" "README documents brownfield regression setup"
assert_contains "$repo_root/README.md" "recall-and-learn" "README documents the renamed memory skill"

if [ "$failures" -gt 0 ]; then
  exit 1
fi
