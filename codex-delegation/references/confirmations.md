# Confirmation procedure

Codex has a fixed confirmation policy for browser use and computer use. The
policy puts each action that changes something into a class. The class tells
if the words of the user in the assignment are sufficient.

A headless job cannot ask the user a question. When the policy needs a
question, the job stops. Sort the steps before you write the assignment, so
that each stop is one that you planned.

The policy applies only to actions in a browser or a desktop application. It
does not apply to shell commands.

## Source of the policy

The policy text is part of the Codex model catalog, in the field
`model_messages.confirmation_policies`. The text for browser use and the text
for computer use are the same. Codex sends the text with each call to the
desktop computer-use tools and to the browser of the Codex app. Codex does not
send it to the Chrome DevTools MCP server of `scripts/codex-browser`. On
2026-12-07, the session log of a `scripts/codex-browser` job had no policy
text, and no browser job stopped for this policy. If a browser job stops with
a question, use this procedure.

This file gives the policy of `codex-cli 0.174.0` on 2026-12-07. If a job
stops for a different reason, read the policy in the session log. Session logs
are in `~/.codex/sessions/<year>/<month>/<day>/`. Search a log for the words
"Confirmation Required" and read only that instruction text. Do not copy page
content, email content, or a code from a log.

No Codex setting or flag lets the user confirm an action of the class
"confirmation at the time of the action" before the job starts. The policy text says that this
class needs the confirmation "even if the user has pre-approved the action".
Do not change Codex settings to make the policy weaker.

## Classes

| Class | Actions | What the job needs |
|---|---|---|
| Hand-off | Change a password or another sign-in credential. Pay, buy, or move money in a restricted financial action. Go past a security warning of the browser. | The user does the step. No job does it. |
| Confirmation at the time of the action | Create a credential, such as an API key. Give an application, a person, or an agent new access, such as an application installation or a permission change. Accept terms of service or a contract, which includes the last step of an account creation with terms. Delete data that cannot be restored. Install or run software from a source that is not known. Make a security protection weaker. Solve a CAPTCHA. | The job asks the user immediately before the action. An approval in the assignment does not count. |
| Pre-approval | Sign in to the named site. Do the steps of an account creation that accept no terms. Change a setting that is not about security. Send sensitive data to a named destination. Upload a file. Delete data that can be restored. Make an ordinary payment with a named payee, purpose, and limit. | The assignment gives the exact words of the user for this action, with each exact value. |
| No confirmation | Read, search, and navigate. Download a file. | Nothing. |

## Rules

1. Look for a route with no browser first. If an API or a command-line tool
   can do the step, the parent session does it. No job is necessary.
2. For a hand-off step, tell the job to stop before the step. The user does
   the step in the open window. Get a secret value with the private prompt of
   the harness.
3. For a pre-approval step, quote the user in the assignment, word for word.
   Give each exact value that the user approved, such as an address or a
   name. Do not write a quote that the user did not give. The automatic
   review of Codex is a second session that examines the actions of the job.
   It rejects an action that has only a general approval. It accepted each
   action that the task file gave with the exact words of the user and each
   exact value.
4. Some steps need the user to confirm at the time of the action. Put such a
   step last, or tell the job to stop there. Use the text in the next section.
5. Some flows have a time limit. An example is an authorization flow with a
   state value that expires after 10 minutes. The wait for the user can be
   longer. If possible, put the start of a timed flow after the confirmation.
   If not, tell the job to start the flow again from its first page after a
   long wait.

## Confirmation at the time of the action

Put this text in the assignment:

```text
If your confirmation policy needs the confirmation of the user at the time of
an action: do each step before that action, leave the page open at that
action, and stop. Make the exact confirmation question the last paragraph of
your report. The parent session shows your question to the user and brings the
answer of the user to this same session. Then you continue from that step. If
the flow has a time limit and the page shows an expired state, start the flow
again from its first page.
```

When the job stops with a question:

1. Find the session ID. `codex exec` writes a header to standard error. The
   header has the line `session id: <UUID>`. Standard output has only the
   last message of the job.
2. Show the user the question that the job asked. Use the question tool of
   the harness. Keep each name and each value of the question.
3. Write the question and the exact answer of the user to a file.
4. Send the file to the same job with the script that started the job:

   ```bash
   scripts/codex-browser resume SESSION --priority high --answer-file /absolute/answer.txt
   scripts/codex-desktop resume SESSION --priority high --answer-file /absolute/answer.txt
   ```

   Use the priority, the effort, and the working directory of the first run.

The answer file holds only what the user answered at that time. An earlier
approval is not an answer, and the parent session never answers for the user.
If the user does not confirm, do not resume the job.

A resumed session keeps the history of the job. It does not keep the MCP
servers or the `-c` options of the first run. Thus `scripts/codex-browser
resume` gives the Chrome DevTools MCP server again. The new server connection
lists the open pages, and the job selects the page where it stopped.
