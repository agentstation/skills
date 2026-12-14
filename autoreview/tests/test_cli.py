from __future__ import annotations

import gzip
import hashlib
import os
import re
from pathlib import Path

import pytest

from conftest import ENTRY, SCRIPTS, SKILL, commit, git, last_error_line, run_entry
from wrapper.cli import REMOVED_FLAGS, parse_layer_args


def write_config(env: dict[str, str], text: str) -> None:
    path = Path(env["XDG_CONFIG_HOME"]) / "autoreview" / "config.toml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_vendored_helper_matches_recorded_digest():
    recorded = re.search(r"SHA-256: `([0-9a-f]{64})`", (SKILL / "UPSTREAM.md").read_text(encoding="utf-8"))
    assert recorded, "UPSTREAM.md must record the vendored helper SHA-256"
    actual = hashlib.sha256((SCRIPTS / "upstream" / "autoreview").read_bytes()).hexdigest()
    assert actual == recorded.group(1)


UPSTREAM_NAMES = (
    "check_review_plan", "run_engine", "ReviewPass", "SAFE_DIFF_FLAGS", "choose_target",
    "env_defaults_for", "find_command", "git_path_list", "is_dirty", "parse_keyed_options",
    "repo_root", "safe_git_env", "safe_proxy_url", "safe_temp_root", "sanitized_main",
    "untracked_sources", "validate_git_ref", "DEFAULT_CODEX_SPEED", "reviewer_args",
)


def test_upstream_names_used_by_layer_exist(upstream):
    recorded = (SKILL / "UPSTREAM.md").read_text(encoding="utf-8")
    for name in UPSTREAM_NAMES:
        assert hasattr(upstream, name), name
        assert f"`{name}`" in recorded, name


def test_entry_point_is_executable():
    assert os.access(ENTRY, os.X_OK)
    assert ENTRY.read_text(encoding="utf-8").startswith("#!/usr/bin/env python3\n")


@pytest.mark.parametrize("flag", sorted(REMOVED_FLAGS))
def test_removed_flags_fail_with_one_line(flag):
    for argv in ([flag], [flag, "value"], [f"{flag}=value"]):
        with pytest.raises(SystemExit) as caught:
            parse_layer_args(argv)
        message = str(caught.value.code)
        assert message.startswith(f"autoreview: {flag} was removed; ")
        assert "\n" not in message


def test_removed_flag_has_no_usage_or_traceback(repo, clean_env):
    result = run_entry(repo, clean_env, "--profile", "security-panel")
    assert result.returncode == 1
    assert last_error_line(result).startswith("autoreview: --profile was removed; ")
    assert "usage:" not in result.stderr


@pytest.mark.parametrize("token", ["--eng", "--thin=high", "--bas"])
def test_abbreviated_reviewer_options_fail(token):
    with pytest.raises(SystemExit, match="use the full option name"):
        parse_layer_args([token, "x"])


def test_layer_options_are_removed_before_upstream():
    own, passthrough, peeked = parse_layer_args(
        ["--gate", "pre-pr", "--config", "a.toml", "--no-review-cache", "--prompt", "text", "--engine", "claude"])
    assert (own.gate, own.config, own.no_review_cache) == ("pre-pr", ["a.toml"], True)
    assert passthrough == ["--prompt", "text", "--engine", "claude"]
    assert peeked.engine == "claude"


def test_mismatched_gate_skips_before_any_reviewer(repo, clean_env):
    write_config(clean_env, '[automation]\ncadence = "pre-pr"\n')
    result = run_entry(repo, clean_env, "--gate", "phase", "--mode", "auto")
    assert result.returncode == 0
    assert result.stdout.strip() == "autoreview skipped: checkpoint 'phase' does not match configured cadence 'pre-pr'"


def test_pre_pr_gate_fails_on_dirty_worktree(repo, clean_env):
    (repo / "app.py").write_text("dirty\n", encoding="utf-8")
    result = run_entry(repo, clean_env, "--gate", "pre-pr", "--mode", "auto", "--base", "main")
    assert result.returncode == 1
    assert last_error_line(result).startswith("pre-PR autoreview requires a clean worktree")


def test_pre_pr_gate_skips_non_code(repo, clean_env):
    commit(repo, {"README.md": "# Notes\n"}, "docs")
    result = run_entry(repo, clean_env, "--gate", "pre-pr", "--mode", "auto", "--base", "main")
    assert result.returncode == 0
    assert result.stdout.strip() == "autoreview skipped: automatic checkpoint contains no substantive code changes"


