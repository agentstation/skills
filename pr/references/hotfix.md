# Hotfix and merge-back

In this file, `<base>` is the value of `pr.base`, and `<promoted>` is the value
of `pr.promoted`.

## Hotfix

A hotfix goes on top of the promoted branch. It does not start from a release
tag. A green hotfix does not go to `<promoted>` automatically. A person with
merge authority merges the hotfix pull request with a merge commit. The agent
never merges it.

1. Branch from the promoted tip:

   ```bash
   git fetch origin <promoted>
   git switch -c hotfix/<name> origin/<promoted>
   ```

2. Run the [gate](../SKILL.md#gate) steps 1 to 6 with `origin/<promoted>` as
   the base. The manual review rule of step 5 applies:

   ```bash
   "$AUTOREVIEW" --gate pre-pr --mode auto --base origin/<promoted>
   ```

3. Push with `git push origin HEAD:refs/heads/hotfix/<name>`.
4. Open a ready pull request to the promoted branch, with the autoreview output
   in its body:

   ```bash
   gh pr create --base <promoted> --head hotfix/<name> --title "<title>" --body-file <file>
   ```

5. Start the CI workflow on the branch and watch it. A red `hotfix/*` run gets
   no retry and no issue:

   ```bash
   gh workflow run ci.yml --ref hotfix/<name>
   gh run list --workflow ci.yml --branch hotfix/<name> --event workflow_dispatch -L 1 --json databaseId,headSha,status,url
   gh run watch <run-id> --exit-status
   ```

   Use the `pr.ci-workflow` value when the repository sets one. If the run is
   red, fix the branch, run the gate again, push, and start a new run.
6. Make sure that the green run tested the merge result. The run `headSha`
   must equal the pull-request head. The promoted tip must be an ancestor of
   that head:

   ```bash
   gh pr view <n> --json headRefOid --jq .headRefOid
   git fetch origin <promoted>
   git merge-base --is-ancestor origin/<promoted> <head-sha>
   ```

   If `<promoted>` moved, merge `origin/<promoted>` into the hotfix branch.
   Then run gate steps 3 to 5 with `origin/<promoted>` as the base, push, and
   start a new run. Do not push after the green run.
7. Ask the person with merge authority to merge the pull request with a merge
   commit. Give the run URL and the head SHA. The batch audit checks the merge
   commit. Its second parent must be the tested head, and its tree must equal
   the head tree.
8. After the merge, confirm the hotfix head with the
   [sign-off](sign-off.md) commands.
9. Do the [merge-back](#merge-back).

The agent stops at step 7 until the person merges. At that stop, the report
gives the green run URL and the head SHA. The hotfix is complete when the
sign-off condition holds and the merge-back is complete. It is also complete
when the report names the step that failed.

## Merge-back

After a hotfix merge, `<promoted>` holds commits that `<base>` does not hold.
The batch run skips until `<base>` contains the promoted tip.

1. Make the merge-back branch at the promoted tip:

   ```bash
   git fetch origin <promoted>
   sha=$(git rev-parse --short origin/<promoted>)
   git switch -c "merge/<promoted>-$sha" origin/<promoted>
   git push origin "HEAD:refs/heads/merge/<promoted>-$sha"
   ```

2. Open a pull request to the base. Apply the
   [base check](../SKILL.md#base-check), then merge. Do not rebase and do not
   squash:

   ```bash
   gh pr create --base <base> --head "merge/<promoted>-$sha" --title "<title>" --body-file <file>
   gh pr view <n> --json baseRefName --jq .baseRefName
   gh pr merge <n> --merge
   ```

3. If GitHub reports a conflict, merge `origin/<base>` into the merge-back
   branch. Resolve the conflict, run gate steps 3 to 5, and push.
4. Run `pr.run-now`.

The merge-back is complete when `<base>` contains the promoted tip and
`pr.run-now` started a batch run. It is also complete when the report names the
step or base check that stopped the merge.
