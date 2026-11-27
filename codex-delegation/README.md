# Codex delegation

This Agent Skill lets Claude Code and Antigravity run computer use and browser
use on Codex. The parent session keeps the task and verifies the result.

Codex runs each task on `gpt-6.2-sol` with effort `high`. A long flow, an action
that cannot be undone, or a retry uses effort `xhigh`.

## Requirements

- Claude Code with the `openai/codex-plugin-cc` plugin, or Antigravity with a
  Codex delegation interface.
- An authenticated Codex CLI 0.159.0 or later.
- Node.js 18.18 or later for the Claude Code plugin.
- Python 3.10 or later to run the static contract tests.

Use the [upstream plugin setup](https://github.com/openai/codex-plugin-cc#install)
to install the plugin. Run `/codex:setup` to check its local requirements and
readiness. This skill does not install a runtime or change model defaults.

## Install

```bash
npx skills add agentstation/skills --skill codex-delegation -g -a codex -a claude-code -y
```

The CLI installs a canonical copy under `~/.agents/skills` and creates harness
links. Installation does not switch the current model or authorize an external
write.

## Use

Ask the agent to do a browser or desktop task through Codex. State the sites,
the steps, the actions to avoid, and the evidence to collect. For an existing
job, give its identifier and the requested status, result, continuation, or
cancellation.

Browser jobs use the owner's existing permissions. They do not need a per-task
site list. Read [the browser procedure](references/native-plugin.md#browser-tasks)
for global origin access and runtime failures.

Read [SKILL.md](SKILL.md) for the workflow. Read
[UPSTREAM.md](UPSTREAM.md) for provenance.

## Check the skill

Run these commands from the repository root:

```bash
python3 -m pytest -p no:cacheprovider -q codex-delegation/tests
./scripts/validate-skills
"${AGENTS_HOME:-$HOME/.agents}/skills/technical-writing/scripts/technical-writing" lint codex-delegation --format text
```

The tests check reference links, the model and effort contract, command
transport constraints, and the structure of the eval fixture. The validator
checks Agent Skills frontmatter. The linter checks durable prose. Each command
must exit with status `0`.

The [trigger cases](evals/evals.json) contain positive and negative examples for
future host evaluation. Static checks validate their structure and coverage.
They do not measure model trigger accuracy. These checks do not start Codex
jobs or make paid model calls.

For a live browser check, delegate a read-only task to Codex. Ask it to open
two public sites outside `[origins].allowed` with its browser tools. Require
URLs, page titles, and visible headings. Check that the browser configuration
stays unchanged. This check starts a real model job. It must report missing
browser tools or denied access, and it must not use HTTP requests or web
search instead.
