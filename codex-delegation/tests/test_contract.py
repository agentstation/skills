"""Check durable delegation constraints without starting an agent job."""

from __future__ import annotations

import json
import re
import shlex
import unittest
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1]
MODEL = "gpt-6.2-sol"
EFFORT_RULES = (("high", "Computer use or browser use"),
                ("xhigh", "A long flow, an action that cannot be undone, or a retry"))


def read(relative: str) -> str:
    return (SKILL / relative).read_text(encoding="utf-8")


class DelegationContractTests(unittest.TestCase):
    def test_skill_states_fixed_model_and_effort(self) -> None:
        skill = read("SKILL.md")
        for effort, task in EFFORT_RULES:
            with self.subTest(effort=effort):
                self.assertIn(f"| {task} | `{MODEL}` | `{effort}` |", skill)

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
