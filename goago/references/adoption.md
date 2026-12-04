# Adopt goago

Use this procedure only when the user requests adoption or setup.

1. Add the pinned module tool.

   ```sh
   go get -tool github.com/agentstation/goago/cmd/goago@latest
   ```

2. Inspect the built-in policy.

   ```sh
   go tool goago -list -format json
   ```

3. Run `go tool goago -stale-ignores -format json ./...`.
4. Add the goago command to the repository's existing check target and CI.
5. Add the required command to `AGENTS.md`.
6. If the user requests a custom policy, run `go tool goago -init`. Review the
   new `.goago.yml`, then commit it. The command writes at the `go.mod` or
   `go.work` root and refuses to create a competing child policy.
7. Commit `go.mod`, `go.sum`, and the authorized integration files.

The adoption is complete when the check target runs goago and the commit holds
these files. For a custom policy, the commit also holds `.goago.yml`.
