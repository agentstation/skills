from __future__ import annotations

from pathlib import Path

import pytest

from wrapper.config import Automation, load_automation

NIMBUS_STYLE = """\
version = 1
default_profile = "nimbus"

[profiles.nimbus]
strategy = "score"
reviewers = 1

[policy]
avoid_same_host = true
anthropic_max_effort = "high"

[candidates.sol]
cost = 1.1
"""


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_built_in_defaults_without_files(repo, clean_env):
    assert load_automation(repo, [], False) == Automation()


def test_layers_apply_global_then_repo_then_explicit(repo, clean_env, tmp_path):
    global_path = write(Path(clean_env["XDG_CONFIG_HOME"]) / "autoreview" / "config.toml",
                        '[automation]\ncadence = "task"\nsubstantive_only = false\n')
    repo_path = write(repo / ".agents" / "autoreview" / "config.toml", '[automation]\ncadence = "phase"\n')
    explicit = write(tmp_path / "extra.toml", '[automation]\ncadence = "step"\n')
    assert load_automation(repo, [], False) == Automation("phase", False, (global_path.resolve(), repo_path.resolve()))
    loaded = load_automation(repo, [str(explicit)], False)
    assert (loaded.cadence, loaded.substantive_only) == ("step", False)
    assert loaded.sources[-1] == explicit.resolve()


def test_autoreview_config_replaces_global_path(repo, clean_env, tmp_path, monkeypatch):
    write(Path(clean_env["XDG_CONFIG_HOME"]) / "autoreview" / "config.toml", '[automation]\ncadence = "task"\n')
    other = write(tmp_path / "other.toml", '[automation]\ncadence = "item"\n')
    monkeypatch.setenv("AUTOREVIEW_CONFIG", str(other))
    assert load_automation(repo, [], False).cadence == "item"


def test_legacy_keys_are_accepted_and_ignored(repo, clean_env, tmp_path, capsys):
    path = write(tmp_path / "legacy.toml", NIMBUS_STYLE + '\n[automation]\ncadence = "pre-pr"\n')
    loaded = load_automation(repo, [str(path)], False)
    assert loaded.cadence == "pre-pr"
    assert "ignoring legacy config keys" in capsys.readouterr().err


def test_no_config_ignores_files(repo, clean_env):
    write(repo / ".agents" / "autoreview" / "config.toml", '[automation]\ncadence = "step"\n')
    assert load_automation(repo, [], True) == Automation()


@pytest.mark.parametrize(("text", "message"), [
    ("version = 2\n", "unsupported autoreview config version"),
    ("surprise = 1\n", "unknown autoreview config keys"),
    ('[automation]\ncadence = "weekly"\n', "automation.cadence"),
    ('[automation]\nsubstantive_only = "yes"\n', "must be boolean"),
    ('[automation]\nextra = 1\n', "unknown autoreview [automation] keys"),
    ("automation = 3\n", "must be a table"),
    ("not toml = = 1\n", "invalid autoreview config"),
])
def test_invalid_layers_fail(repo, clean_env, tmp_path, text, message):
    path = write(tmp_path / "bad.toml", text)
    with pytest.raises(SystemExit, match=message.replace("[", r"\[").replace("]", r"\]")):
        load_automation(repo, [str(path)], False)


def test_missing_explicit_config_fails(repo, clean_env, tmp_path):
    with pytest.raises(SystemExit, match="explicit autoreview config does not exist"):
        load_automation(repo, [str(tmp_path / "missing.toml")], False)


def test_config_with_no_config_fails(repo, clean_env, tmp_path):
    with pytest.raises(SystemExit, match="cannot be combined"):
        load_automation(repo, [str(tmp_path / "any.toml")], True)
