import os
import shutil
import subprocess

import pytest


def test_codex_accepts_isolation_flags_for_dotted_workspace(upstream, tmp_path):
    codex = shutil.which("codex")
    if not codex:
        pytest.skip("Codex CLI is not installed")
    workspace = tmp_path / "review.workspace"
    workspace.mkdir()
    (tmp_path / "codex").mkdir()
    flags = upstream.codex_config_isolation_flags(workspace, tmp_path / "runtime")
    result = subprocess.run(
        [codex, *flags, "features", "list"], cwd=workspace,
        env={"PATH": os.environ["PATH"], "HOME": str(tmp_path), "CODEX_HOME": str(tmp_path / "codex")},
        capture_output=True, text=True, timeout=15,
    )
    assert result.returncode == 0, result.stderr


def test_codex_runtime_sees_atomic_credential_refresh(upstream, repo, tmp_path, monkeypatch):
    home = tmp_path / "codex"
    home.mkdir()
    monkeypatch.setenv("CODEX_HOME", str(home))
    auth = home / "auth.json"
    auth.write_text("{}")
    runtime = tmp_path / "runtime"
    assert upstream.prepare_codex_runtime_auth(repo, runtime)
    replacement = home / "new.json"
    replacement.write_text('{"generation": 2}')
    replacement.replace(auth)
    assert (runtime / "auth.json").read_text() == '{"generation": 2}'
