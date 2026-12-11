"""Contracts for the combined harness identity and its documented capabilities."""

import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[2]


class HarnessIdentityTests(unittest.TestCase):
    def test_host_manifests_use_new_name(self):
        data = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())
        self.assertEqual(data["name"], "matthod")
        for name in ("composerIcon", "logo"):
            self.assertTrue((ROOT / data["interface"][name]).is_file())
        data = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
        self.assertEqual(data["plugins"][0]["name"], "matthod")

    def test_codex_packages_only_standalone_additions(self):
        data = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())
        self.assertEqual(data["skills"], "./migration/skills/")
        directory = ROOT / data["skills"]
        expected = {"matthod", "matthod-retro", "setup-verification", "maintain-verification",
                    "brownfield-baseline", "recall-and-learn", "devils-advocate",
                    "summon-council", "jev-decisions", "statechart",
                    "teach", "how", "why", "unslop", "in-your-own-words"}
        self.assertEqual({p.name for p in directory.iterdir() if p.is_dir()}, expected)
        for name in expected:
            self.assertTrue((directory / name / "SKILL.md").is_file())

    def test_router_playbooks_are_reachable_in_a_standalone_install(self):
        manifest = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())
        skill = (ROOT / manifest["skills"] / "matthod").resolve()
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
        router = skills / "matthod"
        routes = set(re.findall(r"^\|[^\n|]+\| `\$([\w-]+)` \|$",
                                (router / "SKILL.md").read_text(), re.MULTILINE))
        self.assertLessEqual({"matthod-retro", "setup-verification", "maintain-verification",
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

    def test_tif_harness_is_removed(self):
        for name in ("skills", "commands", "hooks", "scripts", "agents", "tests",
                     ".claude-plugin", ".codex", ".opencode", ".matthod", ".tif",
                     "package.json", "gemini-extension.json", "GEMINI.md"):
            with self.subTest(path=name):
                self.assertFalse((ROOT / name).exists())
        skills = ROOT / "migration/skills"
        self.assertFalse((skills / "matt-matt").exists())
        self.assertFalse((skills / "matt-matt-retro").exists())

    def test_readme_distinguishes_existing_coverage_and_proposed_extensions(self):
        content = (ROOT / "README.md").read_text()
        for phrase in ("| Step | Owner |", "grill-with-docs", "recall-and-learn",
                       "Existing review coverage, with additional protocol requirements proposed.",
                       "artifact verified", "artifact missing",
                       "identical instructions", "line by line", "source-checked",
                       "inferred, or assumed", "Brand-new final cohort"):
            self.assertIn(phrase, content)
        self.assertIn("Writing a body does not authorize publishing", content)

    def test_current_document_links_resolve(self):
        content = (ROOT / "README.md").read_text()
        for target in re.findall(r"\]\(([^)]+)\)", content):
            if "://" in target or target.startswith("#"):
                continue
            with self.subTest(link=target):
                self.assertTrue((ROOT / target.split("#", 1)[0]).exists())


if __name__ == "__main__":
    unittest.main()