def test_pre_pr_gate_reaches_upstream_with_legacy_config(repo, clean_env, tmp_path):
    commit(repo, {"app.py": "def add(a, b):\n    return a - b\n"}, "change")
    legacy = tmp_path / "legacy.toml"
    legacy.write_text('version = 1\ndefault_profile = "x"\n[profiles.x]\nreviewers = 1\n', encoding="utf-8")
    result = run_entry(repo, clean_env, "--config", str(legacy), "--prompt", "Check money handling.",
                       "--gate", "pre-pr", "--mode", "auto", "--base", "main", "--no-review-cache", "--dry-run")
    assert "gate: pre-pr (configured cadence: pre-pr)" in result.stdout
    assert "reviewer selection: codex (non-Codex host)" in result.stdout
    assert "autoreview target: branch" in result.stdout
    assert "model: gpt-6.3-astra" in result.stdout
    assert "thinking: high" in result.stdout
    assert "ref: main" in result.stdout
    assert "ignoring legacy config keys" in result.stderr


def test_codex_host_reaches_upstream_with_claude(repo, clean_env):
    commit(repo, {"app.py": "def add(a, b):\n    return a - b\n"}, "change")
    result = run_entry(repo, {**clean_env, "CODEX_THREAD_ID": "test"},
                       "--mode", "branch", "--base", "main", "--dry-run")
    assert "engine: claude" in result.stdout
    assert "model: claude-opus-5-5" in result.stdout
    assert "thinking: high" in result.stdout


def test_help_lists_layer_and_upstream_options(repo, clean_env):
    result = run_entry(repo, clean_env, "--help")
    assert result.returncode == 0
    assert "--gate {manual,pre-pr,item,task,phase,step}" in result.stdout
    assert "--max-review-passes" in result.stdout


@pytest.mark.parametrize("flags,expected", [
    ([], "off"),
    (["--no-web-search"], "off"),
    (["--web-search"], "on"),
])
def test_review_search_requires_opt_in(repo, clean_env, flags, expected):
    commit(repo, {"app.py": "print(42)\n"}, "change")
    result = run_entry(repo, clean_env, "--mode", "branch", "--base", "main", "--dry-run", *flags)
    assert result.returncode == 0, result.stderr
    assert f"web_search: {expected}" in result.stdout


def test_pre_pr_reviews_compressed_sql_only_branch(repo, clean_env):
    (repo / "migration.sql.gz").write_bytes(gzip.compress(b"CREATE TABLE items (id INT);\n"))
    git(repo, "add", "migration.sql.gz")
    git(repo, "commit", "-qm", "add migration")
    result = run_entry(repo, clean_env, "--gate", "pre-pr", "--base", "main", "--dry-run")
    assert result.returncode == 0, result.stderr
    assert "autoreview target: branch" in result.stdout
    assert "review plan: 1 passes" in result.stdout


@pytest.mark.parametrize("mode", ["branch", "local", "uncommitted", "commit"])
def test_explicit_pre_pr_mode_rejects_dirty_worktree(repo, clean_env, mode):
    (repo / "app.py").write_text("dirty\n")
    result = run_entry(repo, clean_env, "--gate", "pre-pr", "--mode", mode, "--base", "main", "--dry-run")
    assert result.returncode == 1
    assert "requires a clean worktree" in last_error_line(result)


def test_local_checkpoint_reviews_committed_code_since_base(repo, clean_env):
    write_config(clean_env, '[automation]\ncadence = "step"\n')
    commit(repo, {"app.py": "print(42)\n"}, "change")
    (repo / "notes.md").write_text("notes\n")
    result = run_entry(repo, clean_env, "--gate", "step", "--mode", "local", "--base", "main", "--dry-run")
    assert result.returncode == 0, result.stderr
    assert "autoreview target: local" in result.stdout
    assert f"ref: {git(repo, 'rev-parse', 'main').strip()}" in result.stdout


@pytest.mark.parametrize("env,flags", [
    ({}, ["--prompt", "Check service_tier handling"]),
    ({}, ["--codex-config", 'personality="service_tier"']),
    ({"AUTOREVIEW_CODEX_CONFIG": 'service_tier="fast"'}, ["--codex-config", "model_verbosity=low"]),
])
def test_unrelated_arguments_keep_standard_tier(repo, clean_env, env, flags):
    (repo / "app.py").write_text("print(42)\n")
    result = run_entry(repo, {**clean_env, **env}, "--engine", "codex", "--dry-run", *flags)
    assert result.returncode == 0, result.stderr
    assert 'codex_speed: service_tier="default"' in result.stdout


@pytest.mark.parametrize("env,flags", [
    ({}, ["--model", "gpt-6.2-sol"]),
    ({}, ["--model=codex=gpt-6.2-sol"]),
    ({"AUTOREVIEW_MODEL": "gpt-6.2-sol"}, []),
    ({"AUTOREVIEW_CODEX_MODEL": "gpt-6.2-sol"}, []),
    ({}, ["--engine", "pi", "--model", "openai/gpt-6.2-sol"]),
    ({}, ["--engine", "claude", "--fallback-model", "gpt-6.2-sol"]),
])
def test_sol_62_cannot_be_selected(repo, clean_env, env, flags):
    (repo / "app.py").write_text("print(42)\n")
    result = run_entry(repo, {**clean_env, **env}, "--dry-run", *flags)
    assert result.returncode == 1
    assert "gpt-6.2-sol is disabled" in last_error_line(result)
