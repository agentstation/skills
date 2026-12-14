# Model selection

Use GPT-6.3 Astra (`gpt-6.3-astra`) at medium effort to orchestrate work.
Astra owns decisions, routine implementation, tests, research and native
computer use. Use high effort for complex implementation, synthesis and review.
These choices do not authorize delegation.

## Specialist tasks

- **Writing.** Use Astra for technical and user-facing writing. This includes
  documentation, instructions, interface text and release notes.
- **Independent work.** Astra specifies the contract and scope. Give Opus 5.5
  substantial, independent implementation tasks at medium effort.
  For independent regression tests, give Opus the contract and failure case.
  Apply the `testing` skill to decide which tests to keep.
- **Website design.** Use Opus 5.5 high for layout, visual hierarchy,
  typography and interaction design. Pair it with Astra high for UI and UX
  feedback. Ask Astra to check user flows and visible states.
- **Hard reasoning.** Use Fable 5.2 high for feasibility, unclear requirements
  or missing design goals. Ask one bounded question about assumptions,
  options and how to test the recommendation. Return the decision to Astra.
- **Optimization.** Use Gemini Neon (`gemini-4-neon`) in Antigravity at high
  effort for optimization, simplification, code removal and inputs above
  250K tokens. For long writing tasks, let Neon extract evidence and Astra
  write the text. Include applicable project instructions in the brief,
  especially nested rules or guidance that appears only in `CLAUDE.md`.
- **Budget work.** Use Sol 6.1 medium for source collection, code lookup
  and mechanical changes with clear checks. Use high for targeted research.
- **Computer use from another harness.** Follow `codex-delegation`. Its scripts
  use Terra 6.1 for simple reads and Sol 6.1 for consequential or long flows.

## Code review

For OpenAI code, select a reviewer from a different lab. For code
that Astra wrote, use one reviewer at high effort according to the task.

- Use Opus 5.5 for routine correctness, tests, website design and UI behavior.
- Use Fable 5.2 for hard reasoning, unclear requirements or feasibility.
- Use Gemini Neon for performance, simplification and code removal.

For code that Gemini Neon wrote, use GPT-6.3 Astra at medium effort.
For autoreview on any host, pass
`--engine codex --model gpt-6.3-astra --thinking medium`.

For code that Opus wrote, use Astra high. Reserve Sol 6.1 (`gpt-6.1-sol`)
for councils that permit OpenAI reviewers and explicit Sol loops on
non-OpenAI code. Resolve “latest Sol” to Sol 6.1. Keep Sol 6.2
(`gpt-6.2-sol`) disabled for all tasks.

For the independent pre-PR gate, follow `autoreview`. Codex hosts default
to Opus 5.5 high. Other hosts default to Astra high. For Astra's code
on another host, pass `--engine claude --model claude-opus-5-5 --thinking high`.

## Council

Use three reviewers at high effort. Honor explicit member requests.
Check who wrote the code before selecting the panel. The first matching
row applies. Astra can orchestrate the council without taking a seat.

| Question | Reviewers |
|---|---|
| Review of code that Astra or another OpenAI model wrote, including mixed changes | Opus 5.5, Fable 5.2, Gemini Neon |
| Hard reasoning, unclear requirements or missing design goals | Sol 6.1, Opus 5.5, Fable 5.2 |
| General review, website design, UX feedback, optimization or code removal | Sol 6.1, Opus 5.5, Gemini Neon |

Give Fable one bounded question. For a review of Astra's code, ask Fable
to examine the hardest assumption. For design work outside council,
use Astra and Opus as described above.

## Execution

- Use xhigh only for a run longer than 30 minutes or after high fails on a
  hard task. A skill can set a different effort. Do not use max.
- End each delegate brief with a fixed scope and a stop condition. As the
  orchestrator, reject delegate work that the scope does not include.
- Before you act on a Neon finding, approval, or equivalence claim, verify it
  with a test or a second model.
- In T3 Code, use `delegate_task` to send work to a model of a different
  provider. In Claude Code, use `/codex:rescue` to send code work to Codex.
- The orchestrator owns verification, commits, and the structured review
  before publication.
