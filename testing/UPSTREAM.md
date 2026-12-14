# Upstream

AgentStation derives this skill from:

- Repository: https://github.com/mattpocock/skills
- Path: `skills/engineering/tdd`
- Reviewed commit: `72188b29f453b07d5759c56e303e1542cb1cea92`
- Reviewed: 2026-12-04
- License: MIT

The upstream license appears in `LICENSE.upstream`.

This skill takes these parts from the upstream skill:

- The definition of a good test as proof of behavior at a public interface.
- The seam vocabulary.
- The implementation-coupled, tautological, and horizontal slicing defects.
- The vertical slice rule and the rule that a test fails before the change.
- Most examples in `references/examples.md` and `references/mocks.md`. They
  come from the upstream `tests.md` and `mocking.md` files.

AgentStation rewrites the instructions and changes these parts:

- The agent selects the seam from the code and names it in the report. The
  upstream skill stops to confirm each seam with the user.
- The procedure starts with the existing tests and changes the owning test
  before it adds a test.
- Each retained behavior has one owning test at one layer. `references/layers.md`
  adds the rules for duplicate layers and brittle tests.
- `references/examples.md` adds the example with two owners, and
  `references/mocks.md` adds the section "Honest mock".
- The document structure applies `skills/productivity/writing-for-agents`
  from the same upstream commit. Each step ends with a completion
  criterion, and each rule has one location.
- A test lives in the repository suite, not in a plan directory, a proof
  directory, or a separate script.
- The skill distinguishes temporary proof from permanent coverage.
  Preserve the retention criteria, deletion limits and evidence report.
  The distinction follows [tstack full-send](https://github.com/t3dotgg/tstack/blob/1b7c50ecfdd85154180fa0282a75a7f635ea451e/skills/full-send/SKILL.md).
- The skill does not depend on the upstream `codebase-design` and
  `code-review` skills.

To update this skill:

1. Review a specific upstream commit of `skills/engineering/tdd`.
2. Compare the upstream skill, its reference files, and its license.
3. Update the provenance fields in `SKILL.md` and in this file together.
4. Preserve the AgentStation changes in the list above.
5. Run `scripts/validate-skills` and the technical-writing linter.
