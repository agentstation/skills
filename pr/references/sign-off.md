# Sign-off

A sign-off that depends on CI uses the phrase "subject to a green batch that
contains the commit". Before you write that phrase for a commit, run:

```bash
git fetch origin <promoted>
git merge-base --is-ancestor <sha> origin/<promoted>
gh issue list --label ci-main-audit --state open --json title --jq '[.[]|select(.title|startswith("main audit: workflow change")|not)]|length'
```

In this file, `<promoted>` is the value of `pr.promoted`.

The condition holds only when `merge-base --is-ancestor` exits 0 and the issue
count is `0`. The count ignores a workflow change issue, which reports a
workflow edit for review and not an outside update. Use the `pr.audit-label`
value when the repository sets one. A `promoted: <sha>` line in a run summary
is not evidence.

If a command fails or the condition does not hold, do not write the phrase.
Report the result of each command.
