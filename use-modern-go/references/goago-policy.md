# Goago policy

Use `go tool goago` when the module declares the tool. Use a global `goago`
command only when repository instructions require it. Read the nearest
`.goago.yml` or `.goago.yaml` when one exists.

A goago policy file is optional. The pinned goago version supplies built-in
defaults when no policy file exists.

## Discover the active policy

When the repository owns a goago command, discover the resolved policy before
you choose a Go form:

```sh
go tool goago -list -format json
```

Use each `rules[].enabled` value as the active restriction set. Also read
`policy.ruleSource`, `policy.configPath`, `policy.tests`, and `policy.exclude`.
A `built-in` rule source is a complete policy, not a missing policy. A `config`
rule source records the selected policy file.

An active goago restriction takes priority over a modern form. For example, an
active `no-new-expr` rule excludes expression-based `new`. Keep a generic
operation as a package function when `no-generic-methods` is active.

If the module still pins `github.com/agentstation/ago/cmd/ago`, use `go tool ago`
until the user requests migration. Read legacy `.ago.yml` and `.ago.yaml`
policies too. The `goago` skill includes the migration procedure. Versions of
ago before v0.2.0 do not include the `policy` JSON metadata.

Policy discovery is complete when you know the command form and each enabled
rule from `-list -format json`.

## Verify with goago

Use the same goago command form that supplied the policy:

```sh
go tool goago -stale-ignores -format json ./...
```

Status 0 means the run completed without findings. Status 1 means the run
found a violation or stale ignore. Status 2 means the run was incomplete.
Read the JSON `errors` field before you change source after status 2.

Fix source when the selected goago policy reports a finding. Do not weaken the
policy or add a suppression only to make the check pass.

Verification with goago is complete on status 0 with empty `errors`, or when
the report lists each remaining finding or status 2 error.
