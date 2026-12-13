# Testing Agent Skill

This Agent Skill makes a coding agent prove a change with a small number of
tests in the repository suite. Each test asserts behavior at a public
interface, and each behavior has one owning test.

The skill prevents these defects:

- A new pile of tests when an existing test owns the behavior.
- A test that asserts the implementation and fails after a refactor.
- The same behavior asserted again at a second layer.
- A new test built on the helpers of a brittle test.
- A test or a check script outside the suite, in a plan or proof directory.

## Install

Install the skill globally with the skills CLI:

```sh
npx skills add agentstation/skills --skill testing -g \
  -a codex -a claude-code -y
```

The skill has no scripts and no dependencies.

## Agent contract

[The skill](SKILL.md) identifies the public interface and its owning test.
For each behavior, the test must fail for the intended reason before the
fix and pass afterward. Report the interface, test names, results, and
counts from the relevant repository checks.

The reference files hold examples of good and bad tests, the rules for
mocks, and the procedure to repair a brittle test.

## Use with the global instructions

Add one rule to the persistent user instructions so that each harness loads
the skill:

```markdown
- Use the `testing` skill when you add or change a test.
```

The `plans` skill uses this skill for the evidence of each task.

## Provenance

This skill derives from the `tdd` skill in `mattpocock/skills`.
[`UPSTREAM.md`](UPSTREAM.md) records the reviewed commit and the changes.
