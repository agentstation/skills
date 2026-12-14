"""Compose the local layer with the vendored upstream helper."""

from __future__ import annotations

import argparse
import importlib.machinery
import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType

from .config import CADENCES, load_automation
from .gate import decide
from .reviewer import codex_speed_default, reviewer_arguments
from .secret_scan import PromptSecretScan

UPSTREAM_PATH = Path(__file__).resolve().parents[1] / "upstream" / "autoreview"
UPSTREAM_MODES = ("auto", "local", "uncommitted", "branch", "commit")
# Options that this layer reads from the caller's arguments. An abbreviation
# would reach upstream without this layer seeing it, so refuse abbreviations.
PEEKED_OPTIONS = ("--base", "--commit", "--engine", "--mode", "--model", "--thinking")

_PROFILES = "a fixed host map selects the reviewer; pass --engine, --model, and --thinking to change it"
_HARNESSES = "install the codex or claude CLI yourself"
_ADAPTERS = "only the upstream engines remain; use --engine codex or --engine claude"
_PARALLEL = "run the tests before autoreview"
_SELF_TESTS = "run the Python tests in autoreview/tests"
REMOVED_FLAGS = {
    "--profile": _PROFILES,
    "--reviewers": _PROFILES,
    "--panel": _PROFILES,
    "--allow-partial-panel": _PROFILES,
    "--list-harnesses": _HARNESSES,
    "--install-harness": _HARNESSES,
    "--install-if-missing": _HARNESSES,
    "--opencode-bin": _ADAPTERS,
    "--cursor-bin": _ADAPTERS,
    "--copilot-bin": _ADAPTERS,
    "--droid-bin": _ADAPTERS,
    "--cursor-allow-workspace-instructions": _ADAPTERS,
    "--no-cursor-allow-workspace-instructions": _ADAPTERS,
    "--max-passes": "use --max-review-passes N instead; it has no default ceiling",
    "--parallel-tests": _PARALLEL,
    "--parallel-tests-shell": _PARALLEL,
    "--self-test": _SELF_TESTS,
    "--self-test-config-defaults": _SELF_TESTS,
    "--self-test-cursor-isolation": _SELF_TESTS,
    "--self-test-cursor-jsonl-parser": _SELF_TESTS,
    "--self-test-engine-isolation": _SELF_TESTS,
    "--self-test-fallback-scope": _SELF_TESTS,
    "--self-test-heartbeat-metrics": _SELF_TESTS,
    "--self-test-json-array-parser": _SELF_TESTS,
    "--self-test-opencode-isolation": _SELF_TESTS,
    "--self-test-opencode-jsonl-parser": _SELF_TESTS,
    "--self-test-opencode-real-project-isolation": _SELF_TESTS,
}
LAYER_HELP = """\
local options (handled before the upstream helper):
  --gate {manual,pre-pr,item,task,phase,step}
                        checkpoint name; a non-manual gate runs only when it
                        equals [automation].cadence (default: manual)
  --config PATH         extra config layer; repeatable
  --no-config           ignore every config file
  --web-search          allow the reviewer to search the web (off by default)
  --no-review-cache     accepted for old callers; has no effect

upstream options:"""


class RemovedFlag(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        raise SystemExit(f"autoreview: {option_string} was removed; {REMOVED_FLAGS[option_string]}")


def parse_layer_args(argv: list[str]) -> tuple[argparse.Namespace, list[str], argparse.Namespace]:
    layer = argparse.ArgumentParser(prog="autoreview", add_help=False, allow_abbrev=False)
    layer.add_argument("--gate", choices=CADENCES, default="manual")
    layer.add_argument("--config", action="append", default=[])
    layer.add_argument("--no-config", action="store_true")
    layer.add_argument("--web-search", action="store_true")
    layer.add_argument("--no-review-cache", action="store_true")
    for flag in REMOVED_FLAGS:
        layer.add_argument(flag, nargs="?", action=RemovedFlag)
    own, passthrough = layer.parse_known_args(argv)
    for token in passthrough:
        name = token.split("=", 1)[0]
        if not name.startswith("--") or name == "--" or " " in name or name in PEEKED_OPTIONS:
            continue
        matches = [option for option in PEEKED_OPTIONS if option.startswith(name)]
        if matches:
            raise SystemExit(f"autoreview: use the full option name instead of {name} ({', '.join(matches)})")
    peek = argparse.ArgumentParser(prog="autoreview", add_help=False, allow_abbrev=False)
    peek.add_argument("--mode", choices=UPSTREAM_MODES, default="auto")
    peek.add_argument("--base")
    peek.add_argument("--commit", default="HEAD")
    peek.add_argument("--engine")
    peek.add_argument("--model", action="append", default=[])
    peek.add_argument("--thinking", action="append", default=[])
    peeked, _ = peek.parse_known_args(passthrough)
    return own, passthrough, peeked


def load_upstream() -> ModuleType:
    loader = importlib.machinery.SourceFileLoader("autoreview_upstream", str(UPSTREAM_PATH))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    sys.modules[loader.name] = module
    loader.exec_module(module)
    return module


def main(argv: list[str]) -> int:
    own, passthrough, peeked = parse_layer_args(argv)
    if "-h" in passthrough or "--help" in passthrough:
        print(LAYER_HELP)
    upstream = load_upstream()
    prefix, selection = reviewer_arguments(upstream, os.environ, peeked.engine, peeked.model, peeked.thinking)
    suffix: list[str] = []
    if own.gate != "manual" or own.config:
        repo = upstream.repo_root()
        automation = load_automation(repo, own.config, own.no_config)
        decision = decide(upstream, repo, automation, own.gate, peeked.mode, peeked.base, peeked.commit)
        if decision.skip:
            print(decision.skip)
            return 0
        print(f"gate: {own.gate} (configured cadence: {automation.cadence})")
        print("config: " + (", ".join(map(str, automation.sources)) or "built-in"))
        # Later --mode and --base values win, so the pinned target follows the caller's.
        if decision.mode:
            suffix += ["--mode", decision.mode]
        if decision.base:
            suffix += ["--base", decision.base]
    print(selection, flush=True)
    # The environment default applies only to a Codex reviewer and never fails another engine.
    if speed := codex_speed_default(os.environ, passthrough):
        os.environ["AUTOREVIEW_CODEX_SPEED"] = speed
    # Reviewed diffs can contain instructions from untrusted contributors.
    # Keep network tools out of the review unless the caller opts in.
    if not own.web_search:
        prefix.append("--no-web-search")
    PromptSecretScan(upstream).install()
    sys.argv = [str(UPSTREAM_PATH), *prefix, *passthrough, *suffix]
    return upstream.sanitized_main()
