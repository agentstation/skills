# Projects that still use ago

Before v0.3.0, the tool used the name `ago`. If `go.mod` still pins
`github.com/agentstation/ago/cmd/ago`, use `go tool ago` for the commands in
[`SKILL.md`](../SKILL.md) until the user requests migration. Versions before
v0.2.0 do not include the `policy` JSON metadata. Report that limitation.

Read legacy `.ago.yml` and `.ago.yaml` policies too. goago accepts these files
and `//ago:ignore` directives so migration does not remove restrictions or
exceptions. Do not create a second policy file.

When the user requests migration, follow the
[migration guide](https://github.com/agentstation/goago/blob/main/docs/migration.md).
Replace the old module tool, commands, policy filenames, and suppression
prefixes. Preserve the policy and each suppression reason.

Legacy checks are complete when the report states the check result and any
v0.2.0 metadata limitation. Migration is complete when the module tool,
commands, policy files, and suppression prefixes use goago and the check is
clean.
