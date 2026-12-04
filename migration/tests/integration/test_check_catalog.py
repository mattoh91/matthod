"""Reject a path-only rename that leaves an obsolete discovered skill name."""

from pathlib import Path
import unittest

import check_catalog


class CatalogTests(unittest.TestCase):
    def skills(self):
        home = Path.home() / ".codex/skills"
        return [
            {"name": "pr-review", "path": str(home / "pr-review/SKILL.md"), "enabled": True},
            {"name": "pr", "path": "/cache/mattpocock-skills/1/skills/engineering/pr/SKILL.md", "enabled": True},
            {"name": "recall-and-learn", "path": str(home / "recall-and-learn/SKILL.md"), "enabled": True},
        ]

    def test_complete_rename_passes(self):
        self.assertTrue(all(check_catalog.catalog_checks(self.skills()).values()))

    def test_new_path_with_old_frontmatter_fails(self):
        skills = self.skills()
        skills[-1]["name"] = "context-memory"
        checks = check_catalog.catalog_checks(skills)
        self.assertFalse(checks["recall_and_learn_enabled"])
        self.assertFalse(checks["obsolete_memory_not_active"])

    def test_obsolete_name_in_another_root_fails(self):
        skills = self.skills() + [{"name": "context-memory", "path": "/extra/SKILL.md", "enabled": True}]
        checks = check_catalog.catalog_checks(skills)
        self.assertFalse(checks["obsolete_memory_not_active"])


if __name__ == "__main__":
    unittest.main()
