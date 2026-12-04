---
name: goago
description: Run and remediate the goago restriction-only Go linter. Use when a Go repository uses goago as a module tool, a check, or a policy file, reports goago findings, or needs goago adoption.
license: MIT OR Apache-2.0
compatibility: Requires Go 1.25 or later. Adoption changes go.mod and go.sum. A custom policy also adds .goago.yml. Recognizes projects that still use the former ago name.
metadata:
  author: agentstation
---

# goago

Pronounce `goago` as **go ago**. Use the repository's pinned command and
resolved rule policy.

## Find the contract

1. Read the nearest `AGENTS.md`.
2. Inspect `go.mod` for this tool directive:

   ```text
   tool github.com/agentstation/goago/cmd/goago
   ```

3. Read the nearest `.goago.yml` or `.goago.yaml` when one exists.
4. Use `go tool goago` when the directive exists.
5. Use `goago` only when the repository documents a global installation.
6. Install or add goago only when the user requests adoption or setup. Read
   [`references/adoption.md`](references/adoption.md) for that procedure.

If `go.mod` still pins `github.com/agentstation/ago/cmd/ago` or a legacy
`.ago.yml` or `.ago.yaml` exists, read
[`references/legacy-ago.md`](references/legacy-ago.md).

A goago policy file is optional. The pinned version's built-in defaults are the
resolved policy when no policy file exists.

The contract is complete when you know the command form. It is also complete
when you know that the repository does not use goago.

## Run the check

Discover the active rule policy before the first repair pass:

```sh
go tool goago -list -format json
```

Use each `rules[].enabled` value as the active restriction set. Also read
`policy.ruleSource`, `policy.configPath`, `policy.tests`, and `policy.exclude`.

Run the complete coding-agent check:

```sh
go tool goago -stale-ignores -format json ./...
```

Interpret the exit status with the JSON document:

- Status 0 means the run completed with no findings or stale ignores.
- Status 1 means the run found a violation or stale ignore.
- Status 2 means the run was incomplete. Read `errors` before changing source.

A run is clean only when the status is 0 and `errors` is empty. An empty
`findings` array with errors is an incomplete run.

The check is complete when you record the active rules, the exit status, and
any status 2 errors.

## Repair findings

1. Group findings by `rule` and file.
2. Read each catalogue `rationale` or run `go tool goago -explain <rule>`.
3. Change the smallest source region that violates the selected policy.
4. Preserve behavior unless the user requested a behavior change.
5. Delete each stale ignore after confirming that it suppresses no finding.
6. Run the same JSON command again.
7. Report the exit status, finding count, stale-ignore count, and incomplete errors.

The repair is complete when the run is clean. It is also complete when the
report explains each remaining finding or status 2 error.

Remove a finding with a source change. Do not add or change `.goago.yml` only
to remove a finding. A policy change needs an explicit project decision.

Use a suppression only for a local exception with a concrete reason. Do not add
a suppression only to make the run pass:

```go
//goago:ignore no-goto -- hand-written state machine, see docs/parser.md
goto retry
```

goago never rewrites source. Fixes belong to the coding agent or developer.

## Boundaries

- goago always skips `vendor/` and `testdata/`.
- Exclude patterns are project policy, not a repair shortcut.
- The versioned JSON fields and rule catalogue are the machine contracts.
- CI enforces the policy. This skill guides the local workflow.
