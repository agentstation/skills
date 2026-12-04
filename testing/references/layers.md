# Layers and brittle tests

## Owning seam

| Behavior | Owning seam |
|---|---|
| A rule or a calculation | The module that owns the rule. |
| The interaction of two modules | The seam where a caller uses them together. |
| Wire format, status codes, and routing | The transport seam. |
| A complete user flow | One end-to-end test for the primary path. |

## Brittle

A test is brittle when one of these signs is true:

- It goes red after a refactor that keeps the behavior.
- It goes red when an unrelated test changes.
- Its result changes with the time, the order, or the machine.
- It asserts a complete output when one field is the behavior.
- Its setup copies the internals of the code.
- A shared helper hides the assertion or the expected value.
- It waits for a fixed time when it can wait for a condition.

## Repair a brittle test

A test built on a brittle test gets the same defect, and each layer
increases the repair cost.

1. Name the behavior that the brittle test tries to prove.
2. Find the seam where a caller sees that behavior.
3. Write the test at that seam with a literal expected value.
4. Break the behavior temporarily.
5. Confirm that the new test goes red.
6. Restore the behavior.
7. Delete the brittle test.

The repair is complete when the new test went red and the report names the
deleted test.

When the repair is larger than the task, write the new test at a sound seam
with its own fixtures. Report the brittle test as a finding.

## Remove a second owner

1. List the tests that assert the same behavior.
2. Keep the test at the lowest seam that shows the behavior completely.
3. Keep one case at each higher seam for what that seam adds.
4. Delete the other tests.
5. Run the suite.

The removal is complete when the report names each deleted test and gives
the counts before and after.

A slow test that owns a behavior stays until a faster test owns the same
behavior.
