"""Contracts for the combined harness identity and its documented capabilities."""

import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[2]


class HarnessIdentityTests(unittest.TestCase):
    def test_host_manifests_use_new_name(self):
        for name in ("package.json", ".codex-plugin/plugin.json",
                     ".claude-plugin/plugin.json", "gemini-extension.json"):
            with self.subTest(path=name):
                data = json.loads((ROOT / name).read_text())
                self.assertEqual(data["name"], "matt-matt")
        for name in (".agents/plugins/marketplace.json", ".claude-plugin/marketplace.json"):
            data = json.loads((ROOT / name).read_text())
            self.assertEqual(data["plugins"][0]["name"], "matt-matt")

    def test_codex_packages_only_standalone_additions(self):
        data = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())
        self.assertEqual(data["skills"], "./migration/skills/")
        directory = ROOT / data["skills"]
        expected = {"matt-matt", "matt-matt-retro", "setup-verification", "maintain-verification",
                    "brownfield-baseline", "recall-and-learn", "devils-advocate",
                    "summon-council", "jev-decisions", "statechart"}
        self.assertEqual({p.name for p in directory.iterdir() if p.is_dir()}, expected)
        for name in expected:
            self.assertTrue((directory / name / "SKILL.md").is_file())

    def test_router_playbooks_are_reachable_in_a_standalone_install(self):
        manifest = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())
        skill = (ROOT / manifest["skills"] / "matt-matt").resolve()
        entry = skill / "SKILL.md"

        def local_targets(doc):
            for href in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
                if "://" in href or href.startswith("#"):
                    continue
                path = (doc.parent / href.split("#", 1)[0]).resolve()
                self.assertIn(skill, path.parents, f"{doc.name}: {href} escapes the installed skill")
                self.assertTrue(path.is_file(), f"{doc.name}: missing {href}")
                yield path

        playbooks = set((skill / "playbooks").glob("*.md"))
        guide = skill / "references/feature-map.md"
        self.assertEqual(set(local_targets(entry)), playbooks | {guide})
        map_routes = {"build", "bug-fix", "refactor", "review"}
        self.assertLessEqual(map_routes, {p.stem for p in playbooks})
        for route in playbooks:
            targets = set(local_targets(route))
            if route.stem in map_routes:
                self.assertIn(guide, targets, f"{route.name}: feature map is unreachable")

    def test_named_routes_resolve_to_standalone_skills(self):
        skills = ROOT / "migration/skills"
        router = skills / "matt-matt"
        routes = set(re.findall(r"^\|[^\n|]+\| `\$([\w-]+)` \|$",
                                (router / "SKILL.md").read_text(), re.MULTILINE))
        self.assertLessEqual({"matt-matt-retro", "setup-verification", "maintain-verification",
                             "statechart"}, routes)
        for name in routes:
            with self.subTest(skill=name):
                entry = skills / name / "SKILL.md"
                frontmatter = entry.read_text().split("---\n", 2)[1].splitlines()
                self.assertIn(f"name: {name}", frontmatter)
                self.assertFalse((router / "playbooks" / f"{name}.md").exists())

    def test_recall_skill_is_renamed_without_duplicate(self):
        directory = ROOT / "migration/skills"
        self.assertFalse((directory / "context-memory").exists())
        content = (directory / "recall-and-learn/SKILL.md").read_text()
        self.assertIn("\nname: recall-and-learn\n", content)
        for required in ("1,500 tokens", "explicit human approval", "Memory is a hint"):
            self.assertIn(required, content)
        for name in ("migration/codex-AGENTS.md",
                     "migration/skills/devils-advocate/references/skill-interactions.md",
                     "migration/tests/integration/fixtures/retro.json"):
            self.assertNotIn("context-memory", (ROOT / name).read_text())

    def test_legacy_project_hooks_are_not_active(self):
        data = json.loads((ROOT / ".codex/hooks.json").read_text())
        self.assertEqual(data, {"hooks": {}})

    def test_readme_distinguishes_existing_coverage_and_proposed_extensions(self):
        content = (ROOT / "README.md").read_text()
        for phrase in ("| Step | Owner |", "grill-with-docs", "recall-and-learn",
                       "Existing review coverage, with additional protocol requirements proposed.",
                       "artifact verified", "artifact missing",
                       "identical instructions", "line by line", "source-checked",
                       "inferred, or assumed", "Brand-new final cohort"):
            self.assertIn(phrase, content)
        self.assertIn("Outside this generic flow", content)

    def test_current_document_links_resolve(self):
        content = (ROOT / "README.md").read_text()
        for target in re.findall(r"\]\(([^)]+)\)", content):
            if "://" in target or target.startswith("#"):
                continue
            with self.subTest(link=target):
                self.assertTrue((ROOT / target.split("#", 1)[0]).exists())


if __name__ == "__main__":
    unittest.main()
