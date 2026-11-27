from __future__ import annotations

import pytest

from wrapper.reviewer import codex_speed_default, reviewer_arguments

CODEX = ["--engine", "codex", "--model", "codex=gpt-6.2-sol", "--thinking", "codex=high"]
CLAUDE = ["--engine", "claude", "--model", "claude=claude-opus-5-5", "--thinking", "claude=high"]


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
    assert select(upstream, clean_env, efforts=["xhigh"])[0] == ["--engine", "codex", "--model", "codex=gpt-6.2-sol"]
    assert select(upstream, clean_env, models=["codex=gpt-6-sol"], efforts=["codex=low"])[0] == ["--engine", "codex"]


def test_keyed_value_for_other_engine_does_not_apply(upstream, clean_env):
    assert select(upstream, clean_env, engine="claude", models=["codex=gpt-6-sol"])[0] == CLAUDE[2:]


def test_environment_overrides_win(upstream, clean_env, monkeypatch):
    monkeypatch.setenv("AUTOREVIEW_ENGINE", "claude")
    monkeypatch.setenv("AUTOREVIEW_CLAUDE_MODEL", "claude-sonnet-5-5")
    prefix, note = select(upstream, {**clean_env, "AUTOREVIEW_ENGINE": "claude"})
    assert prefix == ["--thinking", "claude=high"]
    assert note == "reviewer selection: claude (AUTOREVIEW_ENGINE)"


def test_engine_outside_table_uses_upstream_defaults(upstream, clean_env):
    assert select(upstream, clean_env, engine="pi") == ([], "reviewer selection: pi (explicit --engine; upstream defaults)")


@pytest.mark.parametrize("engine", ["opencode", "cursor", "cursor-agent"])
def test_removed_engine_fails(upstream, clean_env, engine):
    with pytest.raises(SystemExit, match=f"engine '{engine}' was removed"):
        select(upstream, clean_env, engine=engine)


def test_codex_speed_defaults_to_standard_tier():
    assert codex_speed_default({}, ["--mode", "branch"]) == "default"


@pytest.mark.parametrize(
    ("env", "arguments"),
    [
        ({"AUTOREVIEW_CODEX_SPEED": "fast"}, []),
        ({"AUTOREVIEW_CODEX_CONFIG": 'service_tier="flex"'}, []),
        ({}, ["--codex-speed", "ultrafast"]),
        ({}, ["--codex-speed=fast"]),
        ({}, ["--codex-config", 'service_tier="fast"']),
    ],
)
def test_caller_selected_codex_tier_wins(env, arguments):
    assert codex_speed_default(env, arguments) is None
