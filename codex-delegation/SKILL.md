---
name: codex-delegation
description: Run a computer-use or browser-use task on Codex from a harness that is not Codex, or manage that Codex job. Use when the parent session must operate a browser, a website, or a desktop application. Do not use for code implementation, investigation, rescue, code review, model advice, Codex product questions, or structured autoreview.
compatibility: Requires an authenticated Codex CLI. Browser use requires Google Chrome and chrome-devtools-mcp. Desktop computer use requires macOS and one approval by the owner for each application.
---

# Codex delegation

A non-Codex harness uses this skill to run browser or computer use on Codex.
Use it when you need Codex's isolated Chrome profile or lack native computer
use. The parent session keeps ownership of the task and its result. Delegate
only work that the user or active workflow authorizes.

On a Codex host, use the native browser and computer tools. Do not delegate to
another Codex job. On Claude Code with Opus 5.6, prefer native computer use
for desktop tasks when enabled. Reserve this skill for Codex's isolated
browser profile or Codex-specific flows.

## Model

| Task | Model | Effort |
|---|---|---|
| High-priority browser use or computer use | `gpt-6.1-sol` | `high` |
| Simple browser use or computer use | `gpt-6.1-terra` | `medium` |
| A long flow, an action that cannot be undone, or a retry | `gpt-6.1-sol` | `xhigh` |

A task is simple when it reads or checks a small number of pages and changes
nothing. A task is high priority when it signs in, submits a form, changes
data, has many steps, or gives evidence for a decision. If you are not sure,
use high priority.

A prompt that names a model does not select it. If the host rejects the pair,
report the limitation. Do not silently change the model or effort.

## Prepare the assignment

1. Read the repository instructions if the task uses a repository.
2. State the sites or applications, the steps, and the evidence to collect.
3. State the actions that the job must not take, such as account changes.
4. State the stop condition.
5. For a long task, save the text in a file. Tell Codex to read the file first.
6. If a step changes something, read
   [the confirmation procedure](references/confirmations.md). The user must
   confirm some actions. For some of them, an approval in the assignment does
   not count.

Require the job to report URLs, page titles, visible results, errors, and
unknowns.

The assignment is complete when it states the sites or applications, the
steps, the prohibited actions, the stop condition, and the evidence to collect.

## Dispatch

### Browser use

Use `scripts/codex-browser` in this skill directory from any harness. It
starts the agent Chrome profile, selects the model from the priority, and runs
`codex exec` with the Chrome DevTools MCP server.

```bash
scripts/codex-browser run --priority simple --task-file /absolute/task.txt
```

Use `--priority high` for a high-priority task, and add `--effort xhigh` for
the third row of the table. Read
[the browser procedure](references/browser.md) before the first dispatch. It
gives the sign-in step, the limits, and the failure causes.

Do not attach a job to the owner's primary Chrome profile. Chrome shows a
consent dialog for each such connection, and a job cannot answer it.

### Desktop computer use

Use `scripts/codex-desktop` in this skill directory from any harness on macOS.
It selects the model from the priority and runs `codex exec`.

```bash
scripts/codex-desktop run --priority simple --task-file /absolute/task.txt
```

Read [the desktop procedure](references/desktop.md) before the first dispatch.
It gives the approval step, the limits, and the failure causes.

Codex asks for approval for each application, and a job cannot answer the
prompt. If the job reports that computer use was not approved, stop. Tell the
user to run `scripts/codex-desktop approve` for that application and to select
"Always allow". Do not retry, do not answer the prompt for the user, and do
not change Codex settings.

### A job that stops with a question

A headless job cannot ask the user a question, so it stops with the question.
Show that question to the user. Send the answer of the user to the same job
with the `resume` command of the same script. Never answer for the user. Read
[the confirmation procedure](references/confirmations.md) first.

### Other dispatch routes

For Claude Code, `openai/codex-plugin-cc` is an alternative for a job that
must run in the background. Read
[the native plugin procedure](references/native-plugin.md) first. For another
harness, use only `scripts/codex-browser` or `scripts/codex-desktop`. Do not
invent plugin commands, model switching, or message channels.

If the native plugin cannot express the task, read
[the companion constraints](references/companion.md) before direct companion
use. If an existing local stop wrapper applies, read
[the conditional stop-hook note](references/local-stop-hook.md).

## Manage and verify

Use the native completion result for foreground work. Do not poll a foreground
job. For a background job, use the host status, result, and cancel interfaces.
Do not create a subagent to watch the job.

Never infer job state from a timeout or a stale log. Do not start a duplicate
job until the interface confirms the state of the existing job.

The parent session verifies the evidence before it reports or acts on it. It
owns commits, structured autoreview, and publication. A Codex job never runs
the structured `autoreview` helper.

Keep pushes, pull requests, deployments, merges, and other external writes
within the user's authority. Report the verified result and the remaining
uncertainty to the user.

The delegation is complete when the report gives the verified result and the
remaining uncertainty. It is also complete when the report names the approval,
sign-in, or host limitation that stopped the job.
