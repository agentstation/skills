---
name: autoreview
description: Isolated second-model code review. Use before a substantive-code PR, at configured checkpoints, or when the user explicitly requests autoreview.
---

# Autoreview

The helper sends a frozen review bundle to a second model. The model reviews
the bundle without access to the repository. The helper validates the findings
and stops after one clean result.

Set the helper path:

```bash
export AUTOREVIEW="${AGENTS_HOME:-$HOME/.agents}/skills/autoreview/scripts/autoreview"
```

## Pre-PR gate

Before you push a branch or open a PR, verify and commit the change. Then run:

```bash
"$AUTOREVIEW" --gate pre-pr --mode auto
```

- The gate reviews the full branch diff. Pass `--base <ref>` to set the base.
- A dirty worktree fails the gate.
- A branch without code changes skips with no model call. Documentation,
  config, metadata, generated files, and lock files are not code.
- If you accept a finding, fix it, verify it, and commit it. Then run the gate
  again.

## Configured checkpoints

Config can move the automatic cadence to `item`, `task`, `phase`, or `step`.
At that plan boundary, run the matching gate:

```bash
"$AUTOREVIEW" --gate phase --mode auto
```

A gate that does not match the cadence skips. Read [`CONFIG.md`](CONFIG.md)
before you change a config file.

## Manual review

A manual request runs at all cadences:

```bash
"$AUTOREVIEW" --mode local
"$AUTOREVIEW" --mode branch --base origin/main
"$AUTOREVIEW" --mode commit --commit HEAD
```

## Reviewer

A fixed table in `scripts/wrapper/reviewer.py` selects the reviewer:

| Host | Engine | Model | Effort |
|---|---|---|---|
| Codex (`CODEX_SANDBOX` or `CODEX_THREAD_ID` is set) | `claude` | `claude-opus-5-5` | `high` |
| All other hosts | `codex` | `gpt-6.1-sol` | `high` |

Do not select `gpt-6.2-sol` as a reviewer. Its false positive rate is too
high.

A Codex reviewer uses the standard service tier. Pass `--codex-speed` to select
a different tier.

Pass `--engine`, `--model`, or `--thinking` to change the selection. For a
high-risk change, run the review two times, one time for each engine:

```bash
"$AUTOREVIEW" --mode branch --base origin/main --engine codex
"$AUTOREVIEW" --mode branch --base origin/main --engine claude
```

## Findings

- Verify each finding against the real code path.
- Accept a concrete defect that the reviewed change adds.
- Reject speculative edge cases, unrelated cleanup, and broad redesigns.
- Keep each fix inside the original task and its public contract.
- Stop on a clean exit.

The default threshold is P0. Widen it only on request:

```bash
"$AUTOREVIEW" --max-priority P1
```

Stop and report when a finding needs a new protocol, schema, storage layout,
public API, release process, or owner boundary. Also stop after two fix cycles
that do not converge.

## Large reviews

The helper splits a large diff into passes and has no default pass limit. Pass
`--max-review-passes N` to stop before a model call when the plan needs more
than N passes. Prefer a smaller change when the diff is too large.

## Safety

- TruffleHog scans each outgoing prompt before the model call. A credential, a
  scanner error, or a missing scanner stops the run.
- Each private key in the diff stops the run, including a test fixture and a
  key on a removed line. No option turns this off. Remove the key from the
  reviewed range, then run again.
- A `trufflehog:ignore` comment in reviewed source does not waive the scan.
- The scan finds credentials with a known format. It does not find a plain
  password literal, so do not put one in the reviewed range.
- On a Codex host, the Claude reviewer needs network access and a writable
  temporary directory. A read-only Codex sandbox cannot start it.
- The reviewer runs in an empty temporary workspace. The helper turns off
  repository instructions, plugins, hooks, and MCP servers.
- Codex ignores the user config and gets read-only file access. Claude runs in
  safe mode, and web search is its only tool. Pass `--no-web-search` to remove
  web search.
- The helper never pushes, commits, or changes the reviewed repository.

Removed options, such as `--profile` and `--max-passes`, stop with a one-line
message that names the replacement.

## Completion

The review is complete when the report names the reviewer, each accepted or
rejected finding, and the final result. The final result is a clean exit, a
skipped gate, or a stop with its reason.
