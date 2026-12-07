"""Tests for the plans CLI."""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1]
SCRIPT = SKILL / "scripts" / "plans"
ASSETS = SKILL / "assets"

# An older plan: its progress section comes after the outcome, and its
# style and script blocks carry no version.
OLD_PLAN = """<!doctype html>
<html lang="en">
<head>
<title>Old plan</title>
<style>.old { color: red; }</style>
<script>var old = 1;</script>
</head>
<body>
<header id="overview">
  <h1>Old plan</h1>
  <p id="status-line">Status: <code data-plan-status="active">active</code>
    · Owner: a session · Next action: see
    <a href="#current-resume-state">Current resume state</a></p>
  <section id="current-resume-state"><h2>Current resume state</h2>
    <p>Updated: 2026-01-01 UTC.</p></section>
  <section id="outcome"><h2>Outcome</h2><blockquote>Done.</blockquote></section>
  <section id="progress">
    <h2>Progress</h2>
    <div class="bar"></div>
  </section>
  <section id="architecture"><h2>Architecture</h2></section>
</header>
<main>
  <section id="scope"><h2>Scope</h2></section>
  <section id="ledger"><h2>Status ledger</h2><table><tbody>
<tr id="AB1" data-status="done"><td>AB1</td><td>Kept task text</td><td><code>done</code></td><td></td></tr>
<tr id="AB2" data-status="STATUS"><td>AB2</td><td>Second</td><td><code>STATUS</code></td><td></td></tr>
  </tbody></table></section>
  <section id="tasks"><h2>Tasks</h2>
    <h3 id="task-AB1">AB1 Kept task text</h3>
    <h3 id="task-AB2">AB2 Second</h3>
    <p><a href="#AB1">LINK</a></p></section>
  <section id="goal"><h2>Goal</h2></section>
  <section id="execution-log"><h2>Execution log</h2></section>
</main>
</body>
</html>
"""


def plan(status="todo", link="AB1"):
    return OLD_PLAN.replace("STATUS", status).replace("LINK", link) \
        .replace('href="#AB1"', 'href="#%s"' % link)


# A plan for `plans reads`. The comments give the visible words that each
# task reads. Style and script text is not visible.
READS_PLAN = """<!doctype html>
<html><head><style>.x { color: red; }</style>
<script>var hidden = "four hidden words";</script></head><body>
<section id="ledger"><table><tbody>
<tr id="AB1" data-status="todo"><td>AB1</td></tr>
<tr id="AB2" data-status="todo"><td>AB2</td></tr>
</tbody></table></section>
<section id="tasks">
<h3 id="task-AB1">AB1 alpha</h3>
<ul><li><strong>Reads:</strong> <a href="#design">D</a> <a href="#box">B</a></li></ul>
<h3 id="task-AB2">AB2 beta</h3>
<ul><li><strong>Reads:</strong> <a href="#tasks">T</a></li></ul>
</section>
<section>
<h2 id="design">Design</h2>
<p>one two three</p>
<h3>Sub</h3>
<p>four</p>
<h2>Other</h2>
<p>five six</p>
</section>
<div id="rules">ten <div id="box">seven eight</div></div>
<p id="common-reads">Common: <a href="#rules">R</a></p>
</body></html>
"""


def task(task_id, waits=None, paths=()):
    """One task block with optional Waits for and Paths fields."""
    fields = ""
    if waits is not None:
        links = ", ".join('<a href="#task-%s">%s</a>' % (w, w) for w in waits)
        fields += "<li><strong>Waits for:</strong> %s</li>" % (links or "none")
    if paths:
        fields += "<li><strong>Paths:</strong> %s</li>" % ", ".join(
            "<code>%s</code>" % p for p in paths)
    return '<h3 id="task-%s">%s Task</h3>\n<ul>%s</ul>\n' % (
        task_id, task_id, fields)


def interfaces(*rows):
    """An Interfaces section. Each row gives the name of the interface, the
    owner cell, and the users cell."""
    body = "".join(
        "<tr><td>%s</td><td>%s</td><td>%s</td><td>One call.</td></tr>\n"
        % row for row in rows)
    return ('<h3 id="interfaces">Interfaces</h3>\n<p>One task makes each '
            "row.</p>\n<table><thead><tr><th>Interface</th><th>Owner</th>"
            "<th>Users</th><th>Contract</th></tr></thead>\n%s</table>\n"
            % body)


