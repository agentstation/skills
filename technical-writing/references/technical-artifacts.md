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

## API documentation

- Keep endpoint names, fields, types, values, and status codes exact.
- For examples of routes with placeholders, include both forms.
  Copy the method and route template exactly, including each placeholder.
  Then substitute example values in a separate request.
  Before you finish, find both strings in the draft. Keep both under a
  word limit. Cut surrounding prose first.
- For a fixed route, show the request once. Use a sample response to
  explain the result when the source supplies one.
- Separate required behavior from optional behavior.
- State limits and defaults only when a source defines them.
- Give an error cause only when the system can identify it.

**Route with a placeholder**

> Use `GET /orders/{id}` to read an order. For order 42, send `GET /orders/42`.

**Fixed route**

> Send `GET /version`. A response of `2.1` means the server runs version 2.1.

For operational steps, use [Procedures](procedures.md). For normative
behavior, use [Requirements](requirements.md).

## Prompts, tools, and agent messages

- State the actor, action, object, condition, and expected result when they
  affect behavior.
- For a tool, define its inputs, outputs, state changes, errors, and stopping
  condition.
- For an agent message, separate observed results from inferred status.
- Preserve machine-readable values and required project terms exactly.
- Do not refer to private reasoning or context that the receiving agent cannot
  access.

## PRs, issues, and release notes

- State the changed behavior and its boundary.
- Name unchanged behavior when the boundary matters.
- Do not claim performance, compatibility, or safety without measurements.
- Use exact issue numbers, identifiers, versions, and flags.

## Comments and docstrings

- Add prose only when the task or project convention requires it.
- Explain a contract, intent, invariant, or non-obvious constraint.
- Do not narrate visible code.
- Run the linter on a supported source file or source directory. It extracts
  comments and docstrings before it applies prose rules.
- Do not pass a complete source file through a plain-text prose path.
- Keep code identifiers, commands, directives, and structured examples exact.
