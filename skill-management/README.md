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

## Antigravity CLI read access

Antigravity can list a skill but deny `read_file` on its `SKILL.md`.
The inventory checks the links. A live read checks the CLI permissions.

If the links work but the CLI denies access, find the absolute path of
the shared directory. Run this command in a terminal.

```bash
(cd "${AGENTS_HOME:-$HOME/.agents}/skills" && pwd -P)
```

In `~/.gemini/antigravity-cli/settings.json`, add one entry to
`permissions.allow`. Replace `<absolute-skills-path>` with the
printed path. Preserve all existing settings and permission entries.
For a new file, use this structure.

```json
{
  "permissions": {
    "allow": [
      "read_file(<absolute-skills-path>)"
    ]
  }
}
```

This grants read access to the shared skills tree, including reference
files. It grants no write access. The same entry covers
`~/.agents/model-routing.md` when it links to
`skills/council/model-routing.md` under `~/.agents`. Leave the rest of
`~/.agents` outside the grant.

### Verify the saved permission

Start a fresh `agy` session in a separate project without a `--settings`
override. With `testing` and `council` installed and the routing link in
place, give Neon this prompt.

> Use only `read_file`. Read the testing and council `SKILL.md` files
> through their advertised paths. Read `testing/references/layers.md`
> relative to the skills directory and `~/.agents/model-routing.md`.
> Report each path and any read failures. Give the two retention examples
> and the council members for code that Astra wrote. Do not run a council.

Check that all four reads returned content. Compare the answer with the
installed files. A skill listing or a successful slash command alone
cannot confirm direct file access.

## Check the skill

Run these commands from the repository root:

```bash
python3 -m pytest -p no:cacheprovider -q skill-management/tests
./scripts/validate-skills
"${AGENTS_HOME:-$HOME/.agents}/skills/technical-writing/scripts/technical-writing" lint skill-management --format text
```

The tests use a scratch home directory. They do not read the real one, and
they do not run the `skills` CLI.
