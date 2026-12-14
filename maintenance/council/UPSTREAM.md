# Council updates

AgentStation derives this skill from [tstack](https://github.com/t3dotgg/tstack/tree/main/skills/council).
The `upstream-commit` field in [SKILL.md](../../council/SKILL.md) identifies the base.
[LICENSE.upstream](../../council/LICENSE.upstream) contains the MIT license.

AgentStation selects reviewers by task, checks optimization claims and uses
the local testing policy. Preserve these changes when upstream changes.

## Compare and merge

Run these commands from the AgentStation skills worktree in Bash.
The merge writes a candidate to a temporary directory. It leaves the
installed skill and both checkouts unchanged.

```bash
repo="$HOME/src/github.com/t3dotgg/tstack"
base=$(awk '/^  upstream-commit:/{print $2}' council/SKILL.md)
git -C "$repo" fetch origin main &&
next=$(git -C "$repo" rev-parse FETCH_HEAD) &&
git -C "$repo" diff "$base" "$next" -- skills/council LICENSE &&
tmp=$(mktemp -d) &&
git -C "$repo" show "$base:skills/council/SKILL.md" > "$tmp/base" &&
git -C "$repo" show "$next:skills/council/SKILL.md" > "$tmp/next" &&
git merge-file -p council/SKILL.md "$tmp/base" "$tmp/next" > "$tmp/candidate"
```

Review the candidate against the local file. Resolve any conflict markers
and inspect any new files or license changes. Keep the old base until you
accept the changes.

Then update the skill and set `upstream-commit` to
the full value of `$next`. Run `scripts/validate-skills` and the writing
linter. After the merge, use [skill-management](../../skill-management/SKILL.md)
to refresh council from `agentstation/skills`. A direct install from tstack
replaces the local changes.
