# Plan title

Status: `draft` | Owner: this plan | Created: 2026-01-01
Baseline: main @ 0000000
Proof root: `proof/plan-slug/`
Next action: see [Current resume state](#current-resume-state)

## Current resume state

Updated: 2026-01-01 UTC.

- In progress: none. This plan is a draft. [Per task: ID link, owner.]
- Next action: complete the promotion gate.
- Worktree: [per in-progress task: path, branch, HEAD, dirty-file inventory
  or clean].
- Verification: none. No implementation started.
- Running processes: none.
- Required reads: [in-progress task contracts and relevant current proof].
- Unresolved: [decision or blocker, or none].

## Outcome

> One quotable paragraph that states the invariant this plan delivers. A
> reviewer holds the whole plan against it.

## Architecture

Before:

```text
[component-a: owns policy and transport]
```

After:

```text
[component-a] -> [policy seam: owns the contract]
```

## Scope

- Owns: the concrete workstream this plan delivers.
- Does not own: adjacent work, with the owning plan named for each
  exclusion.
- Non-goals: work this plan refuses, so scope cannot drift into it.

## Promotion gate

Promote this plan to `active` only when every item holds:

- Scope and non-goals are complete.
- Every task states verifiable acceptance criteria.
- The baseline commit and the proof root exist.
- The goal block names real documents, paths, and gates.
- The owner approves activation.

## Invariants

1. A numbered condition the implementation cannot trade away.

## Status ledger

| ID | Task | Status | Evidence |
|---|---|---|---|
| AB0 | Baseline: pin the baseline commit, create the proof root, record the baseline counts of the suite tests that cover the affected behavior. No production behavior changes. | `todo` | |
| AB1 | First implementation task. | `todo` | |
| AB9 | Cleanup after the final pull request merges: delete this plan, its proof root, and its index entry. Archive instead only when the repository keeps an archive. | `todo` | |

## Tasks

A plan needs the fields Waits for, Paths, and Reads only when it runs
tasks in parallel.

### AB0 Baseline

- Waits for: none.
- Paths: `proof/plan-slug/`
- Steps: pin the baseline commit, create the proof root, run the suite
  tests for the affected behavior, record the counts.
- Acceptance: the ledger evidence cell records the baseline commit, the
  test command, and the exact counts. Production behavior does not change.
- Verification: run the recorded test command and compare the counts.

### AB1 First implementation task

- Waits for: AB0
- Paths: `src/module/`
- Reads: [Invariants](#invariants)
- Problem: for a change to existing behavior, the defect that the task
  closes. For new code, only a constraint that the contract does not give.
- Steps: numbered actions.
- Acceptance: named tests or measurable state assertions.
- Fail-before: for a change to existing behavior, the suite test that
  must fail before the change.
- Verification: exact commands.

### AB9 Cleanup

- Waits for: AB0, AB1
- Paths: `plan-slug-plan.md`, `proof/plan-slug/`, `README.md`
- Steps: confirm the merge of the final pull request, then delete the
  plan, the proof root, and the index entry.
- Acceptance: the repository holds no reference to this plan, or the
  archive holds the completed plan.
- Verification: search the repository for the plan slug and confirm the
  end state.

## Goal

```text
Execute this plan to completion. This is a whole-plan goal, not a
single-task goal. Read the compact plan fully, then the in-progress task
contracts and relevant current proof. Required reference owners:
[documents by scope]. Work in [worktree path] on branch [branch]. Chat history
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
[invariants and non-goals]. Commit policy: [commit policy]. Stop only at
a valid stop state from the plans skill. Before you stop, update the
ledger and the log, and replace Current resume state. The status line links
to its exact next action. The
goal is met when [completion gate].
```

## Execution log

Append short rows at the end. This section stays last.
History: none. Move older rows unchanged to the proof root when the context
budget requires it. Keep a link here.

| Date | Item | Action | Evidence |
|---|---|---|---|
| 2026-01-01 | meta | authored | Plan authored. No implementation started by this step. |
