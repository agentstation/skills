# Test layers and brittle tests

Read this reference when a suite has duplicate layers, or when a test fails
without a behavior change.

## Select the owning layer

Each behavior has one owning test at one seam.

| Behavior | Owning seam |
|---|---|
| A rule or a calculation | The module that owns the rule. |
| The interaction of two modules | The seam where a caller uses them together. |
| Wire format, status codes, and routing | The transport seam. |
| A complete user flow | One end-to-end test for the primary path. |

A higher seam proves only what it adds. It does not repeat the cases of a
lower seam. One case through the higher seam shows that the parts connect.

## Signs of a brittle test

- The test fails after a refactor that keeps the behavior.
- The test fails when a different, unrelated test changes.
- The test passes or fails with the time, the order, or the machine.
- The test asserts a complete output when one field is the behavior.
- The test needs a long setup that copies the internals of the code.
- A shared helper hides the assertion or the expected value.
- The test waits for a fixed time and does not wait for a condition.

## Repair before you build

Do not add a test that uses the fixtures or helpers of a brittle test. The
new test gets the same defect, and the repair cost increases with each
layer.

1. Find the behavior that the brittle test tries to prove.
2. Find the seam where a caller sees that behavior.
3. Write the test at that seam with an independent expected value.
4. Confirm that the new test fails when you break the behavior.
5. Delete the brittle test, and name it in the report.

If the repair is larger than the task, do not build on the brittle test.
Write the new test at a correct seam, and report the brittle test as a
finding.

## Remove a duplicate layer

1. List the tests that assert the same behavior.
2. Keep the test at the lowest seam that shows the behavior completely.
3. Keep one case at each higher seam for what that seam adds.
4. Delete the other tests, and name each one in the report.
5. Run the suite, and record the counts before and after.

Do not remove a test only because it is slow. A slow test that owns a
behavior stays until a faster test owns the same behavior.
