---
name: testing
description: Test-first (TDD) proof of behavior. Use before you add, change, or delete an automated test, when a change or a defect fix needs proof, or when a test is brittle or duplicated.
license: MIT. See LICENSE.upstream for the upstream terms.
metadata:
  author: agentstation
  upstream: https://github.com/mattpocock/skills
  upstream-commit: 72188b29f453b07d5759c56e303e1542cb1cea92
---

# Testing

A test is proof when it goes **red** for a reason that a caller can see.
Run the test in the repository suite, even when you will remove it.
Keep tests and check scripts out of plan and proof directories.

## Steps

Find the public interface and run the relevant tests. Use an existing case
if it exposes the defect. Otherwise extend the closest case or write a
small reproduction in the suite.

See the test [fail for the intended reason](#red) before changing the code.
Make the smallest change that passes it. Decide [what to keep](#retention),
run the relevant checks once on the final change and [report the results](#report).

For a small, low-risk edit already covered by an existing suite test, run that
existing check once instead of adding a throwaway reproduction test.

## Retention

Follow explicit repository requirements. For each proposed permanent case,
ask three questions.

1. What realistic regression would a caller notice? Consider both likelihood
   and harm. A rare loss of data can justify a test.
2. Why would existing tests, types and static checks miss it?
3. Does that protection justify the setup, runtime and future maintenance?

Keep the smallest stable case that meets this standard. Prefer a row in an
existing table over a new fixture. A coverage target or a review score
alone does not justify a test.

Tests of a harness prove only that the harness works. Keep them when a defect
in the harness itself could hide a real failure, such as a skipped scenario.
Verify product behavior separately through its public interface.

For example, keep a case for a retry that charges a customer twice.
For a one-time copy correction, record the failing and passing results
and remove the temporary check. Remove only the reproduction you added.
Preserve existing coverage.

## Seam

A seam is a boundary that owns one domain concept and its contract. A
caller sees the behavior there. A test at a seam calls the public interface
and asserts a result that a caller can see. The test stays the same after a
refactor that keeps the behavior.

- The test name states the behavior: "user can check out with a valid cart".
- The expected value is a literal from the requirement or a worked example.
- The test uses the fixtures, names, and layout of the suite.

For a performance budget, set an upper bound on observable work, such as
network requests per operation. Assert an exact count when the contract
requires it, such as one charge after a retry.

When no seam can show the behavior, write no test and give the reason in
the report. For a migration or refactor that must preserve behavior across many
inputs, prefer property or differential checks against the existing code.

A test with one of these defects is not proof:

- **Coupled.** It mocks an internal collaborator, calls a private function,
  or asserts internal calls. It goes red after a refactor.
- **Side channel.** It reads a database or a file when the interface can
  return the result.
- **Tautological.** It computes the expected value the same way as the code.
- **Shape only.** It asserts that a value exists or has a type.

When a test matches a defect, read [`references/examples.md`](references/examples.md)
for its repair.

A mock belongs at a system boundary only. Before you add a mock, read
[`references/mocks.md`](references/mocks.md).

## Red

| Case | Red condition |
|---|---|
| New or changed behavior | The test fails on its assertion before the change. |
| Defect | A regression test fails where a caller sees the defect, before the fix. |
| Adding valuable coverage for existing behavior | The new test failed on a temporary break, and the code is restored. |
| Refactor | No test changes, and the owners are green before the step. |
| No seam | No test exists, and the report gives the reason. |

A compile error or a setup error is not red. A new test that passes before
the change is not red. Correct that test until it fails on its assertion.

## Owner

- The owner is at the lowest seam that shows the behavior completely.
- A higher seam asserts only what it adds. One case shows that the parts
  connect.
- A new test uses the fixtures and helpers of a sound test only. Repair a
  brittle test before you build on it.
- Give each retained behavior one owning test.

When two tests assert the same behavior, read [`references/layers.md`](references/layers.md).
Read it also when a test goes red without a behavior change.

Delete an existing test for one of three reasons:

- A different test owns the behavior at a better seam.
- The test asserts an implementation detail.
- The task removes the behavior.

A red check is never a reason to delete, skip, or weaken a test. An expected
value changes only when the requirement changes.

## Report

When you add, change, or delete tests, report:

- The public interface, what the test proves, and what it omits.
- Each test that you added, changed, or deleted, by name. Give the reason
  for each deletion.
- The red result: the command and the line that shows the failure.
- The green result: the command and the exact counts.
- For temporary proof, give the result and why no permanent case was necessary.
- For behavior you could not test, explain why and give direct evidence.
- Each probe command and its result. A probe is one command for evidence
  that a test cannot give, such as a timing. It is not a script file.

When existing checks cover the change and no test changed, report only the
command and its pass/fail counts.
