from __future__ import annotations

import pytest

from conftest import commit, git
from wrapper.config import Automation
from wrapper.gate import CADENCE_SKIP, DIRTY_PRE_PR, NO_SUBSTANTIVE_SKIP, Decision, decide, is_substantive_code_path


@pytest.mark.parametrize("path", [
    "src/page.astro", "lib/index.cjs", "lib/index.cts", "lib/index.mjs", "lib/index.mts",
    "app.py", "cmd/main.go", "docs/build_index.py", "site/docs/route.ts", "web/App.TSX",
])
def test_substantive_paths(path):
    assert is_substantive_code_path(path)


@pytest.mark.parametrize("path", [
    "README.md", "docs/guide.md", "CHANGELOG.md", "package-lock.json", "Cargo.lock",
    ".github/workflows/ci.yml", "vendor/lib.go", "dist/app.js", "node_modules/x/index.js",
    "vite.config.ts", "config.js", "tsconfig.json", "api.generated.ts", "data.json", "notes.txt",
])
def test_nonsubstantive_paths(path):
    assert not is_substantive_code_path(path)


def test_manual_gate_has_no_effect(upstream, repo):
    assert decide(upstream, repo, Automation(cadence="step"), "manual", "auto", None, "HEAD") == Decision()


def test_mismatched_gate_skips(upstream, repo):
    decision = decide(upstream, repo, Automation(), "item", "auto", None, "HEAD")
    assert decision.skip == CADENCE_SKIP.format(gate="item", cadence="pre-pr")
    assert decision.skip.startswith("autoreview skipped: ")


def test_mismatch_skips_before_dirty_check(upstream, repo):
    (repo / "app.py").write_text("dirty\n", encoding="utf-8")
    assert decide(upstream, repo, Automation(), "task", "auto", None, "HEAD").skip


def test_pre_pr_requires_clean_worktree(upstream, repo):
    commit(repo, {"app.py": "def add(a, b):\n    return a - b\n"}, "change")
    (repo / "app.py").write_text("dirty\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="requires a clean worktree"):
        decide(upstream, repo, Automation(), "pre-pr", "auto", "main", "HEAD")
    assert DIRTY_PRE_PR.startswith("pre-PR autoreview requires a clean worktree")


def test_pre_pr_pins_branch_target(upstream, repo):
    commit(repo, {"app.py": "def add(a, b):\n    return a - b\n"}, "change")
    assert decide(upstream, repo, Automation(), "pre-pr", "auto", "main", "HEAD") == Decision(mode="branch", base="main")


def test_non_code_branch_skips(upstream, repo):
    commit(repo, {"README.md": "# Notes\n", ".github/workflows/ci.yml": "on: push\n"}, "docs")
    decision = decide(upstream, repo, Automation(), "pre-pr", "auto", "main", "HEAD")
    assert decision.skip == NO_SUBSTANTIVE_SKIP


def test_substantive_only_false_reviews_non_code(upstream, repo):
    commit(repo, {"README.md": "# Notes\n"}, "docs")
    decision = decide(upstream, repo, Automation(substantive_only=False), "pre-pr", "auto", "main", "HEAD")
    assert decision == Decision(mode="branch")


def test_local_gate_classifies_untracked_and_staged(upstream, repo):
    automation = Automation(cadence="step")
    (repo / "notes.md").write_text("x\n", encoding="utf-8")
    assert decide(upstream, repo, automation, "step", "auto", None, "HEAD").skip == NO_SUBSTANTIVE_SKIP
    (repo / "tool.sh").write_text("echo x\n", encoding="utf-8")
    assert decide(upstream, repo, automation, "step", "auto", None, "HEAD") == Decision(mode="local")
    (repo / "tool.sh").unlink()
    (repo / "app.py").write_text("staged\n", encoding="utf-8")
    git(repo, "add", "app.py")
    assert decide(upstream, repo, automation, "step", "auto", None, "HEAD") == Decision(mode="local")


def test_commit_gate_classifies_commit(upstream, repo):
    commit(repo, {"README.md": "# Notes\n"}, "docs")
    automation = Automation(cadence="item")
    assert decide(upstream, repo, automation, "item", "commit", None, "HEAD").skip == NO_SUBSTANTIVE_SKIP
    assert decide(upstream, repo, automation, "item", "commit", None, "HEAD~1") == Decision(mode="commit")


@pytest.mark.parametrize("mode", ["local", "commit"])
def test_compressed_sql_does_not_trigger_unsupported_checkpoint(upstream, repo, mode):
    if mode == "commit":
        commit(repo, {"migration.sql.gz": "sample"}, "migration")
    else:
        (repo / "migration.sql.gz").write_text("sample")
    decision = decide(upstream, repo, Automation(cadence="step"), "step", mode, None, "HEAD")
    assert decision.skip == NO_SUBSTANTIVE_SKIP
