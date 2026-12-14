---
name: skill-management
description: Global Agent Skills setup that all harnesses share. Use before you add, update, remove, or edit a global skill. Use when the user asks which skills are installed, where a skill comes from, or how the harness links work, and when a harness cannot find or read a skill.
compatibility: Requires Node.js with npx for the skills CLI, and Python 3.10 or later for the inventory script.
---

# Skill management

All harnesses share one copy of each global skill. The `skills` CLI owns that
copy and the links. Do not copy a skill into a harness directory by hand.

## Layout

| Path | Content |
|---|---|
| `~/.agents/skills/<name>/` | The canonical copy of each global skill. |
| `~/.agents/.skill-lock.json` | The source and the installed commit of each skill. The CLI writes it. |
| `~/.agents/AGENTS.md` | The global instructions. They are not a skill. |
| `~/.agents/skills/synced/` | Skills that a desktop application syncs. The CLI does not own them. |

A harness gets the skills in one of three modes:

| Mode | Example | Effect |
|---|---|---|
| Direct read | Codex reads `~/.agents/skills`. | No link is necessary. |
| Directory link | `~/.claude/skills` links to `~/.agents/skills`. | Each new skill appears with no further step. |
| Skill links | `~/.gemini/config/skills/<name>` links to `~/.agents/skills/<name>`. | The CLI adds one link for each skill. |

The global instructions use the same idea. A harness file such as
`~/.codex/AGENTS.md` links to `~/.agents/AGENTS.md`, or imports it.

## Read the current state

Answer from the inventory script in this skill directory, not from memory:

```bash
scripts/skill-inventory
```

It prints each source with its skills, the link mode of each harness, and each
problem. It changes nothing. Exit status `1` means that a problem exists.
`npx -y skills ls -g` gives the CLI view of the same state.

The read is complete when the answer agrees with the inventory output. If the
exit status is not `0`, the answer also gives each problem line.

## Change the skills

Run each command with `-g`. Without it, the CLI can install into the current
project.

| Task | Command |
|---|---|
| Add a skill | `npx -y skills add <owner>/<repo> --skill <name> -g -a codex -a claude-code -a antigravity -y` |
| Add all skills of a source | `npx -y skills add <owner>/<repo> -g -a codex -a claude-code -a antigravity -y` |
| Update all skills | `npx -y skills update -g -y` |
| Update one skill | `npx -y skills update <name> -g -y` |
| Remove a skill | `npx -y skills remove <name> -g -y` |
| Refresh a skill with a local source | `npx -y skills add <path> -g -a codex -a claude-code -a antigravity -y` |

- Give one `-a <agent>` option to `add` for each harness in use. The examples
  show three. Without `-a`, the CLI selects the harnesses itself. It can omit
  a harness that needs links, and it can try a harness that is not installed.
- `update` does not refresh a skill that has a local source. Add it again
  from its path.
- An update replaces the canonical copy with the latest commit of the source.
  Read the upstream changes first when a skill controls a gate or a tool.
- A skill from a third party can contain instructions and scripts. Read a new
  skill before you add it.

Run the inventory script after each change. The change is complete when
`scripts/skill-inventory` exits 0 with no problem, or when the report names
each remaining problem.

## Keep the CLI current

`npx` runs the `skills` CLI from a cache, so no global install is necessary.
Compare the cached version with the published version:

```bash
npx -y skills --version
npm view skills version
```

If the two differ, run `npx -y skills@latest --version` one time. That command
refreshes the cache.

## Edit a skill

Edit a skill in its source repository. Do not edit a file below
`~/.agents/skills`, because the next update overwrites it.

1. Find the source of the skill in the inventory output.
2. Change the skill in its source repository, and use that repository's
   checks and pull-request procedure.
3. After the merge, update the skill and run the inventory script.

The edit is complete when the source repository and the global copy hold the
change, and `scripts/skill-inventory` reports no problem. Before the merge,
report that the global update waits for the merge.

Keep a procedure in a skill, and keep `~/.agents/AGENTS.md` short. A skill
loads only when a task needs it, but the global instructions load in each
session.

## Problems

| Inventory line | Action |
|---|---|
| `<name> is in the canonical directory but not in the lock file` | The CLI did not install it. Ask the user before you remove it. |
| `<name> is in the lock file but not in the canonical directory` | Add the skill again from its source. |
| `<path> is a broken link` | The skill was removed. Delete only that link. |
| `<path> has no link for <name>` | Add the skill again with an `-a` option for that harness. |
| Antigravity lists a skill but denies `read_file` | Check [Antigravity CLI read access](README.md#antigravity-cli-read-access). |
| A harness does not list a new skill | Start a new session. A harness reads the skills at the start. |
