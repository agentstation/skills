# Testing Agent Skill

This Agent Skill separates test-first proof from permanent coverage.
Keep a case when it catches a meaningful regression that other checks miss
and its value justifies the maintenance cost. See [Retention](SKILL.md#retention).

The skill prevents these defects:

- A new pile of tests when an existing test owns the behavior.
- A test that asserts the implementation and fails after a refactor.
- The same behavior asserted again at a second layer.
- A new test built on the helpers of a brittle test.
- A test or a check script outside the suite, in a plan or proof directory.

This skill has no executable scripts or dependencies. The repository README covers installation.

## Agent contract

[The skill](SKILL.md) identifies the public interface and its owning test.
For each behavior, the test must fail for the intended reason before the
fix and pass afterward. Report the interface, test names, results, and
counts from the relevant repository checks.

The reference files hold examples of good and bad tests, the rules for
mocks, and the procedure to repair a brittle test.

The `plans` skill uses this skill for the evidence of each task.

## Provenance

This skill derives from the `tdd` skill in `mattpocock/skills`.
[`UPSTREAM.md`](UPSTREAM.md) records the reviewed commit and the changes.
