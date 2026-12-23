---
name: use-modern-go
description: Modern Go guidance inside the version and policy of the repository. Use when modernizing Go code, upgrading a module's Go version, or auditing Go style against target-version idioms.
license: Apache-2.0. See LICENSE.upstream for complete terms.
compatibility: Requires Go 1.25 or automatic toolchain switching. The modern-guidelines wrapper needs network access and writes to a user cache on its first run.
metadata:
  author: agentstation
  upstream: https://github.com/JetBrains/go-modern-guidelines
  upstream-commit: c17350498ae6a8f50e0d3882cd0d7fc132b5a233
  upstream-cli-version: v0.1.1
---

# Modern Go

Write Go in one project-selected form. Use modern Go only inside the
repository's compatibility, behavior, and policy boundaries.

## Establish the contract

1. Read the nearest `AGENTS.md` and repository instructions.
2. Locate the applicable `go.work` and `go.mod` files.
3. Record the target Go version for each affected module.
4. Read the affected source, tests, callers, interfaces, and recent changes.
5. State the current behavior and the behavior that the task requires.

The contract is complete when you can state the target Go version of each
affected module and both behaviors.

The declared Go version of the affected module is the default compatibility
boundary. A feature that only the local toolchain accepts is outside it.

For a review or diagnosis, inspect and report. Edit only when the request
includes a change.

## Read modern Go guidance

When auditing Go style or upgrading a module's Go version, run the bundled
[modern-guidelines wrapper](scripts/run-tool.sh) to check version-specific
idioms. For routine Go edits, rely on the repository's `goago`, `go vet`, and
test checks instead of running this tool on every touch. Resolve
`<skill-directory>` to this installed skill's directory.

On Linux or macOS, run:

```sh
sh "<skill-directory>/scripts/run-tool.sh" list --file-path path/to/file.go
```

On Windows PowerShell, run:

```powershell
& '<skill-directory>\scripts\run-tool.ps1' list --file-path path\to\file.go
```

The first run installs the pinned Modern Go Guidelines CLI in a user cache.
Use the host's approval flow when the install needs network or write access.

If no target file exists, pass the known version:

```sh
sh "<skill-directory>/scripts/run-tool.sh" list --go-version 1.24
```

Read the complete output, with no filter and no truncation. Older entries can
still apply to the target version.

Request details only for a relevant guideline:

```sh
sh "<skill-directory>/scripts/run-tool.sh" explain guideline-id
```

If files use different module versions, run `list` once for each version. If
the command is unavailable, use repository evidence and report the skipped
guidance check.

This step is complete after you read the `list` output for each target
version, or when the report names the skipped check.

## Resolve the goago policy

Before a Go code change or review, inspect `go.mod` for this module tool:

```text
tool github.com/agentstation/goago/cmd/goago
```

Also inspect `go.mod` for the legacy `github.com/agentstation/ago/cmd/ago` tool.
Read the repository instructions for a global `goago` command. Install goago or
add a policy only when the user requests adoption.

When the repository uses goago or ago, read
[`references/goago-policy.md`](references/goago-policy.md) before you choose a
Go form. An active goago restriction takes priority over a modern form. If the
`goago` Agent Skill is available, use its complete remediation workflow.

This step is complete when you know the goago command form and the active
rules. It is also complete when the repository uses no goago or ago command.

## Make the change

- Use the newest applicable form that the target version and policy accept.
- Keep new code consistent with the selected project policy.
- Prefer the simplest form that keeps control flow, ownership, and data visible.
- Preserve behavior, exported APIs, wire formats, and error identity unless
  the task changes them.
- Keep the smallest coherent change. Modernize only the code that the task
  changes.
- Prefer the standard library when it provides the required contract.
- Keep ownership with the package or type that owns the domain concept.
- Edit only handwritten project source. Do not edit generated, vendored, or
  third-party code directly.
- Add a regression test when an automated test can reproduce a defect.

Skip a relevant modern guideline only when it would fail to compile, change
required behavior, or violate project policy. Read its `explain` output before
you skip it.

The change is complete when each edited file follows the target version and
the active policy. For a review with no requested change, no edit is necessary.

## Verify the result

1. Run `gofmt` on each changed handwritten Go file.
2. Run the affected package tests.
3. Run the repository's complete Go check when the task scope permits it.
4. Run race or platform checks when the changed behavior depends on them.
5. Run goago when the repository owns an available command. Follow
   [`references/goago-policy.md`](references/goago-policy.md#verify-with-goago).

The verification is complete when each check has a result or a reported
reason for the skip. Report the checks, results, skipped checks, and remaining
uncertainty.
