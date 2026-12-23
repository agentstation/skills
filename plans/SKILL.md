---
name: plans
description: Durable implementation plan with a status ledger and a goal block for autonomous execution. Use to create, promote, execute, resume, or close a plan. Use when work spans several sessions or pull requests, changes architecture across seams, or must survive context compaction.
---

# Plans

A plan is one durable file that owns one outcome. The plan file, its status
ledger, and the git worktree hold progress, so any agent resumes from them
without chat history. Compaction erases conversation state. The plan and
the repository do not.

The value of a plan is the working change that it delivers. The plan, the
tests, the proofs, and the reviews route or verify that change. Size each
one to the risk, and do not loop on them.

The default plan artifact is a self-contained HTML file whose overview
shows the outcome, the progress, and the before and after architecture.
Markdown is the fallback when the repository requires it.

## Workflow

1. Identify the request: create, promote, execute, resume, or close.
2. Read [`references/structure.md`](references/structure.md) for the
   vocabulary, statuses, sections, ledger rules, proof root, and evidence rules.
3. To create or promote, copy
   [`assets/plan-template.html`](assets/plan-template.html), or
   [`assets/plan-template.md`](assets/plan-template.md) when the
   repository requires Markdown, and complete the required sections. Read
   [`references/html-format.md`](references/html-format.md) for the file
   and editing rules. When the plans directory has no index, copy
   [`assets/plans-index.html`](assets/plans-index.html) to `index.html`.
   After each edit to an HTML plan or index, run `scripts/plans check` on
   it. Run `scripts/plans upgrade` on a plan with older skill blocks.
4. To execute or resume, follow
   [`references/execution.md`](references/execution.md) for the goal block,
   loop, parallelism, orchestrator rules, commits, stop states, and closure.
5. When execution reveals a pocket of complexity, apply
   [`references/architecture.md`](references/architecture.md) at the owning
   seam. Route each repair through the ledger.
6. Before delivery or a release, read
   [`references/delivery.md`](references/delivery.md) for acceptance, compatibility, and rollout evidence.
7. Keep plan prose concise and factual. Use the `writing` skill only for
   externally shared plans or specifications.
8. Apply [`references/context-budget.md`](references/context-budget.md) when
   creating or revising resume instructions, or when repeated history crowds current work.

## Core rules

- One plan owns one outcome. Name the owner for everything out of scope.
- Give every task verifiable success criteria: named tests, exact
  commands, or a measurable observation.
- Keep one status token per ledger cell, with the proof in the evidence
  cell.
- For behavior changes or defect fixes that need regression proof, use the
  `testing` skill and see the test fail first. Record that failure only for a
  change to existing behavior. When existing checks already cover a small task,
  run the affected check once instead of adding throwaway test ceremony. Write
  a proof file only for a probe or a measurement. Keep tests, scripts, and
  source copies out of the proof root.
- Run eligible tasks together when that saves time and the work is
  independent. Respect host and user limits on delegation. For parallel
  work, record each owner, dependency, interface, and separate worktree.
  Keep approval and deployment decisions with the authorized owner.
- When the commit policy permits, record ledger transitions in a plan
  commit after the work commits. One plan commit can record several
  transitions.
- Record evidence with exact counts and names. Mark checks that could not
  run `UNVERIFIED` instead of counting them green.
- Keep the plan a thin control plane. An implementer reads its task
  contract and its read set, not the full plan. Keep one current resume
  state, separate from execution history.
- End every plan with a cleanup task that triggers when its final pull
  request merges. Delete the plan by default, or archive it when the
  repository keeps an archive.

## Autonomous execution

A plan runs autonomously when its status is `active` and its goal block is
complete. Drive it to completion through the execution loop,
and stop only at a valid stop state defined in
[`references/execution.md`](references/execution.md).

## Completion

- **Create or promote:** the plan holds the sections that its status requires.
  For an HTML plan or index, `scripts/plans check` exits `0`. The index lists
  each plan that is not terminal.
- **Execute or resume:** the plan reaches a valid stop state in
  [`references/execution.md`](references/execution.md). The ledger, the
  execution log, and Current resume state agree with the verified git state.
- **Close:** after the merge of the final pull request, the cleanup task in
  [`references/execution.md`](references/execution.md) is complete.
