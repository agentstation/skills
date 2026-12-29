---
name: cloudflare-dataflow
description: Design, review, and optimize Cloudflare Durable Objects and D1 dataflow. Use before creating a new Durable Object class, splitting state across Durable Objects, querying D1 on a Durable Object hot path, or tuning Durable Object latency and durability.
license: MIT
metadata:
  author: agentstation
---

# Cloudflare Dataflow

Move data to the Durable Object that processes it. Keep external D1 queries and
cross-DO RPCs off steady-state hot paths unless an isolation or privacy boundary
requires them.

Use this skill alongside Cloudflare's upstream `durable-objects` skill, which
covers API syntax. Read the reference files only when the task needs that
pattern.

## 1. Atom-of-coordination gate

Before creating a Durable Object class or splitting state across objects, check
three questions:

1. **Do these records mutate atomically or check each other on hot paths?**
   Put coupled records in one SQLite-backed Durable Object. Cloudflare has no
   cross-DO transactions and no DO-plus-D1 transactions. Splitting coupled state
   creates fencing sagas and extra network hops.
2. **Does one object stay within single-DO limits?**
   One SQLite DO handles ~1,000 req/s and 10 GB on Workers Paid. Keep a bounded
   user, document, or room in one class until load requires sharding.
3. **Does privacy forbid co-location?**
   Do not merge separate users into one room DO if the protocol hides
   relationships. Sealed-sender messaging needs per-user mailboxes, not shared
   rooms.

Separate code modularity from network boundaries. Keep the Durable Object class
as a thin facade. Delegate each domain concept to its own SQLite store module
in the same thread instead of splitting network actors.

## 2. Choose the data-locality pattern

Some data belongs to a wider scope than one Durable Object, such as billing,
routing, high-throughput queues, or an external security ledger. Match the
pattern to the load profile and freshness guarantee instead of pulling D1 or a
remote Durable Object on every hot request:

| Pattern | Hot-path cost | Freshness | Use when |
|---|---|---|---|
| **Merge into one DO** | 0 ms (in-thread SQL) | Immediate, single-tx ACID | Coupled records share an atomic lifecycle inside one entity's scale bounds (`<= ~1,000 req/s`, `<= 10 GB`). |
| **Control plane + regional data shards** | Regional DO RTT | Sharded per region or partition | High-throughput ingestion, queues, or hot rooms exceed one Durable Object's throughput or need regional placement. |
| **Outward push to KV / R2** | ~1–5 ms | Eventual (versioned snapshots) | Read-heavy routing maps, shard layouts, or static configuration. Never for immediate security holds. |
| **Bounded pull lease** | 0 ms (RAM) | Bounded (`expiry - clock_margin`) | Quotas, billing approvals, or soft limits where short bounded exposure is acceptable. |
| **Trigger-guarded RAM lease** | 0 ms (RAM) | Immediate (`~1 RPC` before D1 commit) | Permissions, access revocations, or security holds that need 0 ms hot reads and immediate enforcement. |
| **Direct D1 primary or Read Replication** | D1 RTT | Primary or session-consistent | Cold admin lookups, cross-entity queries, or low-frequency operations where lease bookkeeping adds complexity without saving hot-path latency. |

- Read [`references/trigger-guarded-lease.md`](references/trigger-guarded-lease.md)
  for the D1 trigger-guarded lease protocol, runtime model, variation matrix
  (unbounded vs. D1-clock TTL, direct vs. coordinator fan-out), and SQLite/DO
  implementation invariants.
- Read [`references/do-consolidation.md`](references/do-consolidation.md) to
  merge fragmented DOs in-place without fencing active traffic.

## 3. Hot-path and durability guardrails

- **Protect durable handoffs with the Output Gate.** Commit the payload, replay
  key, and usage count in one `ctx.storage.transactionSync()`. Let Cloudflare's
  Output Gate hold the reply until disk quorum finishes. Do not use
  `{ allowUnconfirmed: true }` for durable messages or edits.
- **Keep loss-tolerant traffic off disk.** Route typing indicators, cursors,
  presence pings, and transient signals through a RAM-only ephemeral path.
- **Keep slow external I/O off the hot turn.** Move Git pushes, webhooks, and
  batch exports outside the edit queue. Call `await ctx.storage.sync()` before
  external writes when local intent must be durable first.
- **Respect single-thread SQLite rules.** Use `blockConcurrencyWhile()` only
  for constructor setup and schema migrations. Never call it per request or
  across external I/O. Consume `SqlStorageCursor` results synchronously (for
  example, `.toArray()`) before any `await`.
- **Use Hibernating WebSockets and one alarm multiplexer.** Store connection
  routing tags (such as device ID and generation) in `ws.serializeAttachment()`.
  Multiplex per-concept schedules onto one `alarm()` using the earliest due
  timestamp.

## Review checklist

Before approving a Durable Object or D1 design, verify each item:

- [ ] Every hot-path cross-DO RPC or D1 read explains why none of the
      data-locality patterns above removes it.
- [ ] No new DO class splits a bounded entity that fits in an existing DO's
      SQLite database.
- [ ] Any RAM cache of remote state stays out of persistent DO storage. It uses
      either a bounded TTL (minus clock margin) or a D1 trigger guard with
      synchronous invalidation.
- [ ] Durable receipts wait on local SQLite commit. Ephemeral signals skip disk.
- [ ] Production schema or DO migrations use expand, migrate, and contract
      without fencing active customer state.
