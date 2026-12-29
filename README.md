# AgentStation Skills

Reusable Agent Skills for Claude Code, Codex, and compatible hosts.

## Skills

| Skill | What it does | Details |
|---|---|---|
| `goago` | Runs and remediates the goago restriction-only Go linter. | [goago/README.md](goago/README.md) |
| `use-modern-go` | Applies target-version modern Go guidance and active goago policy to Go changes and reviews. | [use-modern-go/README.md](use-modern-go/README.md) |
| `codex-delegation` | Runs computer use and browser use on Codex from Claude Code or Antigravity. | [codex-delegation/README.md](codex-delegation/README.md) |
| `council` | Collects independent reviews and checks findings against the evidence. | [Council maintenance](maintenance/council/UPSTREAM.md) |
| `autoreview` | Runs an isolated second-model code review at a pre-PR gate or a configured checkpoint. | [autoreview/README.md](autoreview/README.md) |
| `pr` | Runs the local gate before a pull request in a repository with no remote pull-request CI. | [pr/README.md](pr/README.md) |
| `plans` | Keeps a durable plan that owns one outcome, with a status ledger, verifiable task criteria, and autonomous execution. | [plans/README.md](plans/README.md) |
| `testing` | Proves behavior before a fix and keeps cases that catch meaningful regressions. | [testing/README.md](testing/README.md) |
| `writing` | Guides replies, business writing, articles, technical documents, requirements and procedures. | [writing/README.md](writing/README.md) |
| `starport` | Operates a self-hosted Starport LLM inference gateway: install, start, catalog questions, and diagnosis. | [starport/README.md](starport/README.md) |
| `skill-management` | Explains the shared global skill setup and the commands that add, update, and remove a skill. | [skill-management/README.md](skill-management/README.md) |
| `cloudflare-dataflow` | Applies Cloudflare Durable Objects and D1 data-locality patterns, trigger-guarded leases, and in-place DO consolidation. | [cloudflare-dataflow/README.md](cloudflare-dataflow/README.md) |

## Install

Each skill installs into the shared `~/.agents/skills` directory:

```bash
npx skills add agentstation/skills --skill goago -g -a codex -a claude-code -y
npx skills add agentstation/skills --skill use-modern-go -g \
  -a codex -a claude-code -y
npx skills add agentstation/skills --skill codex-delegation -g -a codex -a claude-code -y
npx skills add agentstation/skills --skill council -g -a codex -a claude-code -a antigravity -y
npx skills add agentstation/skills --skill autoreview -g -a codex -a claude-code -y
npx skills add agentstation/skills --skill plans -g -a codex -a claude-code -y
npx skills add agentstation/skills --skill pr -g -a codex -a claude-code -y
npx skills add agentstation/skills --skill testing -g -a codex -a claude-code -y
npx skills add agentstation/skills --skill writing -g \
  -a codex -a claude-code -a antigravity -y
npx skills add agentstation/skills --skill skill-management -g -a codex -a claude-code -y
npx skills add agentstation/skills --skill cloudflare-dataflow -g \
  -a codex -a claude-code -a antigravity -y
```

The agent flags create the harness links. A manual link for each skill is not
required. Compatible harnesses that read `~/.agents/skills` use the same
canonical copy.

Update every installed global skill with:

```bash
npx skills update -g
```

The global skill lock records source and content metadata. It does not pin a
GitHub commit. Review upstream changes before a global update when
reproducibility matters.

Install from the GitHub source shown above for normal use. A local-path
install helps during development, but it records no updateable GitHub source
metadata.

Install `autoreview` before `pr`. Install `testing` with `plans`.
Project adapters keep local criteria and call the shared skills.

## Shared model selection

The council skill includes the [model selection policy](council/model-routing.md).
To use it across harnesses, link the installed file once. Preserve any
existing policy before you create the link.

```bash
ln -s skills/council/model-routing.md ~/.agents/model-routing.md
```

The link follows council updates. The shared instructions can reference
`~/.agents/model-routing.md` before a harness selects a delegate or reviewer.

## Make a skill unconditional

Installation makes a skill available. It does not make the skill's use
unconditional. Add a bootstrap rule to each harness's persistent user
instructions:

```markdown
## Default writing style

Use `writing` for substantive drafts and edits. Choose the profile
by what the reader needs to do. Preserve facts, uncertainty, conditions,
identifiers and approved terms. Follow project checks for technical text.
```

Use `~/.codex/AGENTS.md` for Codex, `~/.claude/CLAUDE.md` for Claude Code, and
`~/.config/goose/.goosehints` for Goose. Other harnesses need the equivalent
persistent user-instruction file.

## Repository layout

The repository follows the [Agent Skills specification](https://agentskills.io/specification).
It uses the `<name>/SKILL.md` layout at its root. The `skills` CLI discovers
this flat collection. `SKILL.md` addresses the agent. Each `README.md`
addresses a person. `GLOSSARY.md` holds the approved terms for this
repository.

Validate every skill after a change:

```bash
./scripts/validate-skills
```

See a derivative skill's `UPSTREAM.md` for its provenance.
