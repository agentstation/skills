"""Checkpoint gates: cadence match, pre-PR cleanliness, and substantive code."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from types import ModuleType

from .config import Automation

SUBSTANTIVE_CODE_SUFFIXES = frozenset({
    ".astro", ".bash", ".c", ".cc", ".cjs", ".clj", ".cljs", ".cpp", ".cs",
    ".css", ".cts", ".dart", ".ex", ".exs", ".fish", ".go", ".h", ".hh",
    ".hpp", ".html", ".java", ".js", ".jsx", ".kt", ".kts", ".lua", ".m",
    ".mjs", ".mm", ".mts", ".php", ".proto", ".py", ".rb", ".rs", ".scala",
    ".scss", ".sh", ".sol", ".sql", ".svelte", ".swift", ".ts", ".tsx",
    ".vue", ".wasm", ".zig", ".zsh",
})
# `docs` is not here: documentation directories hold handwritten files, and
# `docs` is also a route segment inside real source trees. Markup suffixes
# stay outside SUBSTANTIVE_CODE_SUFFIXES, so prose is still excluded.
NONSUBSTANTIVE_PATH_PARTS = frozenset({
    ".changeset", ".github", ".vscode", "build", "coverage", "dist",
    "generated", "node_modules", "target", "vendor",
})
NONSUBSTANTIVE_FILENAMES = frozenset({
    "cargo.lock", "changelog", "changelog.md", "license", "license.md",
    "package-lock.json", "pnpm-lock.yaml", "readme", "readme.md", "yarn.lock",
})

CADENCE_SKIP = "autoreview skipped: checkpoint {gate!r} does not match configured cadence {cadence!r}"
DIRTY_PRE_PR = (
    "pre-PR autoreview requires a clean worktree so the complete branch diff "
    "can be reviewed; commit or stash local changes first"
)
NO_SUBSTANTIVE_SKIP = "autoreview skipped: automatic checkpoint contains no substantive code changes"


@dataclass(frozen=True)
class Decision:
    skip: str | None = None
    mode: str | None = None
    base: str | None = None


def is_substantive_code_path(raw_path: str, *, target: str = "local") -> bool:
    path = PurePosixPath(raw_path)
    name = path.name.lower()
    if {part.lower() for part in path.parts} & NONSUBSTANTIVE_PATH_PARTS:
        return False
    if name in NONSUBSTANTIVE_FILENAMES:
        return False
    if (
        ".config." in name
        or name.startswith("config.")
        or name.startswith("tsconfig")
        or name.endswith(".generated.ts")
        or name.endswith(".generated.js")
    ):
        return False
    return path.suffix.lower() in SUBSTANTIVE_CODE_SUFFIXES or (target == "branch" and path.name.endswith(".sql.gz"))


def changed_paths(upstream: ModuleType, repo: Path, target: str, ref: str | None, commit: str) -> set[str]:
    flags = upstream.SAFE_DIFF_FLAGS
    if target == "local":
        staged_base = ("--end-of-options", ref) if ref is not None else ()
        names = set(upstream.git_path_list(repo, "diff", *flags, "--name-only", "--cached", "-z", *staged_base))
        names.update(upstream.git_path_list(repo, "diff", *flags, "--name-only", "-z"))
        names.update(path for path in upstream.untracked_sources(repo).files if not path.endswith("/"))
        return names
    if target == "branch":
        ref = upstream.validate_git_ref(repo, ref, "base")
        return set(upstream.git_path_list(
            repo, "diff", *flags, "--name-only", "-z", "--end-of-options", f"{ref}...HEAD",
        ))
    commit = upstream.validate_git_ref(repo, commit, "commit")
    return set(upstream.git_path_list(
        repo, "show", *flags, "--name-only", "--format=", "-z", "--end-of-options", commit,
    ))


def decide(
    upstream: ModuleType,
    repo: Path,
    automation: Automation,
    gate: str,
    mode: str,
    base: str | None,
    commit: str,
) -> Decision:
    """Apply the checkpoint gates in a fixed order before any reviewer starts."""
    if gate == "manual":
        return Decision()
    if gate != automation.cadence:
        return Decision(skip=CADENCE_SKIP.format(gate=gate, cadence=automation.cadence))
    if gate == "pre-pr":
        if upstream.is_dirty(repo):
            raise SystemExit(DIRTY_PRE_PR)
        if mode == "auto":
            mode = "branch"
    if not automation.substantive_only:
        return Decision(mode=mode)
    target, ref = upstream.choose_target(repo, mode, base)
    paths = changed_paths(upstream, repo, target, ref, commit)
    if not any(is_substantive_code_path(path, target=target) for path in paths):
        return Decision(skip=NO_SUBSTANTIVE_SKIP)
    # Pin the resolved target so the review covers the diff that this gate classified.
    return Decision(mode=target, base=ref)
