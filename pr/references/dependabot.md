# Dependabot pull request

The orchestrator session of each repository owns its Dependabot pull requests.
A Dependabot change gets a review of its diff only. The batch run tests the
change on a runner.

In this file, `<base>` is the value of `pr.base`.

1. Security updates always target the default branch. Dependabot applies
   `target-branch` only to version updates. Retarget each security-update pull
   request to the base:

   ```bash
   gh pr edit <n> --base <base>
   ```

2. Get the branch without an install. Do not install a Dependabot change on the
   local machine. Do not run the package manager, the tests, or the build:

   ```bash
   gh pr checkout <n>
   ```

3. Run autoreview on the diff only. A Dependabot diff holds only manifests,
   lock files, or workflows. The pre-PR gate skips it, so run the manual branch
   review directly. Set `AUTOREVIEW` as in [gate](../SKILL.md#gate) step 5:

   ```bash
   git fetch origin <base>
   "$AUTOREVIEW" --mode branch --base origin/<base>
   ```

4. Apply the [red stop](../SKILL.md#red-stop). Merge only when no red batch
   issue is open.
5. Apply the [base check](../SKILL.md#base-check). Then merge to the base with
   the repository merge method.

The procedure is complete after the merge to `<base>`. It is also complete
when the report names the step that stopped the merge.
