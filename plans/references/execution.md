# Plan execution

This reference defines the goal block, the execution loop, recovery, stop
states, and closure. The premise for all of it: chat history is not
progress state. Compaction erases conversation context. The plan file, the
status ledger, the execution log, and the git worktree are the durable
state. Resume from them rather than restarting.

## The goal block

The goal block is a paste-ready prompt inside the plan. It lets a cold
agent start or resume the plan from the file alone. The in-plan copy is
authoritative. Keep any companion prompt file in sync with it.

A plan runs autonomously when its status is `active` and its goal block is
complete. Template:

```text
Execute <plan path> to completion. This is a whole-plan goal, not a
single-task goal. Read the compact plan fully, then the in-progress task
contracts and relevant current proof. Required reference owners:
<documents by scope>. Work in <worktree path> on branch <branch>. Chat history
is not progress state. Resume from Current resume state, the ledger, and
verified git state.
Use history only to answer a specific evidence question.
Resume active tasks first. Start a task when its dependencies are complete.
Run independent tasks in parallel only when useful and authorized. Record
each active owner and worktree. Keep parallel edits in separate worktrees.
For behavior changes, use the testing skill and see the test fail first.
Record the failure for a change to existing behavior. Verify the result
against the task criteria. Put only probes and measurements in proof files.
Update the ledger, log, and resume state with results and source revisions.
Follow the commit policy for both work and plan changes. If commits are
outside scope, identify the working changes instead.
Mark unnecessary tasks no-action with a reason. Record blockers and continue
with eligible work. Stay within the authorized scope. Binding constraints:
<invariants and non-goals>. Commit policy: <commit policy>. Verification cap:
<targeted check per task, full suite at completion gate, or target duration>.
Stop only at a valid stop state from the plans skill. Before you stop, update the
ledger and the log, and replace Current resume state. The status line links
to its exact next action. The
goal is met when <completion gate>.
```

Fill every placeholder with an exact value.

## Execution loop

1. Read the compact plan, including Current resume state and the ledger.
2. Confirm the worktree and branch from the goal block.
3. Inspect `git status`. Attribute each dirty file to an `in_progress`
   task or to prior user work that you must preserve. Stop on dirty files
   you cannot attribute.
4. Resume active tasks, then select eligible work. See
   [Parallel execution](#parallel-execution).
5. Read the task's files and the tests that cover them before you edit.
   Load the task contract and relevant proof, not the whole history.
6. When a task changes behavior or fixes a defect, use the `testing` skill.
   Run the test first to see it fail. For a change to existing behavior,
   record that failure as fail-before evidence. Skip throwaway test ceremony
   when existing checks cover a small task or behavior does not change.
7. Implement at the owning seam, then run the task's targeted verification
   commands once. Reserve full-suite runs for the completion gate unless
   investigating a flaky or high-risk change.
8. Commit the work per the commit convention.
9. Write a proof file only for a probe or a measurement. Append a short
   execution entry with the work commit, the test counts, and any proof
   link. Replace Current resume state. Do not append to it.
10. Set the task terminal with evidence in the ledger row. Record the
    transition in a plan commit per the commit convention.
11. Task completion is a checkpoint, not the goal. Continue with the
    next task until the plan reaches a valid stop state.

When a verification fails, reduce the failure to a focused command, and
fix the root cause at the owning seam.
Rerun the focused check and the task verification before you continue.

## Parallel execution

Choose sequential or parallel execution based on dependencies, shared
resources, and the value of concurrent work. A plan does not itself
authorize delegation.

- A `todo` task is eligible when each task in its `Waits for` field is
  terminal. Without that field, use the dependencies that its contract
  names.
- Tasks with no order between them write separate paths and no common
  shared state. [Parallel tasks](structure.md#parallel-tasks) defines the
  path rule and the Interfaces section.
- The orchestrator does each task that the plan marks for it, with no
  subagent.
- Record the owner and worktree in each active task's evidence cell.
  Give concurrent tasks separate branches and worktrees.
- The orchestrator is the session that drives the plan. It reviews
  delegated work before merge. It keeps the ledger and Current resume state
  current. It removes merged branches and worktrees only when the user or
  workflow authorizes cleanup.
- A peer orchestrator owns each other plan. Coordinate with it. Never drive
  its plan.

## Commit convention

The goal block's commit policy governs every commit this skill names.
When the policy withholds commits, keep the work and the plan edits in
the worktree, and cite the verification counts as evidence.

Under a policy that permits commits, record ledger transitions in a plan
commit after the work commits that it records. One plan commit can record
several transitions. The subject encodes the transitions and the tasks
that they start:

```text
plan: <ID> done (PR #N), <ID> done (PR #M); <NEXT IDs> in_progress
```

A separate plan commit makes `git log` a readable execution timeline
and a resume marker that survives any context loss.

## Discoveries and scope

- Record each discovery in the findings ledger with a classification and
  evidence. Route an in-scope discovery to a new task at the owning seam.
  Route an out-of-scope discovery to a follow-up ticket with a named
  owner.
- Apply the scope tripwire: when implementation reveals about twice the
  planned scope, stop and re-scope in the ledger.
- Record each design refusal in the rejected designs section with a
  re-open condition.

## Valid stop states

Stop only when one of these holds:

1. Every ledger row except cleanup is terminal, and the completion gate
   holds. The cleanup row waits as `todo` on the merge. The plan stays
   `active` until cleanup runs.
2. A real blocker needs owner input. Record the exact command and error
   evidence in the ledger row.
3. The owner interrupts.
4. Continuing requires a re-scope or a plan split first.

Before you stop: update the ledger, append the log, leave `in_progress` only
on tasks that a named owner still runs, and replace Current resume state.
Check the [context budget](context-budget.md) before a handoff or stop.

## Verification gates

Run review gates only where the plan's acceptance criteria name them. A
pre-PR review gate, such as `autoreview`, runs after final checks per the
repository's own rules. Record each review verdict in the evidence cell.

A review of a plan makes the plan executable, not perfect. Give each
reviewer the same brief and rubric. Stop at the first round with no
finding that blocks execution. Do not start a round to verify a fix that
you can verify yourself.

## Closure and cleanup

The final ledger task is cleanup, and its trigger is the merge of the
plan's final pull request. A later session runs the cleanup task after
the merge, not an automated hook. When the merge lands:

- Default: delete the plan file, its proof root, and its index entry.
- Archive alternative: when the repository keeps an archive, move the plan
  into it. Flip the status line to `complete` with the date and the pull
  request range. Name the successor owner for any residual tickets.
  Replace the index entry with a one-paragraph retrospective that points
  at the archived plan. Keep the proof root.

Archive a plan as `complete` only when every ledger row is terminal.
Otherwise archive it as `superseded(<successor>)` or `abandoned(<reason>)`
so the archive stays honest. If the session ends before the merge, leave
the cleanup task `todo` with the merge named as its trigger, so any later
session can finish it.
