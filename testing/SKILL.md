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
Each behavior has one **owner**: one test, at one **seam**, in the
repository suite. A test or a check script in a plan, proof, or temporary
directory is not proof, because no repository check runs it.

## Steps

1. **Find the owner.** Search the suite for each public name that the change
   touches. Run the tests that you find. The step is complete when each
   behavior in the task has a named owner or the label "no owner".
2. **Select the seam.** Take the seam that the callers use, and decide
   without a question to the user. The step is complete when you can state
   the seam, what it proves, and what it omits.
3. **Go red.** Change the owner. For "no owner", add one case in the file
   that owns the seam. The step is complete when the [Red](#red) condition
   for the case is true.
4. **Go green.** Make the smallest change that passes the test. The step is
   complete when the test file passes.
5. **Take the next slice.** Do steps 3 and 4 for one behavior at a time. The
   step is complete when each behavior in the task has met its Red
   condition and its tests are green.
6. **Run the repository checks** that match the change. The step is complete
   when you have the exact counts of passed, failed, and skipped tests.
7. **Report.** The step is complete when the report holds each item in
   [Report](#report).

## Seam

A seam is a boundary that owns one domain concept and its contract. A
caller sees the behavior there. A test at a seam calls the public interface
and asserts a result that a caller can see. The test stays the same after a
refactor that keeps the behavior.

- The test name states the behavior: "user can check out with a valid cart".
- The expected value is a literal from the requirement or a worked example.
- The test uses the fixtures, names, and layout of the suite.

When no seam can show the behavior, write no test and give the reason in
the report.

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
| Existing behavior with no owner | The new test failed on a temporary break, and the code is restored. |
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
- The change adds the smallest set of tests that go red without it.

When two tests assert the same behavior, read [`references/layers.md`](references/layers.md).
Read it also when a test goes red without a behavior change.

Delete a test for one of three reasons:

- A different test owns the behavior at a better seam.
- The test asserts an implementation detail.
- The task removes the behavior.

A red check is never a reason to delete, skip, or weaken a test. An expected
value changes only when the requirement changes.

## Report

- The seam statement from step 2.
- Each test that you added, changed, or deleted, by name. Give the reason
  for each deletion.
- The red result: the command and the line that shows the failure.
- The green result: the command and the exact counts.
- Each behavior with no test, and the reason.
- Each probe command and its result. A probe is one command for evidence
  that a test cannot give, such as a timing. It is not a script file.
