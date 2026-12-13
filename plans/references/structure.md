# Plan structure

This reference defines the vocabulary, statuses, sections, and evidence rules
for a standard plan. The plan file is the control plane: it holds current
state, routing, and progress for one outcome.

## Vocabulary

| Term | Meaning |
|---|---|
| plan | One durable file that owns one outcome. |
| phase | An ordered group of tasks inside a plan. Phase 0 is the baseline. |
| task | The atomic unit of planned work. One ledger row, normally one pull request. |
| step | One numbered action inside a task body. A step has no ledger row. |
| item | Any ledger row, when the specific noun does not matter. |
| gate | A named condition that must hold before a lifecycle transition. |
| seam | A language-native boundary that owns one domain concept and its contract. |

Use a flat task list for a small plan. Add phases when the plan holds more
than about eight tasks or needs ordered groups. Map legacy nouns to this
vocabulary: a band becomes a phase, and a work row becomes a task. Keep
`lane`, `milestone`, and `checkpoint` out of plan vocabulary.

Three gate kinds cover the lifecycle:

- Promotion gate: conditions to move a plan from `draft` to `proposed` or
  `active`.
- Activation gate: the external trigger that schedules a `deferred` plan.
- Completion gate: the conditions that close the plan.

## Plan statuses

| Status | Meaning |
|---|---|
| `draft` | Records candidate work. Not an execution target. |
| `proposed` | Coherent enough to review. Needs an owner decision to start. |
| `deferred(<trigger>)` | Scoped, and parked until a named trigger. |
| `active` | Ready to execute or resume. |
| `complete` | Every ledger row is terminal and the completion gate holds. |
| `superseded(<successor>)` | Folded into a named successor plan. |
| `abandoned(<reason>)` | Closed without completion for a recorded reason. |

`complete`, `superseded`, and `abandoned` are terminal. Promote a draft only
after it has scope, a ledger, verification obligations, and a goal block.

## Task statuses

| Status | Meaning |
|---|---|
| `todo` | Eligible and not started. |
| `in_progress` | Under active work now by a named owner. Several tasks can be `in_progress` at the same time. |
| `blocked(<reason>)` | Stopped on a recorded blocker. |
| `deferred(<decision>)` | Parked by an explicit owner decision. |
| `done` | Complete, with evidence in the ledger row. |
| `no-action(<reason>)` | The task was wrong or already satisfied. |
| `rejected(<evidence>)` | A gate or measurement refused the task. |

`done`, `no-action`, and `rejected` are terminal. A measured rejection is a
finished row, not a failure to record.

## Status line

Every plan opens with the status line:

```text
Status: `active` | Owner: this plan | Created: 2026-07-31
Baseline: main @ <sha>
Proof root: proof/<plan-slug>/
Next action: <the exact next step>
```

In a Markdown plan the status line fills the first lines of the file. In
an HTML plan it is the first content in the overview. A cold agent reads
it first. `Next action` links to the exact next step in Current resume state.
Update that record at every task transition and before every stop.

## Required sections

An `active` plan contains these sections, in this order:

1. Status line.
2. Progress, in an HTML plan only: the bar and counts that the ledger
   drives.
3. Current resume state: the record defined below.
4. Outcome: one quotable paragraph that states the invariant the plan
   delivers. A reviewer holds the whole plan against it.
5. Architecture: before and after diagrams when the plan changes structure.
6. Scope: what the plan owns, what it does not own with the owning plan
   named, and explicit non-goals.
7. Status ledger.
8. Tasks: one block per task, in the task template below.
9. Goal: the paste-ready block defined in
   [`execution.md`](execution.md).
10. Execution log, last, so a log append edits the end of the document
   instead of its middle.

Optional sections slot between Scope and the status ledger. A `draft`
plan needs only the status line, scope, a promotion gate, a draft ledger,
and an execution log.

## Current resume state

Keep one current record inside the plan. Replace obsolete values in place.
The record is not a log. Before you write the new state, move older narrative
to the execution log or the proof root.

Execution entries retain dated evidence. They do not own current instructions.
The ledger owns task status. The resume record links to each `in_progress` row.

Record:

- Updated time, and a link to each `in_progress` task with its owner.
- Exact next action and required task-contract links.
- Worktree, branch, HEAD, and task-owned dirty-file inventory of each
  `in_progress` task.
