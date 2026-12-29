# Trigger-Guarded RAM Lease (D1 + Durable Objects)

Use this pattern when a Durable Object must enforce external D1 permissions,
roles, or security holds on a hot path. It removes per-request D1 reads without
introducing a stale TTL cache.

## Why naive approaches fail

| Approach | Failure mode |
|---|---|
| Read D1 on every request | Adds tens of milliseconds to every hot operation and saturates D1's single-threaded SQL budget under busy traffic. |
| Plain RAM TTL cache in the DO | Leaves revoked or suspended actors active for the full TTL window. |
| Best-effort push invalidation in app code | Any new route, migration, or raw SQL script that forgets to call `invalidate()` silently serves stale authority. |

## Protocol

### 1. Register-before-read (cold wake)

1. The Durable Object creates a unique `ticket` and inserts a row into a D1
   watch table (for example, `access_watch`). Guard the insert so it fails if a
   pause row is active for that scope.
2. Compute `expires_at_ms` using **D1's own SQLite clock** inside the `INSERT`
   statement. Return the remaining duration to the Durable Object.
3. Read the authoritative state from D1 primary and store the positive decision
   **in DO RAM only**. Never write the lease to DO SQLite or KV. Clamp the
   local RAM expiry to `local_now + remaining_ms - clock_margin_ms`. For
   example, a `30_000 ms` D1 watch with a `2_000 ms` margin yields a
   `28_000 ms` RAM lifetime.
4. Steady-state hot requests check DO RAM in under 1 ms with zero D1 reads. Any
   DO crash, eviction, or deploy clears RAM and forces a fresh D1 registration.

### 2. D1 write-guard triggers

Install SQLite `BEFORE INSERT`, `BEFORE UPDATE`, and `BEFORE DELETE` triggers
on every protected D1 table. Each trigger checks for any **unexpired** matching
row in the watch table against D1's clock and runs
`RAISE(ABORT, 'watch.active')`.

Because D1 enforces the guard, no application route or script can mutate
protected state while a Durable Object holds an active RAM lease.

### 3. Pause, synchronously invalidate, delete acknowledged tickets, retry

When a writer updates a protected table and catches `watch.active`:

1. Insert a short pause row for the affected scope. Pause blocks new watches
   while watching DOs fall back to live D1 reads.
2. Read the active watch rows for that scope and call
   `targetDO.invalidateWatch(ticket)` over RPC. Bound concurrency when fanning
   out across multiple DOs.
3. Inside the target Durable Object, run `invalidateWatch(ticket)` in the
   object's serialized turn queue. Finish in-flight admitted work, then clear
   the RAM lease matching `ticket`.
4. Delete **only** the watch rows whose `ticket` the target DO acknowledged.
   Retry the protected D1 mutation.

Under normal operation, the target DO clears RAM **before** D1 commits the
hold. That gives a `0 ms` revocation window alongside `0 ms` hot reads.

## Bounded TTL fallback (required for operational holds)

Use a bounded D1-clock TTL (such as 30 seconds) instead of an unbounded watch
when external tools, holds, or rollbacks must never stall:

- **Unreachable Durable Object:** Leave the unacknowledged ticket in place if
  `invalidateWatch()` fails. Retry or report a `pending` hold until D1's clock
  passes the watch expiry (`<= 30 s`).
- **External CLI writes (`wrangler d1 execute`):** An operator script cannot
  call Worker RPCs. With unexpired-only triggers, waiting out the short TTL
  lets the script commit without disabling triggers.
- **Worker rollback:** Rolling back to an older Worker version clears old watch
  rows within the TTL. You need no hard rollback fence.

Use an unbounded watch only when a `503` retry error on invalidation failure is
acceptable and no external CLI writes touch watched tables.

## Primary sources

- [Control and data plane architectural pattern for Durable Objects](https://developers.cloudflare.com/reference-architecture/diagrams/storage/durable-object-control-data-plane-pattern/)
- [Durable Objects Architecture guidance](https://developers.cloudflare.com/durable-objects/best-practices/architecture-guidance/)
- [D1 Read Replication](https://developers.cloudflare.com/d1/best-practices/read-replication/)
