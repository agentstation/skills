# Technical artifacts

## Choose the structure

- For a tutorial, guide a beginner to one working result.
- For a how-to, start with the task and prerequisites. Show how to verify success.
- For reference material, group exact inputs, defaults, outputs and exceptions.
- For an explanation, lead with the cause. Show one example and its result.

## Example

**Weak**

> Cache behavior depends on configuration.

**Explanation**

> The cache key includes the language. You cache a page in English.
> The first request for that page in French misses because its key differs.

## Reader check

Can the reader predict the result when one input changes? Explain the
mechanism once. Keep an option beside the action it affects. For a command,
show how to recognize success.

Check the force of each claim against the source.

| Source says | Preserve | Unsupported inference |
|---|---|---|
| After an event | Order | Immediate completion |
| No published limit | The limit is unknown to the reader | No limit exists |
| Default behavior | What happens without an override | The behavior cannot change |
| One request | The scope of that request | A permanent setting |

- [Diátaxis](https://diataxis.fr/) separates learning, doing, lookup and understanding.
- [SQLite conflict handling](https://www.sqlite.org/lang_conflict.html)
  puts exceptions beside the behavior they modify.
- [Google SRE postmortem](https://sre.google/sre-book/example-postmortem/)
  separates observed impact from corrective work and names an owner for each action.

## Documentation and technical web pages

- Define the audience and task before you draft.
- Introduce each concept before you use it in a procedure.
- Put prerequisites before setup steps.
- Use the project glossary in navigation, headings, body text, and examples.
- Keep marketing claims out of developer documentation.

## READMEs and getting-started guides

- State what the project does with concrete behavior.
- List prerequisites before installation commands.
- Give one tested path before alternatives.
- State the expected result of each verification step.
