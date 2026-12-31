# Model selection

Use Gemini Neon (`gemini-4-neon`) at high effort to orchestrate complex,
multi-wave or iterative plans. Use GPT-6.3 Astra (`gpt-6.3-astra`) at medium
effort for simple plans, one-shot items, research, decisions and computer use.
Use Astra at high effort for complex coding, synthesis and review. These
choices do not authorize delegation.

## Specialist tasks

| Task | Model | Effort |
|---|---|---|
| Complex, multi-wave or iterative plan orchestration | Gemini Neon | High |
| Complex coding work | Astra 6.3 (slightly preferred) or Opus 5.6 | High |
| Simple or default coding work, debugging and regression tests | Opus 5.6 | Medium |
| Profiling, bottleneck analysis and iterative performance fixes | Opus 5.6 | Medium, high for complex work |
| Drawings, screenshots, diagrams and visual diffs | Opus 5.6 | Medium, high for complex work |
| Time estimates, task sequencing and schedules | Opus 5.6 | High |
| Game pacing, progression and difficulty curves | Opus 5.6 | High |
| Animation timing, choreography, trailer pacing and video editing | Opus 5.6 | High |
| Web and slide design, layout, typography and interactions | Opus 5.6 | High |
| Scroll effects, transitions and visual storytelling across a page | Opus 5.6 | High |
| 3D scenes, geometry, physics, animation implementation and rendering | Opus 5.6 or Astra 6.3 | High |
| UX checks | Opus 5.6 or Astra 6.3 | High |
| Articles and matching an author's voice | Astra 6.3 | High |
| Technical documentation and complex explanations | Gemini Neon | High |
| Large refactors, code cleanup and simplification | Gemini Neon | High |
| Repair or removal of brittle or redundant tests | Gemini Neon | High |
| Benchmark design and independent performance analysis | Gemini Neon | High |
| Inputs above 250K tokens | Gemini Neon | High |
| Unclear goals, hard reasoning and feasibility | Fable 5.2 | High |
| Existing Sonnet workflows | Sonnet 5.6 (`claude-sonnet-5-6`) | Medium, high for complex work |
| Source collection, code lookup and mechanical changes | Sol 6.1 | Medium, high for targeted research |

- Before assigning implementation to Astra or Opus, have the orchestrator
  select the owning component and approach. Specify the observable outcome,
  failure case, invariants and interfaces to verify. Follow `testing` for all
  test changes.
- Ask the implementer to flag a simpler solution. If the approach cannot meet
  the goal or requires new architecture, stop and return the decision to the
  orchestrator.
- For optimization, give Opus the workload, baseline, target and tradeoffs
  to avoid. Repeat the same benchmark after each change. Use Neon to challenge
  unnecessary abstractions and check the benchmark method.
- For schedules, give Opus the available time, deadlines and dependencies.
- For technical articles, use Neon for the explanation and Astra for voice.
- Run Neon (`gemini-4-neon`) in Antigravity. Include nested project rules and
  relevant `CLAUDE.md` instructions.
- Ask Fable one bounded question about assumptions, options and how to test them.
  The orchestrator makes the decision.
- On Claude Code with Opus 5.6, use native computer use when enabled. For
  isolated Chrome profiles or other harnesses, follow `codex-delegation`. Its
  scripts use Terra 6.1 for simple reads and Sol 6.1 for consequential or long
  flows.

## Code review

Select the reviewer by code author, including delegated changes.
For OpenAI code, use a reviewer from another lab.
For the pre-PR gate, follow `autoreview`. The first matching row applies.

| Author | Reviewer | Autoreview override |
|---|---|---|
| Any OpenAI model, including mixed changes | Opus 5.6 high | `--engine claude --model claude-opus-5-6 --thinking high` |
| Gemini Neon | Astra 6.3 medium | `--engine codex --model gpt-6.3-astra --thinking medium` |
| Opus, Sonnet or Fable | Astra 6.3 high | `--engine codex --model gpt-6.3-astra --thinking high` |

For specialist review of OpenAI code, use one reviewer at high effort.

- Use Opus for correctness, tests, UI behavior and performance defects.
- Use Neon for simplification and independent checks of benchmark results.
- Use Fable for feasibility and unclear requirements.

For Sol reviews, use Sol 6.1 (`gpt-6.1-sol`) only on eligible councils
or explicit Sol loops on non-OpenAI code. Resolve “latest Sol” to Sol 6.1.
Keep Sol 6.2 (`gpt-6.2-sol`) disabled for all tasks.

## Council

Use three reviewers at high effort. Honor explicit member requests.
Check authorship first. The first matching row applies.

| Question | Reviewers |
|---|---|
| Review of OpenAI code, including mixed changes | Opus 5.6, Fable 5.2, Gemini Neon |
| Hard reasoning, unclear requirements or missing design goals | Sol 6.1, Opus 5.6, Fable 5.2 |
| Web design, slides, UX or 3D graphics | Astra 6.3, Opus 5.6, Gemini Neon |
| General review, optimization or code removal | Sol 6.1, Opus 5.6, Gemini Neon |

Follow the `council` skill for the review procedure.
Specialist task assignments apply outside council.

## Execution

- Use xhigh only for a run longer than 30 minutes or after high fails on a
  hard task. A skill can set a different effort. Do not use max.
- End each delegate brief with a fixed scope and a stop condition. As the
  orchestrator, reject delegate work that the scope does not include.
- Verify findings and objections from other models against the code and tests
  instead of deferring to them.
- If an OpenAI or Codex model refuses or fails a task with a cybersecurity-risk
  flag, fall back to Gemini Neon (`gemini-4-neon`) at high effort instead of
  rephrasing and retrying that model.
- Before you act on a Neon finding, approval, or equivalence claim, verify it
  with a test or a second model.
- In T3 Code, use `delegate_task` to send work to a model of a different
  provider. In Claude Code, use `/codex:rescue` to send code work to Codex.
- The orchestrator owns verification, commits, and the structured review
  before publication.
