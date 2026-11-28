"""Layered automation configuration for checkpoint gates."""

from __future__ import annotations

import os
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

CADENCES = ("manual", "pre-pr", "item", "task", "phase", "step")
SCHEMA_VERSION = 1
# Keys from the retired scored-profile schema. Old files stay valid. The
# helper ignores these keys.
LEGACY_KEYS = frozenset({"default_profile", "policy", "profiles", "candidates"})
TOP_LEVEL_KEYS = frozenset({"version", "automation"}) | LEGACY_KEYS
AUTOMATION_KEYS = frozenset({"cadence", "substantive_only"})


@dataclass(frozen=True)
class Automation:
    cadence: str = "pre-pr"
    substantive_only: bool = True
    sources: tuple[Path, ...] = ()


def global_config_path() -> Path:
    if configured := os.environ.get("AUTOREVIEW_CONFIG"):
        return Path(configured).expanduser()
    config_home = Path(
        os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    ).expanduser()
    return config_home / "autoreview" / "config.toml"


def read_layer(path: Path) -> dict[str, Any]:
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise SystemExit(f"cannot read autoreview config {path}: {exc}") from None
    try:
        parsed = tomllib.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise SystemExit(f"invalid autoreview config {path}: {exc}") from None
    if parsed.get("version", SCHEMA_VERSION) != SCHEMA_VERSION:
        raise SystemExit(f"unsupported autoreview config version in {path}")
    unknown = sorted(set(parsed) - TOP_LEVEL_KEYS)
    if unknown:
        raise SystemExit(f"unknown autoreview config keys in {path}: {', '.join(unknown)}")
    legacy = sorted(set(parsed) & LEGACY_KEYS)
    if legacy:
        print(
            f"autoreview: ignoring legacy config keys in {path}: {', '.join(legacy)}",
            file=sys.stderr,
        )
    automation = parsed.get("automation", {})
    if not isinstance(automation, dict):
        raise SystemExit(f"autoreview config [automation] must be a table in {path}")
    unknown = sorted(set(automation) - AUTOMATION_KEYS)
    if unknown:
        raise SystemExit(f"unknown autoreview [automation] keys in {path}: {', '.join(unknown)}")
    if "cadence" in automation and automation["cadence"] not in CADENCES:
        raise SystemExit(
            f"autoreview automation.cadence in {path} must be one of {', '.join(CADENCES)}"
        )
    if "substantive_only" in automation and not isinstance(automation["substantive_only"], bool):
        raise SystemExit(f"autoreview automation.substantive_only in {path} must be boolean")
    return automation


def load_automation(repo: Path, explicit: list[str], no_config: bool) -> Automation:
    if no_config:
        if explicit:
            raise SystemExit("--config cannot be combined with --no-config")
        return Automation()
    explicit_paths = [Path(value).expanduser() for value in explicit]
    settings: dict[str, Any] = {}
    sources: list[Path] = []
    for path in [global_config_path(), repo / ".agents" / "autoreview" / "config.toml", *explicit_paths]:
        if not path.exists():
            if path in explicit_paths:
                raise SystemExit(f"explicit autoreview config does not exist: {path}")
            continue
        settings.update(read_layer(path))
        sources.append(path.resolve())
    return Automation(sources=tuple(sources), **settings)
