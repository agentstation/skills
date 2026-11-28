---
name: codex-delegation
description: Run a computer-use or browser-use task on Codex from Claude Code, Antigravity, or another harness that is not Codex, or manage an existing Codex job for that task. Use when the parent session must operate a browser, a website, or a desktop application. Do not use for code implementation, investigation, rescue, code review, model advice, Codex product questions, or structured autoreview.
compatibility: Requires an authenticated Codex CLI. Browser use requires Google Chrome and chrome-devtools-mcp. Desktop computer use requires Claude Code with openai/codex-plugin-cc.
---

# Codex delegation

A harness that is not Codex uses this skill to run browser use and computer use
on Codex. The parent session keeps ownership of the task and its result.
Delegate only work that the user or active workflow authorizes.

On a Codex host, use the native browser and computer tools. Do not delegate to
another Codex job.

## Model

| Task | Model | Effort |
|---|---|---|
| High-priority browser use or computer use | `gpt-6.2-sol` | `high` |
| Simple browser use or computer use | `gpt-6.1-terra` | `medium` |
| A long flow, an action that cannot be undone, or a retry | `gpt-6.2-sol` | `xhigh` |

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

Require the job to report URLs, page titles, visible results, errors, and
unknowns.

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

For Claude Code, read [the native plugin procedure](references/native-plugin.md)
before the first dispatch. Use `openai/codex-plugin-cc` through
`codex:codex-rescue` or `/codex:rescue`, and pass the model and effort through
its parameters.

A job without the Codex desktop application cannot answer the approval prompt
for an application. If the job reports that computer use was not approved,
stop. Give the user the assignment text to run in the Codex desktop
application. Do not retry, and do not change Codex settings.

For another harness, inspect its exposed tools and model parameters before
dispatch. Do not invent plugin commands, model switching, or message channels.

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
