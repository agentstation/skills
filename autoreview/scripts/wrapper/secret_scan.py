"""Fail-closed TruffleHog scan of each outgoing review prompt.

Upstream is scanner-free by policy. This layer scans the exact prompt text
after the review plan is final and before any reviewer starts. A second hook
on the engine call refuses any prompt that the scan did not clear.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from types import ModuleType

INSTALL_URL = "https://github.com/trufflesecurity/trufflehog#installation"
FINDINGS_EXIT_CODE = 183
TIMEOUT_SECONDS = 600
# `--no-ignore-tag`: a `trufflehog:ignore` comment in reviewed source must not
# waive the scan.
COMMON_FLAGS = ("--fail", "--fail-on-scan-errors", "--no-update", "--no-color", "--no-ignore-tag")
# Each scan is a tuple of TruffleHog flags. The first scan uses all detectors.
# A private key that TruffleHog cannot verify online is "unverified", so the
# second scan blocks each private key that the detector can parse.
SCANS = (
    ("--results=verified,unknown",),
    ("--results=verified,unknown,unverified", "--include-detectors=privatekey"),
)
PROXY_KEYS = ("ALL_PROXY", "HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY",
              "all_proxy", "http_proxy", "https_proxy", "no_proxy")


def without_diff_prefixes(text: str) -> str:
    """Remove the one-character diff marker from each line.

    TruffleHog cannot parse a multiline key while each line starts with a
    diff marker, so the scan also reads this copy.
    """
    return "\n".join(line[1:] if line[:1] in "+- " else line for line in text.split("\n"))


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class PromptSecretScan:
    def __init__(self, upstream: ModuleType) -> None:
        self.upstream = upstream
        self.cleared: set[str] = set()

    def install(self) -> None:
        check_review_plan = self.upstream.check_review_plan
        run_engine = self.upstream.run_engine

        def checked_review_plan(args, prompts):
            check_review_plan(args, prompts)
            if args.dry_run:
                print("secret scan: skipped (dry run starts no reviewer)", flush=True)
                return
            texts = [item.prompt if isinstance(item, self.upstream.ReviewPass) else item for item in prompts]
            self.scan(self.upstream.repo_root(), texts)

        def cleared_engine(args, repo, prompt):
            if digest(prompt) not in self.cleared:
                raise SystemExit(
                    "autoreview: refusing to start the reviewer; the outgoing prompt "
                    "did not pass the pre-model secret scan"
                )
            return run_engine(args, repo, prompt)

        self.upstream.check_review_plan = checked_review_plan
        self.upstream.run_engine = cleared_engine

    def environment(self, repo: Path) -> dict[str, str]:
        env = self.upstream.safe_git_env(repo)
        for key in PROXY_KEYS:
            value = os.environ.get(key)
            if not value:
                continue
            if key.casefold() != "no_proxy" and not self.upstream.safe_proxy_url(value):
                raise SystemExit(
                    f"unsafe credentialed or malformed proxy URL in {key}; "
                    "configure a credential-free proxy URL before running autoreview"
                )
            env[key] = value
        return env

    def scan(self, repo: Path, prompts: list[str]) -> None:
        binary = self.upstream.find_command("trufflehog", repo)
        if not binary:
            raise SystemExit(
                "autoreview: TruffleHog is required for the pre-model secret scan; "
                f"install it, then rerun autoreview: {INSTALL_URL}"
            )
        started = time.monotonic()
        scratch = Path(tempfile.mkdtemp(prefix="autoreview-scan-", dir=self.upstream.safe_temp_root(repo)))
        try:
            for index, prompt in enumerate(prompts, start=1):
                for name, text in ((f"pass-{index}.txt", prompt), (f"pass-{index}.plain.txt", without_diff_prefixes(prompt))):
                    path = scratch / name
                    path.write_text(text, encoding="utf-8")
                    path.chmod(0o600)
            try:
                env = self.environment(repo)
                for flags in SCANS:
                    # Discard scanner output: it can contain the credential.
                    result = subprocess.run(
                        [binary, "filesystem", str(scratch), *flags, *COMMON_FLAGS], cwd=scratch, env=env,
                        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                        timeout=TIMEOUT_SECONDS, check=False,
                    )
                    if result.returncode:
                        break
            except subprocess.TimeoutExpired:
                raise SystemExit(
                    f"autoreview: TruffleHog did not finish in {TIMEOUT_SECONDS} seconds; "
                    "no reviewer was started"
                ) from None
            except OSError as exc:
                raise SystemExit(f"autoreview: TruffleHog could not start ({exc.strerror}); no reviewer was started") from None
        finally:
            shutil.rmtree(scratch, ignore_errors=True)
        if result.returncode == FINDINGS_EXIT_CODE:
            raise SystemExit(
                "TruffleHog found credentials or a private key in the reviewed changes. "
                "Remove or rotate them, then rerun autoreview."
            )
        if result.returncode:
            raise SystemExit(
                f"TruffleHog could not complete the credential scan (exit {result.returncode}); "
                "no reviewer was started. Run trufflehog yourself to see the error."
            )
        self.cleared.update(digest(prompt) for prompt in prompts)
        print(f"secret scan: clean ({len(prompts)} prompt(s), {time.monotonic() - started:.1f}s)", flush=True)
