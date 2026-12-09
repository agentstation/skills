# Codex delegation

This Agent Skill lets a harness that is not Codex run browser use and computer
use on Codex. The parent session keeps the task and verifies the result.

Codex runs a high-priority task on `gpt-6.1-sol` with effort `high`, and a
simple task on `gpt-6.1-terra` with effort `medium`. A long flow, an action
that cannot be undone, or a retry uses `gpt-6.1-sol` with effort `xhigh`.

## Requirements

- An authenticated Codex CLI 0.159.0 or later.
- For browser use: Google Chrome and `chrome-devtools-mcp` on `PATH`.
- For desktop computer use: macOS with the Codex computer-use plugin, and one
  approval by the owner for each application.
- For background jobs in Claude Code: the `openai/codex-plugin-cc` plugin and
  Node.js 18.18 or later.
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

Browser jobs run through `scripts/codex-browser` against a separate agent
Chrome profile. They do not need a per-task site list, and Chrome shows no
consent dialog. The owner signs in to each site one time with
`scripts/codex-browser open`. Read [the browser procedure](references/browser.md)
for the limits and the failure causes.

Desktop jobs run through `scripts/codex-desktop`. Codex asks for approval for
each application, and a job cannot answer that prompt. The owner runs
`scripts/codex-desktop approve APP` one time and selects "Always allow". Read
[the desktop procedure](references/desktop.md) for the limits and the failure
causes.

Read [SKILL.md](SKILL.md) for the workflow. Read
[UPSTREAM.md](UPSTREAM.md) for provenance.

## Check the skill

Run these commands from the repository root:

```bash
python3 -m pytest -p no:cacheprovider -q codex-delegation/tests
./scripts/validate-skills
"${AGENTS_HOME:-$HOME/.agents}/skills/technical-writing/scripts/technical-writing" lint codex-delegation --format text
```

The tests check reference links and the model and effort contract in the text
and in the two scripts. They also check command transport constraints and the
structure of the eval fixture. The validator
checks Agent Skills frontmatter. The linter checks durable prose. Each command
must exit with status `0`.

The [trigger cases](evals/evals.json) contain positive and negative examples for
future host evaluation. Static checks validate their structure and coverage.
They do not measure model trigger accuracy. These checks do not start Codex
jobs or make paid model calls.

For a live browser check, run `scripts/codex-browser run --priority simple`
with a read-only task that opens two public sites. Require URLs, page titles,
and visible headings. This check starts a real model job. It must report
missing browser tools or denied access, and it must not use HTTP requests or
web search instead.
