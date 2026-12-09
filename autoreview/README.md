# Autoreview

Autoreview sends a code change to a second model for review before you open a
pull request. The reviewer has no access to the repository. The helper
validates the findings and stops after one clean result.

[`SKILL.md`](SKILL.md) holds the agent contract. This page covers install, the
commands that a person runs, and the documents that own each setting.

## Install

```bash
npx skills add agentstation/skills --skill autoreview -g -a codex -a claude-code -y
```

Install [TruffleHog](https://github.com/trufflesecurity/trufflehog) and the
reviewer CLI: `codex` or `claude`. Then set the helper path:

```bash
export AUTOREVIEW="${AGENTS_HOME:-$HOME/.agents}/skills/autoreview/scripts/autoreview"
```

## Quickstart

After the final checks and commit, run the pre-PR gate:

```bash
"$AUTOREVIEW" --gate pre-pr --mode auto
```

The gate reviews the full branch diff. It skips with no model call when the
branch has no code changes. A dirty worktree fails the gate.

Run other modes on request:

```bash
"$AUTOREVIEW" --mode local
"$AUTOREVIEW" --mode branch --base origin/main
"$AUTOREVIEW" --mode commit --commit HEAD
```

Pass `--dry-run` to build and check the review plan without a model call.

## Reviewer

On a Codex host, Claude Opus 5.5 at high effort reviews the change. On all
other hosts, Codex `gpt-6.1-sol` at high effort reviews it. Pass `--engine`,
`--model`, or `--thinking` to change the selection.

## Findings

The default threshold is P0. Pass `--max-priority P1` or a lower priority to
see more findings.

## Documents

- [`SKILL.md`](SKILL.md): gates, modes, reviewer, findings, and safety.
- [`CONFIG.md`](CONFIG.md): config layers and the automation schema.
- [`AGENTS.md`](AGENTS.md): maintenance rules for this skill.
- [`UPSTREAM.md`](UPSTREAM.md): upstream source, local layer, and divergences.

## Maintenance

```bash
cd autoreview && python3 -m pytest -p no:cacheprovider -q
./scripts/validate-skills
```

Run the validator from the repository root.
