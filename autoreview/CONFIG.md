# Autoreview configuration

Config sets the automatic cadence. It does not select the reviewer.

The helper reads these layers in order. A later layer replaces the keys that it
sets:

1. Built-in defaults.
2. `${XDG_CONFIG_HOME:-~/.config}/autoreview/config.toml`.
3. `<repo>/.agents/autoreview/config.toml`.
4. Each `--config PATH`, in the order that you pass them.

Set `AUTOREVIEW_CONFIG` to replace the global path. Pass `--no-config` to read
no file. A run with both `--config` and `--no-config` stops with an error.

## Schema

```toml
version = 1

[automation]
cadence = "pre-pr"
substantive_only = true
```

- `version` must be `1`.
- `cadence` is one of `manual`, `pre-pr`, `item`, `task`, `phase`, or `step`.
  The default is `pre-pr`.
- A `--gate` value runs only when it equals `cadence`. A manual run ignores
  `cadence`.
- With `substantive_only = true`, an automatic gate skips when no changed
  path is code. The default is `true`.
- An unknown key stops the run with an error.

## Legacy keys

Older config files can contain `default_profile`, `[policy]`, `[profiles.*]`,
or `[candidates.*]`. The helper ignores these keys and prints a note on
standard error. Remove them when you next edit the file.

## Reviewer overrides

The reviewer comes from the table in `scripts/wrapper/reviewer.py`. Change it
for one run with `--engine`, `--model`, and `--thinking`. The upstream
environment variables also apply: `AUTOREVIEW_ENGINE`, `AUTOREVIEW_MODEL`,
`AUTOREVIEW_THINKING`, and the engine-keyed forms such as
`AUTOREVIEW_CODEX_MODEL`.
