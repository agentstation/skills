# Autoreview maintenance

- Upstream: `openclaw/agent-skills`, path `skills/autoreview`.
- Keep `scripts/upstream/autoreview` an exact copy of upstream. Record the
  commit and SHA-256 in `UPSTREAM.md`.
- Put local behavior in `scripts/wrapper/`. Do not patch the vendored helper.
- Carry a divergence only when upstream lacks it and a test proves it. Record
  each divergence in `UPSTREAM.md`.
- Keep the reviewer table in `scripts/wrapper/reviewer.py` only.
- Keep the default cadence at the pre-PR gate for code changes.
- Keep repository-specific criteria in the repositories that own them.
- After each change, run `python3 -m pytest -p no:cacheprovider -q` here and
  `./scripts/validate-skills` from the repository root.
