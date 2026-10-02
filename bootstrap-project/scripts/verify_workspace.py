#!/usr/bin/env python3
"""Behavioral checks in disposable fixtures; does not touch the calling repository."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HELPER = Path(__file__).with_name("workspace.py")


class WorkspaceChecks(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="ai-workspace-check-")
        self.base = Path(self.temporary.name)
        self.root = self.base / "Projeto com espaços"
        self.root.mkdir()
        self.config = self.base / "config.json"
        self.settings = {"project_name": "Projeto Exemplo", "purpose": "Organizar conhecimento para uma aplicação a descobrir.",
                         "docs_root": "docs", "modules": ["product", "features", "architecture", "domain", "operations", "plans", "reference"],
                         "obsidian": True}
        self.save_config()

    def tearDown(self):
        self.temporary.cleanup()

    def save_config(self):
        self.config.write_text(json.dumps(self.settings, ensure_ascii=False), encoding="utf-8")

    def run_helper(self, mode, expected=0):
        result = subprocess.run([sys.executable, str(HELPER), mode, "--root", str(self.root), "--config", str(self.config)],
                                capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(expected, result.returncode, result.stdout + result.stderr)
        return json.loads(result.stdout or result.stderr)

    def snapshot(self):
        return {path.relative_to(self.root).as_posix(): (path.read_bytes(), path.stat().st_mtime_ns)
                for path in self.root.rglob("*") if path.is_file()}

    def test_plan_is_read_only_and_second_apply_has_no_changes(self):
        self.run_helper("plan")
        self.assertEqual({}, self.snapshot())
        self.run_helper("apply")
        first = self.snapshot()
        second = self.run_helper("apply")
        self.assertTrue(all(op["action"] == "skip" for op in second["operations"]))
        self.assertEqual(first, self.snapshot())
        self.assertEqual([], self.run_helper("check")["issues"])

    def test_existing_human_files_and_obsidian_settings_survive(self):
        agents = b"# Human rules\r\nDo not alter these instructions.\r\n"
        settings = b'{"useMarkdownLinks":false,"custom":true}\r\n'
        (self.root / "AGENTS.md").write_bytes(agents)
        (self.root / "docs/.obsidian").mkdir(parents=True)
        (self.root / "docs/.obsidian/app.json").write_bytes(settings)
        self.run_helper("apply")
        self.assertEqual(agents, (self.root / "AGENTS.md").read_bytes())
        self.assertEqual(settings, (self.root / "docs/.obsidian/app.json").read_bytes())

    def test_blocks_preserve_bytes_outside_managed_content(self):
        agents = b"\xef\xbb\xbf# Rules\r\nKeep existing decisions.\r\n"
        ignore = b"\xef\xbb\xbf# My ignore rules\r\nsecret.local\r\n"
        (self.root / "AGENTS.md").write_bytes(agents)
        (self.root / ".gitignore").write_bytes(ignore)
        self.settings["extend_agents"] = True
        self.save_config()
        self.run_helper("apply")
        self.assertTrue((self.root / "AGENTS.md").read_bytes().startswith(agents))
        self.assertTrue((self.root / ".gitignore").read_bytes().startswith(ignore))
        before = self.snapshot()
        self.run_helper("apply")
        self.assertEqual(before, self.snapshot())

    def test_customization_is_preserved_and_update_conflict_writes_nothing(self):
        self.run_helper("apply")
        project = self.root / "docs/Project.md"
        project.write_text(project.read_text(encoding="utf-8") + "\nHuman discovery.\n", encoding="utf-8")
        first = self.snapshot()
        self.run_helper("apply")
        self.assertEqual(first, self.snapshot())
        self.assertIn("docs/Project.md", self.run_helper("check")["customized"])
        self.settings["purpose"] = "Another purpose requiring a reviewed update."
        self.save_config()
        result = self.run_helper("apply", expected=2)
        self.assertFalse(result["applied"])
        self.assertEqual(first, self.snapshot())

    def test_owned_unedited_files_can_update(self):
        self.run_helper("apply")
        self.settings["project_name"] = "Renamed project"
        self.save_config()
        result = self.run_helper("apply")
        self.assertTrue(any(op["action"] == "update-managed" for op in result["operations"]))
        self.assertIn("Renamed project", (self.root / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertEqual([], self.run_helper("check")["issues"])

    def test_removal_is_not_silently_recreated(self):
        self.run_helper("apply")
        (self.root / "docs/Home.md").unlink()
        before = self.snapshot()
        self.run_helper("apply", expected=2)
        self.assertEqual(before, self.snapshot())

    def test_path_traversal_and_root_migration_are_rejected(self):
        self.settings["docs_root"] = "../outside"
        self.save_config()
        self.run_helper("apply", expected=1)
        self.assertEqual({}, self.snapshot())
        self.settings["docs_root"] = "docs"
        self.save_config()
        self.run_helper("apply")
        before = self.snapshot()
        self.settings["docs_root"] = "another-docs"
        self.save_config()
        self.run_helper("apply", expected=1)
        self.assertEqual(before, self.snapshot())

    def test_established_vault_taxonomy_is_not_duplicated(self):
        index = self.root / "docs/00-Indice"
        index.mkdir(parents=True)
        (index / "MAP.md").write_text("# Existing map", encoding="utf-8")
        before = self.snapshot()
        self.run_helper("apply", expected=1)
        self.assertEqual(before, self.snapshot())

    def test_broken_local_link_is_reported(self):
        self.run_helper("apply")
        path = self.root / "docs/Project.md"
        with path.open("a", encoding="utf-8") as stream:
            stream.write("\n[Missing](missing.md)\n")
        result = self.run_helper("check", expected=2)
        self.assertTrue(any("missing.md" in issue for issue in result["issues"]))

    def test_plain_core_has_no_optional_directories_or_integration(self):
        self.settings["modules"] = []
        self.settings["obsidian"] = False
        self.save_config()
        self.run_helper("apply")
        self.assertFalse((self.root / "docs/.obsidian").exists())
        self.assertFalse((self.root / "docs/Architecture").exists())
        self.assertFalse((self.root / ".codex").exists())
        self.assertFalse((self.root / ".mcp.json").exists())
        self.assertFalse((self.root / ".gitignore").exists())
        self.assertEqual([], self.run_helper("check")["issues"])

    def test_documentation_path_with_spaces_and_linear_metadata(self):
        self.settings["docs_root"] = "Knowledge Base"
        self.settings["tracker"] = {"provider": "linear", "team": "Example", "project": "Example project", "url": "https://linear.app/example/project/example"}
        self.save_config()
        self.run_helper("apply")
        self.assertEqual([], self.run_helper("check")["issues"])
        self.assertIn("Knowledge%20Base", (self.root / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertFalse((self.root / ".mcp.json").exists())

    def test_malformed_managed_block_blocks_entire_update(self):
        self.run_helper("apply")
        ignore = self.root / ".gitignore"
        ignore.write_text(ignore.read_text(encoding="utf-8").replace("# ai-project-workspace:end", "# user changed marker"), encoding="utf-8")
        before = self.snapshot()
        self.run_helper("apply", expected=2)
        self.assertEqual(before, self.snapshot())

    def test_decision_records_are_preserved(self):
        folder = self.root / "docs/Decisions"
        folder.mkdir(parents=True)
        original = "# Decisão aceita pelo humano\n\nPreservar justificativa e estado.\n".encode("utf-8")
        (folder / "DEC-001.md").write_bytes(original)
        self.run_helper("apply")
        self.assertEqual(original, (folder / "DEC-001.md").read_bytes())
        self.settings["project_name"] = "Different name"
        self.save_config()
        self.run_helper("apply")
        self.assertEqual(original, (folder / "DEC-001.md").read_bytes())

    def test_inspect_does_not_open_secrets_or_execute_manifests(self):
        (self.root / ".env").write_text("SENTINEL_PRIVATE_VALUE=must-not-appear", encoding="utf-8")
        (self.root / "package.json").write_text("This is deliberately not valid JSON.", encoding="utf-8")
        before = self.snapshot()
        result = self.run_helper("inspect")
        self.assertIn("package.json", result["manifests"])
        self.assertNotIn("SENTINEL_PRIVATE_VALUE", json.dumps(result))
        self.assertEqual(before, self.snapshot())


if __name__ == "__main__":
    unittest.main(verbosity=2)