def parallel_plan(*blocks):
    """A plan whose ledger holds one row for each task block."""
    ids = re.findall(r'id="task-([^"]+)"', "".join(blocks))
    rows = "".join(
        '<tr id="%s" data-status="todo"><td>%s</td><td>Task</td>'
        '<td><code>todo</code></td><td></td></tr>\n' % (i, i) for i in ids)
    text = re.sub(r"(<tbody>\n).*?(  </tbody>)", lambda m: m.group(1) + rows
                  + m.group(2), OLD_PLAN, flags=re.S)
    return re.sub(r'(<section id="tasks"><h2>Tasks</h2>\n).*?(</section>)',
                  lambda m: m.group(1) + "".join(blocks) + m.group(2), text,
                  flags=re.S)


class PlansCliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def run_cli(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *arguments],
            capture_output=True, text=True, cwd=self.root, check=False)

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_templates_pass_check(self) -> None:
        result = self.run_cli(
            "check", str(ASSETS / "plan-template.html"),
            str(ASSETS / "plans-index.html"))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("0 error(s)", result.stdout)

    def test_upgrade_replaces_blocks_and_moves_progress(self) -> None:
        path = self.write("old-plan.html", plan())
        result = self.run_cli("upgrade", path.name)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("upgraded old-plan.html", result.stdout)
        text = path.read_text(encoding="utf-8")
        self.assertNotIn(".old { color: red; }", text)
        self.assertNotIn("var old = 1;", text)
        self.assertEqual(text.count("<style"), 1)
        self.assertEqual(text.count("<script"), 1)
        self.assertIn('<style data-plans="', text)
        self.assertLess(text.index('<section id="progress">'),
                        text.index('<section id="current-resume-state">'))
        self.assertLess(text.index('<section id="current-resume-state">'),
                        text.index('<section id="outcome">'))
        self.assertIn("<td>Kept task text</td>", text)

        again = self.run_cli("upgrade", path.name)
        self.assertIn("current old-plan.html", again.stdout)
        self.assertEqual(path.read_text(encoding="utf-8"), text)

        check = self.run_cli("check", path.name)
        self.assertEqual(check.returncode, 0, check.stdout)
        self.assertNotIn("older than version", check.stdout)

    def test_dry_run_writes_nothing(self) -> None:
        path = self.write("old-plan.html", plan())
        result = self.run_cli("upgrade", "--dry-run", path.name)
        self.assertIn("would upgrade old-plan.html", result.stdout)
        self.assertEqual(path.read_text(encoding="utf-8"), plan())

    def test_upgrade_refuses_authored_progress(self) -> None:
        authored = plan().replace(
            '<div class="bar"></div>',
            '<div class="bar"></div><p><a href="proof/x.md">Cases</a></p>')
        path = self.write("old-plan.html", authored)
        result = self.run_cli("upgrade", path.name)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("authored content", result.stderr)
        self.assertEqual(path.read_text(encoding="utf-8"), authored)

    def test_check_reports_old_order_and_blocks(self) -> None:
        path = self.write("old-plan.html", plan())
        result = self.run_cli("check", path.name)
        self.assertEqual(result.returncode, 1)
        self.assertIn("error: section order", result.stdout)
        self.assertIn("warning: skill blocks are older", result.stdout)

    def test_check_reports_missing_anchor_and_file(self) -> None:
        path = self.write("old-plan.html", plan(link="AB9"))
        self.run_cli("upgrade", path.name)
        text = path.read_text(encoding="utf-8").replace(
            "</main>", '<a href="gone.html">x</a></main>')
        path.write_text(text, encoding="utf-8")
        result = self.run_cli("check", path.name)
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing anchor: #AB9", result.stdout)
        self.assertIn("missing file: gone.html", result.stdout)

    def test_check_warns_on_unknown_status(self) -> None:
        path = self.write("old-plan.html", plan(status="parked"))
        self.run_cli("upgrade", path.name)
        result = self.run_cli("check", path.name)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("AB2: unknown task status parked", result.stdout)

    def test_check_accepts_parameterized_status(self) -> None:
        path = self.write("old-plan.html", plan(status="blocked(FD3)"))
        self.run_cli("upgrade", path.name)
        result = self.run_cli("check", path.name)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("unknown task status", result.stdout)

    def test_check_reports_duplicate_ledger_id(self) -> None:
        text = plan().replace('<tr id="AB2"', '<tr id="AB1"')
        path = self.write("old-plan.html", text)
        self.run_cli("upgrade", path.name)
        result = self.run_cli("check", path.name)
        self.assertEqual(result.returncode, 1)
        self.assertIn("duplicate ledger id: AB1", result.stdout)

    def check_parallel(self, *blocks) -> subprocess.CompletedProcess[str]:
        path = self.write("parallel-plan.html", parallel_plan(*blocks))
        self.run_cli("upgrade", path.name)
        return self.run_cli("check", path.name)

    def test_check_accepts_plan_with_no_parallel_fields(self) -> None:
        result = self.check_parallel(task("AB1"), task("AB2"), task("AB3"))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("0 error(s)", result.stdout)

    def test_check_reports_common_path_of_unordered_tasks(self) -> None:
        result = self.check_parallel(
            task("AB1", paths=["src/a.ts"]),
            task("AB2", paths=["src/b.ts", "src/a.ts"]))
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("error: path conflict: AB1 writes src/a.ts, AB2 writes "
                      "src/a.ts, and no wait orders the two tasks",
                      result.stdout)

    def test_check_reports_directory_that_covers_a_file(self) -> None:
        result = self.check_parallel(
            task("AB1", paths=["src/a/"]),
            task("AB2", paths=["src/a/b.ts", "src/ab.ts"]))
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("path conflict: AB1 writes src/a/, AB2 writes "
                      "src/a/b.ts", result.stdout)
        self.assertNotIn("src/ab.ts", result.stdout)

    def test_check_accepts_common_path_when_one_task_waits(self) -> None:
        result = self.check_parallel(
            task("AB1", waits=[], paths=["src/a.ts"]),
            task("AB2", waits=["AB1"], paths=["src/a.ts"]))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("0 error(s)", result.stdout)

    def test_check_accepts_common_path_ordered_through_a_third_task(
            self) -> None:
        result = self.check_parallel(
            task("AB1", paths=["src/a/"]),
            task("AB2", waits=["AB1"]),
            task("AB3", waits=["AB2"], paths=["src/a/b.ts"]))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("0 error(s)", result.stdout)

    def test_check_reports_wait_for_unknown_task(self) -> None:
        result = self.check_parallel(task("AB1"), task("AB2", waits=["AB7"]))
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("error: AB2 waits for AB7, which has no ledger row",
                      result.stdout)

    def test_check_reports_wait_cycle(self) -> None:
        result = self.check_parallel(
            task("AB1", waits=["AB3"]), task("AB2", waits=["AB1"]),
            task("AB3", waits=["AB2"]), task("AB4", waits=["AB1"]))
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("error: wait cycle: AB1, AB2, AB3\n", result.stdout)

    def test_check_reports_interface_user_that_does_not_wait_for_the_owner(
            self) -> None:
        result = self.check_parallel(
            interfaces(("Session port", "AB1", "AB2, AB3.")),
            task("AB1"), task("AB2", waits=["AB1"]), task("AB3", waits=[]))
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("error: interface Session port: AB3 does not wait for "
                      "the owner AB1\n", result.stdout)
        self.assertNotIn("AB2 does not wait", result.stdout)

    def test_check_accepts_interface_user_that_waits_through_a_third_task(
            self) -> None:
        result = self.check_parallel(
            interfaces(("Session port", "AB1",
                        "Each task with a route, AB3. AB1 adds the adapter.")),
            task("AB1"), task("AB2", waits=["AB1"]),
            task("AB3", waits=["AB2"]))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("0 error(s)", result.stdout)

    def test_reads_counts_contract_read_set_and_plan(self) -> None:
        # AB1 contract: "AB1 alpha Reads: D B" (5). Read set: the heading
        # Design up to the next h2 (6), and the box inside the common rules
        # target, counted one time (3). AB2 contract: "AB2 beta Reads: T"
        # (4). Read set: the tasks section less its own contract (5), and
        # the common rules (3).
        self.write("reads-plan.html", READS_PLAN)
        self.write("old-plan.html", plan())
        result = self.run_cli("reads", "reads-plan.html", "old-plan.html")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "reads-plan.html: AB1 contract 5 reads 9 total 14",
            "reads-plan.html: AB2 contract 4 reads 8 total 12",
            "reads-plan.html: plan 25 words",
            "old-plan.html: AB1 contract 4 reads 0 total 4",
            "old-plan.html: AB2 contract 3 reads 0 total 3",
            "old-plan.html: plan 49 words",
        ])


if __name__ == "__main__":
    unittest.main()
