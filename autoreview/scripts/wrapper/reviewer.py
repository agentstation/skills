"""Fixed reviewer selection by host.

Edit this table, not the vendored helper, to change the default reviewers.
A Codex host gets a Claude reviewer. All other hosts get a Codex reviewer.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from types import ModuleType
from typing import NamedTuple


class Reviewer(NamedTuple):
    model: str
    effort: str


# Do not use gpt-6.2-sol here. Its false positive rate is too high for a review.
REVIEWER_BY_ENGINE = {
    "codex": Reviewer("gpt-6.3-astra", "high"),
    "claude": Reviewer("claude-opus-5-6", "high"),
}
CODEX_HOST_ENV = ("CODEX_SANDBOX", "CODEX_THREAD_ID")
CODEX_HOST_ENGINE = "claude"
OTHER_HOST_ENGINE = "codex"
# Upstream defaults Codex to the "ultrafast" service tier, which costs more.
# This layer keeps the standard tier unless the caller selects a tier.
CODEX_SPEED = "default"
REMOVED_ENGINES = frozenset({"copilot", "cursor", "cursor-agent", "droid", "opencode"})


def host_engine(env: Mapping[str, str]) -> str:
    return CODEX_HOST_ENGINE if any(env.get(key) for key in CODEX_HOST_ENV) else OTHER_HOST_ENGINE


def reviewer_arguments(
    upstream: ModuleType,
    env: Mapping[str, str],
    engine: str | None,
    models: list[str],
    efforts: list[str],
) -> tuple[list[str], str]:
    """Return arguments to put before the caller's arguments, plus a source note.

    Explicit --engine, --model, and --thinking values, and the upstream
    AUTOREVIEW_* environment defaults, take precedence over this table.
    """
    prefix: list[str] = []
    if engine:
        source = "explicit --engine"
    elif env.get("AUTOREVIEW_ENGINE", "").strip():
        engine = env["AUTOREVIEW_ENGINE"].strip()
        source = "AUTOREVIEW_ENGINE"
    else:
        engine = host_engine(env)
        source = "Codex host" if engine == CODEX_HOST_ENGINE else "non-Codex host"
        prefix += ["--engine", engine]
    if engine in REMOVED_ENGINES:
        raise SystemExit(f"autoreview: engine {engine!r} was removed; use --engine codex or --engine claude")
    default = REVIEWER_BY_ENGINE.get(engine)
    if default is None:
        return prefix, f"reviewer selection: {engine} ({source}; upstream defaults)"
    for option, values, value in (("model", models, default.model), ("thinking", efforts, default.effort)):
        cli_global, cli_by_engine = upstream.parse_keyed_options(values, option)
        env_global, env_by_engine = upstream.env_defaults_for(option)
        if not (cli_global or cli_by_engine.get(engine) or env_global or env_by_engine.get(engine)):
            prefix += [f"--{option}", f"{engine}={value}"]
    return prefix, f"reviewer selection: {engine} ({source})"


def install_reviewer_policy(upstream: ModuleType) -> None:
    """Apply local policy after upstream resolves model and fallback overrides."""
    # Let upstream parse tier options and apply its usual precedence.
    upstream.DEFAULT_CODEX_SPEED = CODEX_SPEED
    reviewer_args = upstream.reviewer_args

    def checked_reviewers(args):
        reviewers = reviewer_args(args)
        for reviewer in reviewers:
            for models in (reviewer.model, reviewer.fallback_model):
                if models and re.search(r"(?:^|[,/:\s])gpt-6\.2-sol(?:$|[,/:\s])", models, re.IGNORECASE):
                    raise SystemExit("autoreview: gpt-6.2-sol is disabled")
        return reviewers

    upstream.reviewer_args = checked_reviewers
