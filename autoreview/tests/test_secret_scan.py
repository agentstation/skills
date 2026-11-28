from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from conftest import commit, last_error_line, run_entry
from wrapper.secret_scan import PromptSecretScan, digest, without_diff_prefixes

GIT = shutil.which("git")
SENTINEL = "SCANNER-OUTPUT-SENTINEL"


@pytest.fixture
def git_dir(tmp_path: Path) -> str:
    """A PATH entry with git and nothing else, so no installed scanner leaks in."""
    directory = tmp_path / "git-only"
    directory.mkdir()
    (directory / "git").symlink_to(GIT)
    return str(directory)


def stub(directory: Path, name: str, body: str) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / name
    path.write_text("#!/bin/sh\n" + body, encoding="utf-8")
    path.chmod(0o755)
    return path


def fake_trufflehog(directory: Path, code: int, log: Path) -> None:
    stub(directory, "trufflehog",
         f'echo "$@" >> "{log}"\ncat "$2"/pass-*.txt >> "{log}"\n'
         f'echo {SENTINEL}\necho {SENTINEL} >&2\nexit {code}\n')


def test_clean_scan_clears_exact_prompts(upstream, repo, tmp_path, monkeypatch, capsys, git_dir):
    log = tmp_path / "scan.log"
    fake_trufflehog(tmp_path / "bin", 0, log)
    monkeypatch.setenv("PATH", os.pathsep.join([str(tmp_path / "bin"), git_dir]))
    scan = PromptSecretScan(upstream)
    scan.scan(repo, ["first prompt", "second prompt"])
    assert scan.cleared == {digest("first prompt"), digest("second prompt")}
    recorded = log.read_text(encoding="utf-8")
    assert recorded.startswith("filesystem ")
    for flag in ("--results=verified,unknown", "--fail", "--fail-on-scan-errors", "--no-update"):
        assert flag in recorded
    assert "--results=verified,unknown,unverified --include-detectors=privatekey" in recorded
    assert "first prompt" in recorded and "second prompt" in recorded
    output = capsys.readouterr()
    assert SENTINEL not in output.out + output.err
    assert "secret scan: clean (2 prompt(s)" in output.out


@pytest.mark.parametrize(("code", "message"), [
    (183, "TruffleHog found credentials or a private key"),
    (2, r"TruffleHog could not complete the credential scan \(exit 2\)"),
])
def test_scanner_failures_fail_closed(upstream, repo, tmp_path, monkeypatch, capsys, git_dir, code, message):
    fake_trufflehog(tmp_path / "bin", code, tmp_path / "scan.log")
    monkeypatch.setenv("PATH", os.pathsep.join([str(tmp_path / "bin"), git_dir]))
    scan = PromptSecretScan(upstream)
    with pytest.raises(SystemExit, match=message):
        scan.scan(repo, ["prompt"])
    assert not scan.cleared
    output = capsys.readouterr()
    assert SENTINEL not in output.out + output.err


def test_missing_scanner_fails_closed(upstream, repo, monkeypatch, git_dir):
    monkeypatch.setenv("PATH", git_dir)
    with pytest.raises(SystemExit, match="TruffleHog is required"):
        PromptSecretScan(upstream).scan(repo, ["prompt"])


def test_engine_hook_refuses_unscanned_prompt(upstream):
    calls = []
    upstream.run_engine = lambda args, repo, prompt: calls.append(prompt) or "{}"
    scan = PromptSecretScan(upstream)
    scan.install()
    with pytest.raises(SystemExit, match="did not pass the pre-model secret scan"):
        upstream.run_engine(None, Path("."), "unscanned")
    scan.cleared.add(digest("scanned"))
    assert upstream.run_engine(None, Path("."), "scanned") == "{}"
    assert calls == ["scanned"]


@pytest.mark.parametrize("code", [None, 183, 2])
def test_reviewer_never_starts_without_clean_scan(repo, clean_env, tmp_path, git_dir, code):
    commit(repo, {"app.py": "def add(a, b):\n    return a - b\n"}, "change")
    bin_dir = tmp_path / "bin"
    marker = tmp_path / "engine-ran"
    stub(bin_dir, "fake-codex", f'touch "{marker}"\nexit 1\n')
    if code is not None:
        fake_trufflehog(bin_dir, code, tmp_path / "scan.log")
    env = {**clean_env, "PATH": os.pathsep.join([str(bin_dir), git_dir, "/usr/bin", "/bin"]),
           "CODEX_BIN": str(bin_dir / "fake-codex")}
    result = run_entry(repo, env, "--mode", "branch", "--base", "main")
    assert result.returncode != 0
    assert not marker.exists()
    assert "TruffleHog" in last_error_line(result)
    assert SENTINEL not in result.stdout + result.stderr


def test_diff_markers_are_removed_from_each_line():
    assert without_diff_prefixes("+added\n-removed\n context\nplain\n") == "added\nremoved\ncontext\nplain\n"


@pytest.mark.skipif(not (shutil.which("trufflehog") and shutil.which("openssl")), reason="needs trufflehog and openssl")
@pytest.mark.parametrize("marker", ["", "+", "-"])
def test_real_scanner_blocks_private_key_in_diff(upstream, repo, tmp_path, marker):
    key = subprocess.run(
        ["openssl", "genrsa", "2048"], capture_output=True, text=True, check=True,
    ).stdout
    prompt = "diff --git a/k.pem b/k.pem\n" + "".join(marker + line + "\n" for line in key.splitlines())
    scan = PromptSecretScan(upstream)
    with pytest.raises(SystemExit, match="TruffleHog found credentials or a private key"):
        scan.scan(repo, [prompt])
    assert not scan.cleared


@pytest.mark.skipif(not (shutil.which("trufflehog") and shutil.which("openssl")), reason="needs trufflehog and openssl")
@pytest.mark.parametrize("with_key", [False, True])
def test_real_scanner_blocks_committed_private_key(repo, clean_env, tmp_path, git_dir, with_key):
    """The helper's own diff rendering reaches the real scanner."""
    source = "def add(a, b):\n    return a - b\n"
    if with_key:
        key = subprocess.run(["openssl", "genrsa", "2048"], capture_output=True, text=True, check=True).stdout
        source += f'DEPLOY_KEY = """{key}"""\n'
    commit(repo, {"app.py": source}, "change")
    bin_dir = tmp_path / "bin"
    marker = tmp_path / "engine-ran"
    stub(bin_dir, "fake-codex", f'touch "{marker}"\nexit 1\n')
    (bin_dir / "trufflehog").symlink_to(shutil.which("trufflehog"))
    env = {**clean_env, "PATH": os.pathsep.join([str(bin_dir), git_dir, "/usr/bin", "/bin"]),
           "CODEX_BIN": str(bin_dir / "fake-codex")}
    result = run_entry(repo, env, "--mode", "branch", "--base", "main")
    assert result.returncode != 0
    assert marker.exists() is not with_key
    if with_key:
        assert "TruffleHog found credentials or a private key" in last_error_line(result)


@pytest.mark.skipif(not (shutil.which("trufflehog") and shutil.which("openssl")), reason="needs trufflehog and openssl")
def test_real_scanner_ignores_suppression_comments_in_reviewed_source(upstream, repo):
    key = subprocess.run(
        ["openssl", "genrsa", "2048"], capture_output=True, text=True, check=True,
    ).stdout
    prompt = key.rstrip("\n") + "  # trufflehog:ignore\n"
    scan = PromptSecretScan(upstream)
    with pytest.raises(SystemExit, match="TruffleHog found credentials or a private key"):
        scan.scan(repo, [prompt])
    assert not scan.cleared
