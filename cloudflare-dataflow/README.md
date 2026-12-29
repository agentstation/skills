# Cloudflare Dataflow Agent Skill

This Agent Skill enforces data-locality design for Cloudflare Durable Objects
and D1. Load it before adding a Durable Object class, splitting an entity
across objects, or putting D1 on a hot path.

The skill prevents these recurring architecture mistakes:

- Splitting one bounded entity across multiple Durable Objects where one SQLite
  transaction fits.
- Querying D1 or a remote Durable Object on every message or keystroke when a
  local lease avoids the hop.
- Using naive TTL caches for security revocations or best-effort app-code
  invalidation that new routes can bypass.
- Bypassing Cloudflare's Output Gate on durable receipts, or writing transient
  signals (typing, cursors, presence) to SQLite.

This skill has no executable scripts or dependencies. The repository README
covers installation.

## Agent contract

[The skill](SKILL.md) runs an atom-of-coordination gate and picks one of four
locality patterns. The four patterns are single-DO merge, outward KV or R2
push, bounded pull lease, and D1 trigger-guarded RAM lease.

The reference files cover the D1 trigger-guarded lease protocol with D1-clock
TTL fallbacks. They also cover expand, migrate, and contract DO consolidation.
