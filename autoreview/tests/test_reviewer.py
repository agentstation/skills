from __future__ import annotations

import pytest

from conftest import run_entry
from wrapper.reviewer import reviewer_arguments

CODEX = ["--engine", "codex", "--model", "codex=gpt-6.3-astra", "--thinking", "codex=high"]
CLAUDE = ["--engine", "claude", "--model", "claude=claude-opus-5-6", "--thinking", "claude=high"]


def select(upstream, env, engine=None, models=(), efforts=()):
    return reviewer_arguments(upstream, env, engine, list(models), list(efforts))


def test_other_host_uses_codex(upstream, clean_env):
    prefix, note = select(upstream, clean_env)
    assert prefix == CODEX
    assert note == "reviewer selection: codex (non-Codex host)"


@pytest.mark.parametrize("marker", ["CODEX_SANDBOX", "CODEX_THREAD_ID"])
def test_codex_host_uses_claude(upstream, clean_env, marker):
    prefix, note = select(upstream, {**clean_env, marker: "test"})
    assert prefix == CLAUDE
    assert note == "reviewer selection: claude (Codex host)"


def test_empty_host_marker_is_not_a_codex_host(upstream, clean_env):
    assert select(upstream, {**clean_env, "CODEX_THREAD_ID": ""})[0] == CODEX


def test_explicit_engine_keeps_table_defaults(upstream, clean_env):
    assert select(upstream, clean_env, engine="claude")[0] == CLAUDE[2:]
    assert select(upstream, {**clean_env, "CODEX_THREAD_ID": "x"}, engine="codex")[0] == CODEX[2:]


def test_explicit_model_and_thinking_win(upstream, clean_env):
    assert select(upstream, clean_env, models=["gpt-6-sol"])[0] == ["--engine", "codex", "--thinking", "codex=high"]
    assert select(upstream, clean_env, efforts=["xhigh"])[0] == ["--engine", "codex", "--model", "codex=gpt-6.3-astra"]
    assert select(upstream, clean_env, models=["codex=gpt-6-sol"], efforts=["codex=low"])[0] == ["--engine", "codex"]


def test_keyed_value_for_other_engine_does_not_apply(upstream, clean_env):
    assert select(upstream, clean_env, engine="claude", models=["codex=gpt-6-sol"])[0] == CLAUDE[2:]


def test_environment_overrides_win(upstream, clean_env, monkeypatch):
    monkeypatch.setenv("AUTOREVIEW_ENGINE", "claude")
    monkeypatch.setenv("AUTOREVIEW_CLAUDE_MODEL", "claude-sonnet-5-6")
    prefix, note = select(upstream, {**clean_env, "AUTOREVIEW_ENGINE": "claude"})
    assert prefix == ["--thinking", "claude=high"]
    assert note == "reviewer selection: claude (AUTOREVIEW_ENGINE)"


def test_engine_outside_table_uses_upstream_defaults(upstream, clean_env):
    assert select(upstream, clean_env, engine="pi") == ([], "reviewer selection: pi (explicit --engine; upstream defaults)")


@pytest.mark.parametrize("engine", ["opencode", "cursor", "cursor-agent"])
def test_removed_engine_fails(upstream, clean_env, engine):
    with pytest.raises(SystemExit, match=f"engine '{engine}' was removed"):
        select(upstream, clean_env, engine=engine)


def test_codex_speed_defaults_to_standard_tier(repo, clean_env):
    (repo / "app.py").write_text("print(42)\n")
    result = run_entry(repo, clean_env, "--engine", "codex", "--dry-run")
    assert result.returncode == 0, result.stderr
    assert 'codex_speed: service_tier="default"' in result.stdout


@pytest.mark.parametrize(
    ("env", "arguments", "speed"),
    [
        ({"AUTOREVIEW_CODEX_SPEED": "fast"}, [], "fast"),
        ({"AUTOREVIEW_CODEX_CONFIG": 'service_tier="flex"'}, [], None),
        ({}, ["--model", "gpt-6.1-sol", "--codex-speed", "ultrafast"], "ultrafast"),
        ({}, ["--codex-speed", "ultrafast"], "default"),
        ({}, ["--codex-speed=fast"], "fast"),
        ({}, ["--codex-config", 'service_tier="fast"'], None),
    ],
)
def test_codex_tier_respects_model_support(repo, clean_env, env, arguments, speed):
    (repo / "app.py").write_text("print(42)\n")
    result = run_entry(repo, {**clean_env, **env}, "--engine", "codex", "--dry-run", *arguments)
    assert result.returncode == 0, result.stderr
    if speed is None:
        assert "codex_config_keys: service_tier" in result.stdout
        assert "codex_speed:" not in result.stdout
    else:
        assert f'codex_speed: service_tier="{speed}"' in result.stdout
