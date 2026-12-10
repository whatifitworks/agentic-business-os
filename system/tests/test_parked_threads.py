#!/usr/bin/env python3

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "system" / "tools"
SPEC = importlib.util.spec_from_file_location("parked_threads", TOOLS / "parked_threads.py")
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)

NOTE = """---
name: billing-export
summary: CSV export for the billing page, step 2 of 3
status: parked
---

# Billing export

## Next steps

1. Add the date filter.
"""
GIT_ENV = {
    "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com",
}


class ParkedNotesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        MODULE.notes_dir(self.root).mkdir(parents=True)
        (MODULE.notes_dir(self.root) / "billing-export.md").write_text(NOTE)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_mark_records_who_holds_the_thread_and_keeps_the_note(self) -> None:
        MODULE.mark(self.root, "billing-export", "parked", datetime(2026, 11, 27, 18, 0), "laptop")
        MODULE.mark(self.root, "billing-export", "continued", datetime(2026, 11, 27, 21, 30), "desktop")

        fields, body = MODULE.read_note(MODULE.notes_dir(self.root) / "billing-export.md")

        self.assertEqual((fields["status"], fields["machine"], fields["updated_at"]),
                         ("continued", "desktop", "2026-11-27 21:30"))
        self.assertEqual(fields["summary"], "CSV export for the billing page, step 2 of 3")
        self.assertIn("1. Add the date filter.", body)
        self.assertEqual(body.count("## History"), 1)
        self.assertIn("- 2026-11-27 18:00: parked on laptop", body)
        self.assertIn("- 2026-11-27 21:30: continued on desktop", body)

    def test_list_shows_newest_first(self) -> None:
        (MODULE.notes_dir(self.root) / "onboarding-copy.md").write_text(NOTE.replace("billing-export", "onboarding-copy"))
        MODULE.mark(self.root, "billing-export", "parked", datetime(2026, 11, 26, 18, 0), "laptop")
        MODULE.mark(self.root, "onboarding-copy", "parked", datetime(2026, 11, 27, 18, 0), "laptop")

        self.assertEqual([row["name"] for row in MODULE.list_notes(self.root)], ["onboarding-copy", "billing-export"])

    def test_clear_removes_only_the_named_note(self) -> None:
        (MODULE.notes_dir(self.root) / "onboarding-copy.md").write_text(NOTE.replace("billing-export", "onboarding-copy"))

        self.assertTrue(MODULE.clear(self.root, "billing-export"))
        self.assertFalse(MODULE.clear(self.root, "billing-export"))

        self.assertEqual([row["name"] for row in MODULE.list_notes(self.root)], ["onboarding-copy"])

    def test_machine_name_prefers_the_environment(self) -> None:
        with mock.patch.dict(os.environ, {"AGENTIC_OS_MACHINE": "studio"}):
            self.assertEqual(MODULE.machine_name(), "studio")


class UnpushedTests(unittest.TestCase):
    def test_reports_uncommitted_files_and_local_only_commits(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, GIT_ENV):
            base = Path(tmp).resolve()
            origin = base / "origin.git"
            subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(origin)], check=True)
            projects = base / "projects"
            repo = projects / "web" / "app"
            repo.parent.mkdir(parents=True)
            subprocess.run(["git", "clone", "-q", str(origin), str(repo)], check=True, capture_output=True)

            def git(*args: str) -> None:
                subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)

            git("checkout", "-q", "-B", "main")
            (repo / "a.txt").write_text("a\n")
            git("add", "-A")
            git("commit", "-q", "-m", "start")
            git("push", "-q", "-u", "origin", "main")
            self.assertEqual(MODULE.unpushed(projects), [])

            (repo / "b.txt").write_text("b\n")
            git("add", "-A")
            git("commit", "-q", "-m", "WIP: local only")
            (repo / "c.txt").write_text("not committed\n")

            lines = MODULE.unpushed(projects)

            self.assertEqual(len(lines), 1)
            self.assertIn("1 uncommitted files", lines[0])
            self.assertIn("1 commits not pushed", lines[0])

    def test_reports_a_linked_worktree_on_its_own_line(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, GIT_ENV):
            base = Path(tmp).resolve()
            origin = base / "origin.git"
            subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(origin)], check=True)
            projects = base / "projects"
            repo = projects / "app"
            subprocess.run(["git", "clone", "-q", str(origin), str(repo)], check=True, capture_output=True)

            def git(*args: str) -> None:
                subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)

            git("checkout", "-q", "-B", "main")
            (repo / "a.txt").write_text("a\n")
            git("add", "-A")
            git("commit", "-q", "-m", "start")
            git("push", "-q", "-u", "origin", "main")
            worktree = base / "app-worktrees" / "feature"
            git("worktree", "add", "-q", "-b", "feature", str(worktree))
            (worktree / "d.txt").write_text("draft\n")

            lines = MODULE.unpushed(projects)

            self.assertEqual(len(lines), 1)
            self.assertIn("[feature]", lines[0])
            self.assertIn("1 uncommitted files", lines[0])


if __name__ == "__main__":
    unittest.main()
