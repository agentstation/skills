---
name: technical-writing
description: Writing and editing for business decisions, articles, technical explanations, documentation, requirements, procedures and visual evidence. Use for substantive drafts, rewrites and reviews. For short replies, answer directly. Follow the requested form for fiction or exact reproduction.
---

# Writing

Identify the reader and what they need to do after reading. Follow the
requested format and project instructions. For mixed documents, choose
the guidance for each section. Load only the relevant references.

| Reader needs to | Read |
|---|---|
| Get an answer or status | [Conversation](references/conversation.md) |
| Make a decision or respond | [Business](references/business.md) |
| Learn, solve a problem or look up behavior | [Technical documentation](references/technical-artifacts.md) |
| Follow a discovery or argument | [Articles](references/articles.md) |
| Specify or verify an obligation | [Requirements](references/requirements.md) |
| Perform an operation or recover from failure | [Procedures](references/procedures.md) |
| Interpret a chart, diagram or comparison | Also read [Visual explanations](references/visual-explanations.md) |

## Draft and check

1. Separate observations, inferences, proposals and unknowns. Preserve
   conditions, units, exceptions and exact identifiers. Use style samples
   for form only unless the user also supplies them as factual sources.
2. For edits, follow [Rewrite](references/rewrite.md). For project terms,
   check the nearest glossary and [glossary guidance](references/glossary.md).
3. Draft from the facts. Use the reference examples for structure.
   The linked works are optional reading. The examples here are fictional.
4. Check the draft against the brief. Keep each claim within the evidence.
   Verify limits, dates and commitments. Name the specific unknown.
5. Apply the reader check. Cut repeated explanations before cutting conditions.
   Check the requested length and format. Return only the requested text.

## Technical checks

For durable technical text, follow the [controlled rules](references/rules.md)
and [human checks](references/conformance.md). Use `developer` for technical
documents and `strict` for procedures, safety instructions and controlled errors.
Check requirements for verifiability even when the linter passes.

Follow the nearest project configuration. For a file or substantive technical
draft, run the applicable check and resolve failures.

```bash
TW="${AGENTS_HOME:-$HOME/.agents}/skills/technical-writing/scripts/technical-writing"
"$TW" lint <path> --format text
"$TW" lint <procedure-path> --mode strict --format text
```

Writing profiles do not change CLI modes. For ordinary conversation,
business correspondence and articles, use the reader checks unless the
project requires lint. See [configuration](CONFIG.md), [stock phrases](references/formulaic-style.md)
and [standard scope](references/asd-ste100.md) when relevant.
