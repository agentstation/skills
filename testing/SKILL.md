---
name: testing
description: Use this skill before you add, change, or delete an automated test, and when a task must prove a behavior change or a defect fix. It covers test-first work, regression tests, and repair of brittle tests. Each test must prove behavior at a public interface in the repository suite. Do not use it only to run existing tests or to read test output.
license: MIT. See LICENSE.upstream for the upstream terms.
metadata:
  author: agentstation
  upstream: https://github.com/mattpocock/skills
  upstream-commit: 72188b29f453b07d5759c56e303e1542cb1cea92
---

# Testing

A test is proof when it fails for a reason that a caller can see. Write few
tests. Each test owns one behavior at one seam in the repository suite.

Read the nearest `AGENTS.md` and the project glossary first. Use the project
terms in test names.

## Procedure

1. Find the tests that cover the behavior, and run them.
2. Select the seam for the test. Do not stop to ask the user.
3. Change the test that owns the behavior. Add a test only when no test
   owns it.
4. Run the test. Confirm that it fails for the expected reason.
5. Make the smallest change that makes the test pass.
6. Run the test file, then the repository checks that match the change.
7. Do steps 3 through 6 again for the next behavior.
8. Report the evidence.

## Start with the existing tests

The existing tests are the first evidence. Search the suite for the public
names that the change touches. Read the tests that you find before you write
a line.

- Change the owning test when the behavior changes.
- Add a case to the owning test file when the behavior is new.
- Create a test file only when no file owns the seam.
- Use the fixtures, names, and layout that the suite already uses.

Put each test in the repository suite, where the repository checks run it.
Do not put a test in a plan directory, a proof directory, or a temporary
directory. Do not write a separate script that does the work of a test.

## Test behavior at a seam

A seam is the public boundary where a caller sees the behavior. Call the
public interface and assert a result that a caller can see. Code structure
can change completely while a good test stays the same.

Select the seam from the code and its callers. Prefer the seam that the
callers use. Name the seam in the report, with what it proves and what it
omits.

A good test name states the behavior, for example "user can check out with
a valid cart". Read [`references/examples.md`](references/examples.md) for
examples of each case.

Do not write these tests:

- **Coupled to the implementation.** The test mocks an internal collaborator,
  calls a private function, or asserts the internal calls. It fails after a
  refactor that keeps the behavior.
- **Side channel.** The test reads the database or a file directly when the
  interface can return the result.
- **Tautological.** The test computes the expected value the same way as
  the code. It cannot disagree with the code.
- **Shape only.** The test asserts that a value exists or has a type, but
  not that the value is correct.

If no correct seam exists, report that fact and add no shallow test. A
shallow test gives false confidence and blocks a later refactor.

## Give each behavior one owner

One test owns one behavior at one layer. A second test of the same behavior
at a different layer adds cost and no proof.

- Assert a behavior at the lowest seam that shows it completely.
- At a higher seam, assert only what the higher seam adds.
- Do not copy the cases of a lower test into a higher test.
- Do not build a test on the fixtures or helpers of a brittle test. Repair
  or replace the brittle test first.
- Do not add a test to make a count or a coverage number larger.

Read [`references/layers.md`](references/layers.md) when a suite has
duplicate layers or a test that fails without a behavior change.

## Work in vertical slices

Write one test, then the code that passes it, then the next test. Each
cycle uses what the previous cycle showed.

- Add the smallest set of tests that fail without the change.
- Do not write all tests first. Tests in bulk assert imagined behavior.
- Do not add code for a test that does not exist.
- A new test that passes before the change proves nothing about the change.
  Correct the test.
- For a test of existing behavior, break the behavior temporarily. Confirm
  that the test fails, then restore the code.
- For a defect, write the regression test first, at the seam where a caller
  sees the defect.
- Refactor only when the tests pass, and do not change a test in the same
  step.

## Use independent expected values

Take each expected value from the requirement, a specification, or a worked
example. Write it as a literal. Do not compute it with the code under test or
with a copy of its logic.

Mock only at a system boundary: a remote service, the clock, randomness, or
a file system. Do not mock a module that the project owns. Do not mock the
contract that the test must prove. Read [`references/mocks.md`](references/mocks.md)
before you add a mock.

## Change or delete a test

Delete a test only when one of these conditions is true:

- Another test asserts the same behavior at a better seam.
- The test asserts an implementation detail.
- The task removes the behavior.

Do not delete, skip, or weaken a test to make a check pass. Do not change
an expected value unless the requirement changed. Name each deleted test and
its reason in the report.

## Report the evidence

Give these items in the report:

- The seam, and the name of each test that you added, changed, or deleted.
- The command and the failing result before the change.
- The command and the passing result after the change.
- The exact counts of passed, failed, and skipped tests.
- Each behavior that has no test, with the reason.

Verify outside the suite only when a test cannot give the evidence, such as
a live probe or a measurement. Record the command and the result. Do not
keep the probe as a script.
