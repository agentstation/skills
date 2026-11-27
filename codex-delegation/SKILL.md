---
name: codex-delegation
description: Run a computer-use or browser-use task on Codex from Claude Code or Antigravity, or manage an existing Codex job for that task. Use when the parent session must operate a browser, a website, or a desktop application through Codex. Do not use for code implementation, investigation, rescue, code review, model advice, Codex product questions, or structured autoreview.
compatibility: Requires Claude Code with openai/codex-plugin-cc, or Antigravity with a Codex delegation interface, and an authenticated Codex CLI.
---

# Codex delegation

Claude Code and Antigravity use this skill to run computer use and browser use
on Codex. The parent session keeps ownership of the task and its result.
Delegate only work that the user or active workflow authorizes.

On a Codex host, use the native browser and computer tools. Do not delegate to
another Codex job.

## Model

| Task | Model | Effort |
|---|---|---|
| Computer use or browser use | `gpt-6.2-sol` | `high` |
| A long flow, an action that cannot be undone, or a retry | `gpt-6.2-sol` | `xhigh` |

Pass the model and effort through the native host parameters. A prompt that
names a model does not select it. If the host rejects the pair, report the
limitation. Do not silently change the model or effort.

## Prepare the assignment

1. Read the repository instructions if the task uses a repository.
2. State the sites or applications, the steps, and the evidence to collect.
3. State the actions that the job must not take, such as account changes.
4. State the stop condition.
5. For a long task, save the text in a file. Tell Codex to read the file first.

Require the job to report URLs, page titles, visible results, errors, and
unknowns.

## Dispatch

For Claude Code, read [the native plugin procedure](references/native-plugin.md)
before the first dispatch. Use `openai/codex-plugin-cc` through
`codex:codex-rescue` or `/codex:rescue`. Do not write a shell wrapper or
launcher.

For Antigravity, inspect its exposed tools and model parameters before
dispatch. Do not invent plugin commands, model switching, or message channels.

If the native plugin cannot express the task, read
[the companion constraints](references/companion.md) before direct companion
use. If an existing local stop wrapper applies, read
[the conditional stop-hook note](references/local-stop-hook.md).

Use the owner's existing permissions for each site that the task needs. Read
[the browser procedure](references/native-plugin.md#browser-tasks).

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
