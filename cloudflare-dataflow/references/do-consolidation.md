# Consolidating Fragmented Durable Objects In-Place

Use this guide when one logical entity was split across several Durable Object
classes and you want to co-locate its state without disrupting live traffic.
Common examples include a user with bounded devices or a document with metadata
and edits.

## Expand the existing owner in-place

Choose the existing Durable Object class that already owns the stable opaque
ID, authentication bindings, directory pointers, or signed tokens. Expand that
Durable Object in-place instead of creating a new class:

- Existing object IDs, JWTs, directory pointers, and external journal
  references stay valid with zero identity migration.
- Absorbed concepts share one `ctx.storage.transactionSync()` call for full
  ACID consistency. You can delete cross-DO fencing sagas, prepare/activate
  handoffs, and out-of-order dispatch queues.
- The design relies on GA Cloudflare primitives (SQLite-backed Durable Objects
  and Hibernating WebSockets). Avoid separate child SQLite databases (such as
  facets) when single-transaction ACID across tables is the goal.

## Keep the Durable Object class a thin facade

Co-locating storage into one Durable Object does **not** mean merging all code
into one monolithic class file:

- Partition tables by concept prefix and child key (for example, `device_id`
  and `generation`).
- Move each concept's invariants, SQL queries, and errors into its own module
  (`account`, `prekeys`, `mailbox`). Pass `ctx.storage.sql` so every module
  runs synchronously in the same turn.
- Multiplex per-concept timers onto the Durable Object's single `alarm()`. Set
  the alarm to `min(nextDueAt)` across all concept schedules after each write.
- Store the child locator (for example, `deviceId` and `mailboxGeneration`) in
  `ws.serializeAttachment()`. Route each Hibernating WebSocket wake straight to
  the owning store module.

## Customer-safe rollout: expand, migrate, contract

For live production systems, never fence active mailboxes or reset namespaces.
Consolidate one absorbed class at a time across three releases:

1. **Expand:** Add numbered, forward-only SQLite migrations to the target
   Durable Object class. Start with the smallest, lowest-risk absorbed class.
   Dual-read and lazily migrate legacy records while writing new records to the
   consolidated object.
2. **Migrate:** Drain or backfill remaining active records from the legacy
   Durable Object until empty. Keep legacy RPC paths open across rolling
   deploys and rollback windows.
3. **Contract:** Remove dual-read fallbacks, cross-DO fencing sagas, and the
   retired Durable Object binding after the support and rollback window closes.

## When NOT to consolidate

- **Metadata-privacy boundaries:** Do not merge separate users into one room
  DO when the protocol hides the social graph.
- **Unbounded hot rooms or tenants:** Split high-fan-out rooms or shared
  indexes when load nears 1,000 req/s or 10 GB.
- **Cross-continent child placement:** Split a child actor only when its user
  lives on another continent and measurements justify the hop.

## Primary sources

- [Zero-latency SQLite storage in every Durable Object](https://blog.cloudflare.com/sqlite-in-durable-objects/)
- [Durable Objects: Easy, Fast, Correct](https://blog.cloudflare.com/durable-objects-easy-fast-correct-choose-three/)
- [Durable Objects Architecture examples](https://developers.cloudflare.com/durable-objects/best-practices/architecture-examples/)
- [Use WebSockets (Hibernation API)](https://developers.cloudflare.com/durable-objects/best-practices/websockets/)
