"""Check the skill inventory against a scratch HOME. The real HOME is not read."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts" / "skill-inventory"


def make_home(root: Path, skills=("alpha", "beta"), lock=None) -> Path:
    home = root / "home"
    canonical = home / ".agents" / "skills"
    for name in skills:
        (canonical / name).mkdir(parents=True)
        (canonical / name / "SKILL.md").write_text("---\nname: %s\n---\n" % name, encoding="utf-8")
    records = lock if lock is not None else {
        name: {"source": "example/skills", "sourceType": "github"} for name in skills}
    (home / ".agents" / ".skill-lock.json").write_text(
        json.dumps({"version": 3, "skills": records}), encoding="utf-8")
    return home


def run(home: Path, *arguments: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *arguments], capture_output=True, text=True,
                          env={"HOME": str(home), "PATH": os.environ["PATH"]}, timeout=20, check=False)


class InventoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name)

    def test_clean_state_with_both_link_modes(self) -> None:
        home = make_home(self.root)
        (home / ".claude").mkdir()
        (home / ".claude" / "skills").symlink_to("../.agents/skills")
        links = home / ".gemini" / "config" / "skills"
        links.mkdir(parents=True)
        for name in ("alpha", "beta"):
            (links / name).symlink_to(f"../../../.agents/skills/{name}")
        result = run(home, "--json")
        report = json.loads(result.stdout)
        self.assertEqual((result.returncode, report["problems"]), (0, []))
        self.assertEqual(report["canonical"], "~/.agents/skills")
        self.assertEqual(report["harnesses"]["claude-code"]["mode"], "directory-link")
        self.assertEqual(report["harnesses"]["antigravity"]["mode"], "skill-links")
        self.assertEqual(report["sources"], {"example/skills": ["alpha", "beta"]})

    def test_absent_harness_is_not_a_problem(self) -> None:
        result = run(make_home(self.root))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("(absent)", result.stdout)

    def test_reports_each_problem_class(self) -> None:
        home = make_home(self.root, skills=("alpha", "beta", "stray"), lock={
            "alpha": {"source": "example/skills", "sourceType": "github"},
            "beta": {"source": str(self.root / "home" / "src" / "beta"), "sourceType": "local"},
            "gone": {"source": "example/skills", "sourceType": "github"}})
        links = home / ".gemini" / "config" / "skills"
        links.mkdir(parents=True)
        (links / "alpha").symlink_to("../../../.agents/skills/alpha")
        (links / "removed").symlink_to("../../../.agents/skills/removed")
        (home / ".agents" / "skills" / "synced").mkdir()
        result = run(home)
        self.assertEqual(result.returncode, 1)
        for expected in ("stray is in the canonical directory but not in the lock file",
                         "gone is in the lock file but not in the canonical directory",
                         "~/.gemini/config/skills/removed is a broken link",
                         "~/.gemini/config/skills has no link for beta",
                         "note: beta has a local source",
                         "source local: ~/src/beta: beta"):
            with self.subTest(expected=expected):
                self.assertIn(expected, result.stdout)
        self.assertNotIn("synced", result.stdout)

    def test_output_never_contains_the_absolute_home(self) -> None:
        home = make_home(self.root)
        self.assertNotIn(str(home), run(home).stdout + run(home, "--json").stdout)

    def test_documents_use_the_tilde_form(self) -> None:
        for document in SKILL.rglob("*.md"):
            with self.subTest(document=document.name):
                self.assertIsNone(re.search(r"/(Users|home)/[a-z]", document.read_text(encoding="utf-8")))

    def test_each_add_command_names_its_harnesses(self) -> None:
        commands = re.findall(r"`(npx -y skills add [^`]*)`", (SKILL / "SKILL.md").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(commands), 3)
        for command in commands:
            with self.subTest(command=command):
                self.assertIn(" -g ", command)
                self.assertIn(" -a ", command)

    def test_bad_lock_file_exits_two(self) -> None:
        home = make_home(self.root)
        (home / ".agents" / ".skill-lock.json").write_text("not json", encoding="utf-8")
        self.assertEqual(run(home).returncode, 2)


if __name__ == "__main__":
    unittest.main()
