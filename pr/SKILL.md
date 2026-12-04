---
name: pr
description: Local pull-request gate for a repository whose AGENTS.md sets pr.* keys and has no remote pull-request CI. Use there before you push a branch or run gh pr create, and for a Dependabot pull request, a hotfix, a merge-back, or a green-batch sign-off.
compatibility: Requires git, the GitHub CLI (gh), and the autoreview skill.
---

# Pull-request gate

The repository has no remote CI on a pull request. This gate is the only check
before the merge. A scheduled batch run tests the base branch later and moves
the promoted branch to a green commit.

Run each step in order. When a step fails, stop and report. Open the pull
request only after each step ran and passed.

## Configuration

Read the `pr.*` keys from the repository `AGENTS.md` first, then from the
workspace `AGENTS.md`. A repository value overrides a workspace value. Each key
is one list item:

```markdown
- `pr.base`: `develop`
- `pr.check`: `npm run verify:static`
- `pr.test`: `npm run test:affected -- --base {base}`
```

| Key | Required | Value |
|---|---|---|
| `pr.base` | Yes | The pull-request base branch. |
| `pr.check` | Yes | The static check command. |
| `pr.test` | Yes | The command that runs the tests that the change affects. |
| `pr.drills` | No | A drill selector command, or `<path>: <command>` items. |
| `pr.promoted` | No | The branch that the batch run and hotfix merges move, for example `main`. |
| `pr.run-now` | Batch | The command that starts a batch run now. |
| `pr.ci-workflow` | No | The CI workflow file. The default is `ci.yml`. |
| `pr.red-label` | No | The red-batch issue label. The default is `ci-batch-red`. |
| `pr.audit-label` | No | The promoted-branch audit label. The default is `ci-main-audit`. |

- Replace `{base}` in a command value with the gate base ref. The gate base ref
  is `origin/<pr.base>`, or `origin/<pr.promoted>` for a hotfix.
- Each gate command comes from its key. If a required key has no value, stop
  and report the key.
- The batch rules apply when `pr.promoted` has a value other than `pr.base`.
  Without that value, run only the [gate](#gate) and skip each batch rule.
  The batch rules are the red stop, the base check, "run now", sign-off,
  hotfix, and merge-back.
- In this file, `<base>` is the value of `pr.base`, and `<promoted>` is the
  value of `pr.promoted`.

## Gate

1. Inspect `git status`. Commit the intended change. The autoreview gate fails
   on a dirty worktree.
2. Rebase on the base:

   ```bash
   git fetch origin <base>
   git rebase origin/<base>
   ```

   Skip this step for a merge-back branch, which needs a true merge.
3. Run `pr.check`. Then run `pr.test`.
4. Run the drills. For a selector command, run it. For `<path>: <command>`
   items, run each command whose path the change touches. List the changed
   paths with `git diff --name-only origin/<base>...HEAD`.
5. Run autoreview with an explicit base:

   ```bash
   export AUTOREVIEW="${AGENTS_HOME:-$HOME/.agents}/skills/autoreview/scripts/autoreview"
   "$AUTOREVIEW" --gate pre-pr --mode auto --base origin/<base>
   ```

   Always pass `--base`. Without it and before a pull request exists, the
   helper reviews against `origin/main`.

   Every change gets a model review. If the gate prints `autoreview skipped`,
   run the manual branch review on the same diff:

   ```bash
   "$AUTOREVIEW" --mode branch --base origin/<base>
   ```

   The gate skips a diff with no substantive code path, for example a change
   to workflows, configuration, manifests, lock files, or documentation.
   Record in the pull-request body which mode ran. Follow the installed
   `autoreview` skill for findings. After a fix, commit it and run steps 3 to
   5 again.
6. Write the pull-request body. Use the [body form](#pull-request-body).
7. Apply the [red stop](#red-stop) when the batch rules apply.
8. Push with an explicit refspec:

   ```bash
   git push origin HEAD:refs/heads/<branch>
   ```

   A branch made from `origin/<base>` tracks `<base>`. With
   `push.default=upstream`, a bare `git push` updates `<base>` directly. After
   a rebase of a pushed branch, add `--force-with-lease`.
9. Open the pull request:

   ```bash
   gh pr create --base <base> --head <branch> --title "<title>" --body-file <file>
   ```

   `gh pr create` takes the bare branch name. Autoreview takes
   `origin/<base>`.
10. When the batch rules apply, apply the [base check](#base-check) before the
    merge. Run `pr.run-now` after the merge of a one-way-door change. A
    one-way-door change is a change that a revert cannot undo. Examples are a
    data migration, a wire or storage format change, and an external write.

The gate is complete when the pull request is open with the result of steps 3
to 5 in its body. It is also complete when the report names the cause of the
stop: a missing key, a failed step, or a red-stop issue. Step 10 applies later,
at the merge.

Use the installed `gh` skill for `gh` output, pagination, and repository
targeting.

## Pull-request body

The body has three sections:

- **Summary:** what changes and why.
- **Evidence:** each gate command and its result, the test counts, and the
  drills that ran. List the autoreview mode and its result. The mode is the
  pre-PR gate or the manual branch review.
- **Merge danger:** what breaks if the change is wrong, whether the change is a
  one-way door, and the rollback.

## Red stop

A red batch issue is open when a batch run on `<base>` failed after its retry.
Before `gh pr create --base <base>`, run:

```bash
gh issue list --label ci-batch-red --state open --json number,title,url
```

Use the `pr.red-label` value when the repository sets one.

- If the command fails, refuse. A failed check does not show an empty list.
- If the list has an issue, refuse the pull request. Report the issue number
  and keep the branch.
- Exception: a revert or a fix whose body names the open issue, for example
  `Fixes #<n>`.
- The owner of a red issue is the agent that merged the culprit. If that agent
  is unknown, the owner is the repository orchestrator.
- An open `ci-main-audit` issue does not stop a pull request. The repository
  orchestrator owns that issue and reports it.
- The merge-back pull request is exempt. The batch run does not promote before
  the merge-back lands, so a stop would also block the fix.

## Base check

When the batch rules apply, an agent merges a pull request only to `<base>`.
Before each `gh pr merge <n>`, run:

```bash
gh pr view <n> --json baseRefName --jq .baseRefName
```

- Merge only when the output equals `<base>`.
- If the command fails or prints another branch, stop and report the pull
  request and its base.
- Do not use the admin bypass. GitHub can apply the bypass to an admin merge
  with no `--admin` flag, so the base check is the guard.
- A person with merge authority merges each pull request to `<promoted>`.

## Other procedures

Each case has its own procedure. Read the file before the first command of the
case. The sign-off, the hotfix, and the merge-back are batch rules.

- **Dependabot pull request.** It does not use the [gate](#gate), and the
  change gets no local install. Read
  [`references/dependabot.md`](references/dependabot.md) before you check out
  the branch.
- **Sign-off.** Read [`references/sign-off.md`](references/sign-off.md) before
  you write "subject to a green batch that contains the commit".
- **Hotfix.** A hotfix is a fix that goes to `<promoted>` directly. Read
  [`references/hotfix.md`](references/hotfix.md) before you make the branch. A
  person with merge authority merges the hotfix. The agent never merges it.
- **Merge-back.** After a hotfix merge, do the merge-back in
  [`references/hotfix.md`](references/hotfix.md#merge-back).
