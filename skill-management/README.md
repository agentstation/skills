# Skill management

The `skill-management` skill explains the global Agent Skills setup that all
harnesses share, and it gives the commands that change it. One canonical copy
of each skill is in `~/.agents/skills`. Each harness reads that directory or
links to it.

[`SKILL.md`](SKILL.md) holds the agent-facing contract. This page covers
install and the checks.

## Install

```bash
npx skills add agentstation/skills --skill skill-management -g \
  -a codex -a claude-code -a antigravity -y
```

## Use

Ask the agent for the installed skills, the source of a skill, or the command
that adds, updates, or removes one. The agent runs `scripts/skill-inventory`, which
reads the lock file and the harness links and changes nothing:

```bash
"${AGENTS_HOME:-$HOME/.agents}/skills/skill-management/scripts/skill-inventory"
```

The script prints paths in the `~` form, so its output does not show the user
name.

## Check the skill

Run these commands from the repository root:

```bash
python3 -m pytest -p no:cacheprovider -q skill-management/tests
./scripts/validate-skills
"${AGENTS_HOME:-$HOME/.agents}/skills/technical-writing/scripts/technical-writing" lint skill-management --format text
```

The tests use a scratch home directory. They do not read the real one, and
they do not run the `skills` CLI.
