"""Check durable delegation constraints without starting an agent job."""

from __future__ import annotations

import json
import re
import shlex
import subprocess
import unittest
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1]
MODEL = "gpt-6.2-sol"
SIMPLE_MODEL = "gpt-6.1-terra"
MODEL_RULES = ((MODEL, "high", "High-priority browser use or computer use"),
               (SIMPLE_MODEL, "medium", "Simple browser use or computer use"),
               (MODEL, "xhigh", "A long flow, an action that cannot be undone, or a retry"))
BROWSER = SKILL / "scripts" / "codex-browser"
DESKTOP = SKILL / "scripts" / "codex-desktop"


def read(relative: str) -> str:
    return (SKILL / relative).read_text(encoding="utf-8")


class DelegationContractTests(unittest.TestCase):
    def test_skill_states_fixed_model_and_effort(self) -> None:
        skill = read("SKILL.md")
        for model, effort, task in MODEL_RULES:
            with self.subTest(effort=effort):
                self.assertIn(f"| {task} | `{model}` | `{effort}` |", skill)

    def test_browser_script_selects_the_documented_models(self) -> None:
        for priority, expected in (("high", f"{MODEL} high"), ("simple", f"{SIMPLE_MODEL} medium")):
            with self.subTest(priority=priority):
                result = subprocess.run(
                    [str(BROWSER), "run", "--priority", priority, "--print-selection"],
                    capture_output=True, text=True, timeout=20, check=False)
                self.assertEqual((result.returncode, result.stdout.strip()), (0, expected))
        unknown = subprocess.run([str(BROWSER), "run", "--priority", "other", "--print-selection"],
                                 capture_output=True, text=True, timeout=20, check=False)
        self.assertEqual(unknown.returncode, 2)

    def test_browser_script_uses_a_separate_profile_and_never_the_primary_one(self) -> None:
        script = BROWSER.read_text(encoding="utf-8")
        self.assertIn("--user-data-dir=", script)
        self.assertIn("--browserUrl", script)
        for forbidden in ("--autoConnect", "--auto-connect", "danger-full-access",
                          "--dangerously-bypass"):
            self.assertNotIn(forbidden, script)

    def test_browser_examples_use_the_script_and_a_known_priority(self) -> None:
        examples = re.findall(r"^scripts/codex-browser run (.*)$",
                              read("SKILL.md") + read("references/browser.md"), re.MULTILINE)
        self.assertGreaterEqual(len(examples), 4)
        for example in examples:
            arguments = shlex.split(example)
            with self.subTest(example=example):
                self.assertIn(arguments[arguments.index("--priority") + 1], ("high", "simple"))
                self.assertEqual(arguments[arguments.index("--task-file") + 1], "/absolute/task.txt")

    def test_desktop_script_selects_the_documented_models(self) -> None:
        for priority, expected in (("high", f"{MODEL} high"), ("simple", f"{SIMPLE_MODEL} medium")):
            with self.subTest(priority=priority):
                result = subprocess.run(
                    [str(DESKTOP), "run", "--priority", priority, "--print-selection"],
                    capture_output=True, text=True, timeout=20, check=False)
                self.assertEqual((result.returncode, result.stdout.strip()), (0, expected))
        unknown = subprocess.run([str(DESKTOP), "run", "--priority", "other", "--print-selection"],
                                 capture_output=True, text=True, timeout=20, check=False)
        self.assertEqual(unknown.returncode, 2)

    def test_desktop_script_never_answers_the_approval_for_the_owner(self) -> None:
        script = DESKTOP.read_text(encoding="utf-8")
        self.assertIn("</dev/null", script)
        for forbidden in ("--approve-for-me", "danger-full-access", "--dangerously-bypass",
                          "computer-use/config.toml", "osascript"):
            self.assertNotIn(forbidden, script)
        no_terminal = subprocess.run([str(DESKTOP), "approve", "Calculator"], stdin=subprocess.DEVNULL,
                                     capture_output=True, text=True, timeout=20, check=False)
        self.assertEqual(no_terminal.returncode, 2)
        self.assertIn("needs a terminal", no_terminal.stderr)

    def test_desktop_examples_use_the_script_and_a_known_priority(self) -> None:
        examples = re.findall(r"^scripts/codex-desktop run (.*)$",
                              read("SKILL.md") + read("references/desktop.md"), re.MULTILINE)
        self.assertGreaterEqual(len(examples), 4)
        for example in examples:
            arguments = shlex.split(example)
            with self.subTest(example=example):
                self.assertIn(arguments[arguments.index("--priority") + 1], ("high", "simple"))
                self.assertEqual(arguments[arguments.index("--task-file") + 1], "/absolute/task.txt")

    def test_examples_use_fixed_model(self) -> None:
        for document in SKILL.rglob("*.md"):
            for model in re.findall(r"--model (\S+)", document.read_text(encoding="utf-8")):
                with self.subTest(document=document.name):
                    self.assertEqual(model, MODEL)

    def test_retired_routing_is_absent(self) -> None:
        for document in (*SKILL.rglob("*.md"), SKILL / "evals" / "evals.json"):
            if document.name == "UPSTREAM.md":
                continue
            text = document.read_text(encoding="utf-8")
            with self.subTest(document=document.name):
                for retired in ("model-selection", "Ultracode"):
                    self.assertNotIn(retired, text)

    def test_description_limits_scope_to_computer_and_browser_use(self) -> None:
        frontmatter = read("SKILL.md").split("---")[1]
        self.assertIn("computer-use or browser-use task", frontmatter)
        for excluded in ("code implementation", "investigation", "rescue", "code review"):
            self.assertIn(excluded, frontmatter.split("Do not use for", 1)[1])

    def test_document_reference_links_resolve(self) -> None:
        for document in SKILL.rglob('*.md'):
            for target in re.findall(r'\]\(([^)]+)\)', document.read_text()):
                if '://' in target or target.startswith('#'):
                    continue
                with self.subTest(document=document, target=target):
                    self.assertTrue((document.parent/target.split('#')[0]).is_file())

    def test_companion_examples_obey_transport_contract(self) -> None:
        companion = read("references/companion.md")
        examples = re.findall(r"```bash\n(.*?)\n```", companion, re.DOTALL)
        self.assertEqual(len(examples), 3)
        operations = set()
        for command in examples:
            with self.subTest(command=command):
                self.assertLess(len(command), 10_000)
                self.assertNotIn("\n", command)
                for forbidden in ("|", "&&", "$(", "`", ";"):
                    self.assertNotIn(forbidden, command)
                arguments = shlex.split(command)
                self.assertEqual(arguments[0], "node")
                self.assertTrue(arguments[1].endswith("/scripts/codex-companion.mjs"))
                operations.add(arguments[2])
                self.assertEqual(arguments[arguments.index("--cwd") + 1], "/absolute/repository")
                if arguments[2] == "task":
                    self.assertEqual(arguments[arguments.index("--model") + 1], MODEL)
                    self.assertEqual(arguments[arguments.index("--effort") + 1], "high")
                    self.assertIn("Read /absolute/task.txt first", arguments[-1])
        self.assertEqual(operations, {"task", "status", "result"})

    def test_trigger_fixture_schema_and_both_boundaries(self) -> None:
        fixtures = json.loads(read('evals/evals.json'))
        self.assertEqual(fixtures['skill_name'], SKILL.name)
        cases = fixtures['evals']
        self.assertEqual(len({case['id'] for case in cases}), len(cases))
        self.assertEqual(len({case['prompt'] for case in cases}), len(cases))
        self.assertEqual({case['should_trigger'] for case in cases}, {True, False})
        positive = {case['category'] for case in cases if case['should_trigger']}
        self.assertTrue({'browser', 'computer', 'effort'} <= positive)
        for case in cases:
            with self.subTest(case=case['id']):
                self.assertIsInstance(case['should_trigger'], bool)
                for field in ['prompt', 'expected_output']:
                    self.assertIsInstance(case[field], str)
                    self.assertTrue(case[field].strip())
                self.assertTrue(case['assertions'])
                for assertion in case['assertions']:
                    self.assertIsInstance(assertion, str)
                    self.assertTrue(assertion.strip())


if __name__ == '__main__':
    unittest.main()
