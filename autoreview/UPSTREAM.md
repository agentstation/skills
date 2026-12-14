# Upstream

AgentStation derives this skill from:

- Repository: https://github.com/openclaw/agent-skills
- Path: `skills/autoreview`
- Imported commit: `966eda5d1c937f05a46ecaa5838d13f6e358e324`
- Imported: 2026-11-27
- Last upstream change to the path: `d6438c24de4220689ef2d9a40335328b2d6112e5`

The previous import was `4d1f51be0f0ea3f8806ef18259348631a731e6f8` on
2026-08-10. That import patched the helper in place.

## Vendored file

`scripts/upstream/autoreview` is an exact copy of the upstream
`skills/autoreview/scripts/autoreview` at the imported commit.

- SHA-256: `aed5c70d6bc3577729d4b236b87ac6704954d6744a510d47d47e4e92080aeb3e`
- Upstream edits: none.

A test compares the file with this digest. Other upstream files are not
vendored. Upstream `SKILL.md`, `references/`, tests, and harness scripts
describe and test the helper. Read them at the imported commit:
https://github.com/openclaw/agent-skills/tree/966eda5d1c937f05a46ecaa5838d13f6e358e324/skills/autoreview

The vendored helper keeps its own model names. Its built-in Codex default is
`gpt-6.1-sol`, which is also the Codex reviewer of the local layer. Its effort
tables name `gpt-6-astra` and `gpt-6.2-sol`. The local layer supplies the
reviewer defaults, so the other names apply only when a caller selects them.

## Local layer

`scripts/autoreview` is the entry point. It loads the vendored helper as a
module and runs it after the local layer. The layer lives in
`scripts/wrapper/`:

| File | Owns |
|---|---|
| `cli.py` | Local options, removed-option messages, and the argument rewrite. |
| `config.py` | The layered `[automation]` config and legacy-key handling. |
| `gate.py` | The cadence gate, the clean-worktree rule, and code-path classification. |
| `reviewer.py` | The fixed reviewer table for each host. |
| `secret_scan.py` | The TruffleHog scan of each outgoing prompt. |

The layer replaces two upstream functions on the loaded module. A call to
`check_review_plan` also scans the final prompts. A call to `run_engine`
refuses a prompt that the scan did not clear. The layer also calls these
upstream names: `ReviewPass`, `SAFE_DIFF_FLAGS`, `choose_target`,
`env_defaults_for`, `find_command`, `git_path_list`, `is_dirty`,
`parse_keyed_options`, `repo_root`, `safe_git_env`, `safe_proxy_url`,
`safe_temp_root`, `sanitized_main`, `untracked_sources`, and
`validate_git_ref`. A test makes sure that each name exists.

## Decisions on earlier divergences

| Divergence | Decision | Reason |
|---|---|---|
| Scored profiles, harness installers, and model-selection policy | Removed | A fixed table in `reviewer.py` selects the reviewer. A removed option stops with a one-line message. |
| OpenCode, Cursor, Copilot, and Droid adapters | Removed | Upstream does not supply them. The removed `--engine` values stop with a one-line message. |
| Local Kimi and Pi adapters | Removed | `--engine kimi` and `--engine pi` now use the upstream adapters and upstream defaults. `tests/test_reviewer.py` covers the `pi` case. |
| `.astro`, `.cjs`, `.cts`, `.mjs`, and `.mts` count as code | Kept in `gate.py` | Upstream has no checkpoint gate. `tests/test_gate.py` covers these suffixes. |
| `docs` is not a non-code path part | Kept in `gate.py` | A `docs` directory can hold source files. Markup suffixes stay outside the code list. `tests/test_gate.py` covers both cases. |
| Fail-closed TruffleHog scan before the model call | Kept in `secret_scan.py` | Upstream is scanner-free by design. The scan reads the exact prompt text and a copy without diff markers, because TruffleHog cannot parse a multiline key behind diff markers. A second scan blocks each private key, including a key that TruffleHog reports as unverified. `tests/test_secret_scan.py` covers a clean scan, findings, a scanner error, a missing scanner, and a real private key in a diff. |
| Regex secret scanner tuning for `synthetic` and TypeScript generics | Removed | The in-house regex scanner is gone. TruffleHog is now the only control before the model call. Coverage is smaller than before. |
| Redaction of deleted credentials | Removed | Removed lines stay in the prompt. TruffleHog refuses the prompt when a removed line holds a live or unknown credential. Rotate the credential, then run again. |
| `.json.gz` decoding | Removed | The change needs edits inside the bundle code of the helper. Upstream refuses binary content, which is safe. |
| 24-hour clean pre-PR attestation | Removed | Each pre-PR gate now calls the model. The layer accepts `--no-review-cache` and ignores it. No caller in `pr` or `plans` needs the cache. |
| `--max-passes` with a default of eight | Removed | Upstream `--max-review-passes` sets a pass budget. It has no default limit. |
| Prompt-boundary test from the byte limit | Removed | It tested the patched helper. Upstream owns the helper tests. |

## Update procedure

1. Copy the upstream helper to `scripts/upstream/autoreview` with no edits.
2. Record the new commit, date, and SHA-256 in this file.
3. Run `python3 -m pytest -p no:cacheprovider -q` in this directory.
4. Run one dry run against a scratch repository.
5. Run `./scripts/validate-skills` from the repository root.

## Reviewer network access

The wrapper disables web search by default. This limits the effect of instructions
in a diff. The caller can opt in with `--web-search`. The reviewer still sends
the scanned bundle to the selected model provider. The wrapper rejects automatic
installation of reviewer tools. See `tests/test_cli.py` for both contracts.
