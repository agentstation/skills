from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
ENTRY = SCRIPTS / "autoreview"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRIPTS))

from wrapper.cli import load_upstream  # noqa: E402


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout


def commit(repo: Path, files: dict[str, str], message: str) -> None:
    for name, text in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A repository with `main` and a checked-out `feature` branch."""
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.email", "test@example.invalid")
    git(root, "config", "user.name", "Test")
    git(root, "config", "commit.gpgsign", "false")
    commit(root, {"app.py": "def add(a, b):\n    return a + b\n"}, "base")
    git(root, "switch", "-q", "-c", "feature")
    return root


@pytest.fixture
def clean_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    """Process environment with no host markers, reviewer overrides, or user config."""
    for key in list(os.environ):
        if key.startswith(("AUTOREVIEW_", "CODEX_")):
            monkeypatch.delenv(key)
    xdg = tmp_path / "xdg"
    xdg.mkdir()
    monkeypatch.setenv("XDG_CONFIG_HOME", str(xdg))
    return dict(os.environ)


@pytest.fixture
def upstream():
    return load_upstream()


def run_entry(repo: Path, env: dict[str, str], *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(ENTRY), *args], cwd=repo, env=env,
        capture_output=True, text=True, timeout=120, check=False,
    )


def last_error_line(result: subprocess.CompletedProcess[str]) -> str:
    # Some interpreters print unrelated hashlib warnings first. The exit
    # message is always the last line.
    return result.stderr.strip().splitlines()[-1]
