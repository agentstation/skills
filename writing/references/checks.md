# Technical checks

Use the nearest project configuration and glossary. Apply the
[controlled rules](rules.md) to durable technical text. Use developer
mode for technical documents and requirements. Use strict mode for
procedures, safety instructions and controlled errors.

Run the applicable command. For a draft, use `-` to read standard input.

```bash
TW="${AGENTS_HOME:-$HOME/.agents}/skills/writing/scripts/technical-writing"
"$TW" lint <path> --format text
"$TW" lint <procedure-path> --mode strict --format text
```

Resolve failures and complete the [human checks](conformance.md).
Verify each requirement against its acceptance checks even when lint passes.

Consult these references only for the issue at hand.

- [Glossary maintenance](glossary.md) for new or disputed terms.
- [Configuration](../CONFIG.md) for rule settings and file selection.
- [Formulaic style](formulaic-style.md) for stock phrases.
- [ASD-STE100 scope](asd-ste100.md) for conformance claims.