- Latest relevant checks, their tested source, and checks still required.
- Running commands or tool sessions, with safe result paths, or `none`.
- Blocker, unresolved decision, or partial change that affects the next action.

Link detailed inventories and reports instead of copying them. Record no
credentials or sensitive external identifiers. A changed worktree can make a
previous pass historical without invalidating what that test proved.

The goal block defines execution policy. The resume record defines current
execution state. An index or handoff links to this record instead of keeping
another current copy. Reconcile a conflict with git state and evidence before
acting. Follow higher-priority instructions when they change the plan.

## Task template

```text
### <ID> <task name>

- Waits for: the task IDs that must be terminal first, or `none`.
- Paths: the files and directories that the task writes.
- Reads: the parts of the plan that the implementer must read.
- Problem: for a change to existing behavior, the defect that the task
  closes. For new code, only a constraint that the contract does not give.
- Steps: numbered actions.
- Acceptance: named tests or measurable state assertions.
- Fail-before: for a change to existing behavior, the suite test that
  must fail before the change.
- Verification: exact commands.
```

A plan needs `Waits for`, `Paths`, and `Reads` only when it runs tasks in
parallel. A task of new code has no `Fail-before` line and no `Problem`
line that only says that the thing does not exist. Implement each task at
its owning seam.

In an HTML plan, the task heading or its wrapper carries
`id="task-<ID>"`, so the ledger row and the task block link to each other.
[`html-format.md`](html-format.md#task-fields) defines the field markup.

Write acceptance as falsifiable state assertions. Name literal test
functions where they exist. When no suite test can show the failure, the
fail-before line names the probe or measurement and gives the reason. One
task is one pull request unless its row permits a mechanical split.

A task block may link to its complete contract in the proof root. State
that the linked acceptance criteria remain part of the completion gate.

The final task of every plan is cleanup, which
[`execution.md`](execution.md#closure-and-cleanup) defines.

## Parallel tasks

A parallel plan also needs:

- An Interfaces section between Scope and the status ledger. Each row is
  a type, function, schema, file layout, or page slot that one task makes
  and other tasks use. Each row names the interface, its one owner task,
  its users, and the contract. State that two tasks read or write is a
  row too. The contract gives each input that a user needs and the result
  of a failed precondition.
- A wait of each user task for the owner task, directly or through other
  tasks. `plans check` reports a missing wait.
- No change by a user to a file of the owner, with one exception. A task
  that needs a new call adds it to the owner module in a separate commit.
  That commit also changes the fake and each adapter that exists.
- Separate paths for tasks with no order between them. `plans check`
  reports a conflict.
- A mark on each task that only the orchestrator or the owner can do.
  Examples are an approval and a deployment. No subagent gets such a task.

A task that waits for an external system, an approval, or a live proof
stays off the longest chain. Split it into "port and fake", then "adapter
and proof". User tasks wait for the first. Only the integration waits for
the second. One task owns the change from each fake to its adapter in the
deployed environment. A registration with an external service has one
owner task, and a file in the repository holds its settings.

## Status ledger rules

The status ledger is a table with columns `ID | Task | Status | Evidence`.

- The status cell holds one status token and nothing else.
- The evidence cell holds the proof: pull request, commit, date, exact test
  counts, and any proof file path. Lead with the current result. Move older
  detail to the proof root.
- Give every task a stable ID: a plan prefix of two to four letters plus a
  number, with dotted subtasks. Never renumber.
- Keep one row per task and one line per row, so rebases cannot lose rows
  silently.
- Record what execution found that planning missed in the evidence cell.

## Execution log rules

The execution history is append-only, with columns
`Date | Item | Action | Evidence`. It records dated actions with the
work commit and test counts. It also records doc-only work such as a
re-scope or a dependency refresh, which produces no code commit. The ledger
answers "where are we". The log answers "what happened".

The plan retains recent entries. Move older entries unchanged to linked
history under the proof root through the [compaction procedure](context-budget.md).
Moving entries does not permit rewriting or discarding them.

## Evidence rules

Size the evidence to the risk:

- New code with no user: the suite acceptance tests. The evidence cell
  records the pull request and the exact test counts. Write no proof file
  and record no failure.
- A change to existing behavior: the suite test fails before the change.
  The evidence cell or the proof file records that failure.
- A live probe, a measurement, or a check outside the suite: a proof file
  with the command and the result.

Also:

- Record exact counts and named checks. "Tests pass" is not evidence.
- Prove each behavior change with a test in the repository suite. Use the
  `testing` skill when you add or change a test.
- Do not write a test that proves only a placeholder or a stub.
- Mark a check that could not run `UNVERIFIED`, with the reason and the
  merge source of truth. A check that did not run is not a pass.
- Use a probe or a measurement only when a suite test cannot give the
  evidence.
- Record rejected and inconclusive runs in the proof file. They prove the
  method.
- For a measurement, split the raw data file from the verdict file.
- Bind a result to its tested commit or dirty-source inventory. Identify
  checks that ran before later edits or during source changes.

## Proof root

The proof root is `proof/<plan-slug>/` beside the plan file. Derive the slug
from the plan filename so the mapping stays mechanical. Name a proof file
by its task ID in lower case. A proof file records the tested commit, each
command, and its exact result. A closeout proof records the branch, head
commit, pull request, verification commands with their results, and the
check roster.

The plan states the current rules. From the first decision, the decision
record (`decision-record.html` or `.md`) holds each dated decision with
its evidence and its re-open condition. Review history and superseded
text do not stay in the plan.

The proof root holds proof files, measurement data, and the decision
record only. Each other item has an owner:

| Item | Owner |
|---|---|
| A test or a test fixture | The repository suite. |
| A check, or a script that does a check | A test in the repository suite. |
| A script that edits a file | None. Edit the file directly. |
| Source state | A commit ID. |
| A log | The proof file, as the command, the counts, and the failure lines. |
| A dependency cache or build output | The build tool. |

A plan that already has a verifier script keeps it until the plan closes.
Each new check goes into the repository suite.

## Size rules

Keep the plan a thin control plane. An implementer reads the status line,
its task contract, and its read set, and not the full plan. Keep each read
set small. Run `scripts/plans reads`, and trim or split the largest read
sets first. Keep facts that no task needs out of the plan.

- Before promotion, check that the task contract and its read set suffice
  without chat history. Use the [resume check](context-budget.md#cold-resume-check)
  to identify missing facts.
- Keep each proof file short. It points to the tests and the commits that
  hold the detail.
- Put current state and the ledger before detailed task content. In HTML,
  source lines for styles and scripts do not count as visible content.
- Compact the execution log as it grows, through the
  [compaction procedure](context-budget.md).

## Optional sections

Add these sections when the plan needs them:

- Invariants: a numbered list of conditions the implementation cannot trade
  away. Tasks may be re-scoped. Invariants may not.
- Findings ledger: `ID | Classification | Evidence | Owning task`. The
  classification carries severity and confidence. Every finding routes to an
  owning task or a follow-up ticket.
- Decisions: the current decisions with stable IDs, each linked to its
  entry in the decision record.
- Rejected designs: each rejection with the reason and a re-open condition,
  so the next agent does not re-litigate it.
- Patterns to preserve: an anti-regression list of existing behavior the
  plan must not break.
- Test matrix: `Dimension | Required cases` for broad behavioral coverage.
- Test target: the named suite tests or the suite command that defines
  done. Record its baseline result in phase 0, and list the tests that each
  phase adds. State the terminal result that defines done.
- Coordination: precedence against sibling plans and specs. Name which
  document wins on disagreement.

## Campaign and single session modes

A campaign plan spans several pull requests. It requires phase 0: pin the
baseline commit, create the proof root, and run the suite tests that cover
the affected behavior. Record the baseline counts, and change no production
behavior. Each later task follows the evidence rules above.

A single session plan delivers one pull request. It may use a flat task
list and update the ledger at completion. It keeps the same sections and
evidence rules.

## The plans index

When the repository keeps a plans directory, maintain an index that
routes work. The index answers two questions: which plan owns the work, and
in what order the plans run. Keep exactly one owner plan per topic. Keep
history out of the index so it stays readable as the current control plane.
Update the index in the same change as any plan lifecycle transition.

For HTML plans, the index is `index.html`, which
[`html-format.md`](html-format.md) defines. Do not copy plan status into
the index. For Markdown plans, the index is a README table of plan links in
execution order.
