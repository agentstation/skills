# Trigger-Guarded RAM Lease (D1 + Durable Objects)

Use this pattern when a Durable Object must enforce external D1 permissions,
roles, or security holds on a hot path. It removes per-request D1 reads without
introducing a stale TTL cache.

Do **not** use this pattern when a simpler pattern fits:

- Query D1 directly (or via D1 Read Replication) for cold admin lookups,
  cross-entity searches, or low-frequency writes.
- Use a bounded pull lease for quotas, billing grants, or soft limits where
  short bounded exposure is acceptable.
- Push versioned snapshots to KV or R2 for read-heavy routing or static
  configuration that tolerates eventual consistency.

## Why naive approaches fail

| Approach | Failure mode |
|---|---|
| Read D1 on every request | Adds tens of milliseconds to every hot operation and saturates D1's single-threaded SQL budget under busy traffic. |
| Plain RAM TTL cache in the DO | Leaves revoked or suspended actors active for the full TTL window. |
| Best-effort push invalidation in app code | Any new route, migration, or raw SQL script that forgets to call `invalidate()` silently serves stale authority. |

## Runtime model (no extra Worker, no alarms, no crons)

The pattern runs inside your existing Worker and D1 database using five small
components and **zero background timers**:

| Component | Location | Responsibility |
|---|---|---|
| **RAM lease** | Target Durable Object JS memory | Holds `{ ticket, decision, ramExpiresAt }` in RAM only. Never persisted to DO SQLite or KV, so crashes, deploys, and evictions clear it automatically. |
| **`watch` table** | D1 primary | Tracks active watching DOs with `(do_id, scope, ticket)` plus `expires_at_ms` when using bounded TTLs. |
| **`pause` table** | D1 primary | Short-lived `(scope, token, until_s)` rows that prevent busy DOs from re-registering during an active revocation sweep. |
| **`BEFORE` triggers** | D1 primary (all guarded tables) | Atomic database guard that runs `RAISE(ABORT, 'watch.active')` whenever a mutation targets a scope with an active watch. |
| **Writer wrapper** | Same Worker request mutating D1 | A `try / catch` wrapper around `d1.batch(...)` that catches `watch.active`, uses the Worker's DO binding to call `invalidateWatch(ticket)` over RPC, deletes acknowledged tickets, and retries the write. |

No DO `alarm()`, `setTimeout()`, or cron job cleans up leases or pauses:

- The target DO checks `Date.now() < this.lease.ramExpiresAt` lazily when the
  next request arrives. Idle objects hibernate without waking.
- D1 triggers check `expires_at_ms > current_d1_ms` inline, and watch inserts
  check `until_s > unixepoch()` inline. Expired rows stop matching on their own
  and are overwritten or swept lazily on subsequent writes.

## Choose the right variation

Pick one option on each axis to match your operational requirements:

| Axis | Option A | Option B |
|---|---|---|
| **Expiry policy** | **Bounded D1-clock TTL** (for example, `30 s` D1 / `28 s` RAM after a `2 s` margin). Required when operational holds, external CLI scripts (`wrangler d1 execute`), or Worker rollbacks must never deadlock on an unreachable DO. | **Unbounded watch** (no `expires_at_ms`). Use only when a `503` retry error on invalidation failure is acceptable and no external CLI writes touch guarded tables. |
| **Invalidation fan-out** | **Direct inline RPC** inside the writer's `catch` block. Best when one D1 mutation affects one DO (for example, a per-user hold) or a tiny fixed set. | **Per-scope coordinator DO** (still in the same Worker). Use when one mutation can invalidate dozens or hundreds of child DOs (for example, a workspace role change): serializes concurrent edits, paginates bounded batches (such as 32 rows/page, 6 concurrent RPCs), and caps total pages. |
| **Scope granularity** | **Entity-scoped** (`do_id` 1:1 with the guarded row). | **Parent-scoped** (indexed on `(parent_id, do_id)` so one parent hold or role edit finds all watching child DOs). |

## Protocol and non-negotiable invariants

### 1. Cold wake: register-before-read

1. Capture `claimStartedAtMs = Date.now()` before any D1 RPC, and mint a fresh
   UUID `ticket`.
2. Execute the conditional watch upsert **before** reading authority. Prefer one
   atomic `d1.batch([claimWatch, readAuthority])` on **D1 primary** so cold wake
   takes one round trip:
   - Guard the insert with `NOT EXISTS (SELECT 1 FROM pause WHERE scope = ? AND until_s > unixepoch())`.
   - On conflict for `do_id`, update only when `watch.ticket = previous_ticket`
     (or `watch.expires_at_ms <= d1_now_ms` in bounded-TTL mode). This stops a
     restart from overwriting another live turn's watch.
   - In bounded-TTL mode, compute `expires_at_ms` using **D1's own SQLite clock**
     inside the `INSERT` statement (for example,
     `CAST(unixepoch('subsec') * 1000 AS INTEGER) + 30000`) and return
     `remaining_ms` to the DO.
3. Never read cold-wake authority from a D1 Read Replica (`first-unconstrained`).
   Caching a stale replica read behind a fresh watch defeats the guard.
4. **Prevent the `await` TOCTOU race:** Durable Objects interleave requests
   across `await` boundaries unless serialized. Serialize cold wake and
   `invalidateWatch(ticket)` on one turn queue, or verify an in-flight epoch
   and ticket before saving to RAM.
5. **Store positive (`ALLOW`) decisions only:**
   - Clamp local RAM expiry to
     `claimStartedAtMs + min(ttl_ms, remaining_ms) - clock_margin_ms`
     (for example, `30_000 ms` minus `2_000 ms` = `28_000 ms`). Anchoring to
     the pre-RPC clock guarantees RAM expires before D1 stops guarding the watch.
   - If the D1 read returns **`DENY`**, immediately release the watch row
     (`DELETE FROM watch WHERE do_id = ? AND ticket = ?`) so denied callers do
     not leave phantom guards blocking writers.
6. Release the watch row voluntarily (ticket-checked) on clean idle or last
   WebSocket disconnect.

### 2. Warm hot path (`< 1 ms`, 0 D1 reads)

Verify `this.lease` exists, matches the current scope, and has not passed
`ramExpiresAt`. Never copy `this.lease` to DO SQLite or KV.

### 3. D1 write-guard triggers (SQLite traps)

Install `BEFORE INSERT`, `BEFORE UPDATE`, and `BEFORE DELETE` triggers on every
protected D1 table. Each trigger checks for any matching active watch (adding
`AND expires_at_ms > CAST(unixepoch('subsec') * 1000 AS INTEGER)` in
bounded-TTL mode) and runs `SELECT RAISE(ABORT, 'watch.active')`.

Handle two SQLite trigger subtleties:

- **`INSERT OR REPLACE` bypasses `DELETE` triggers:** SQLite can overwrite an
  existing conflicting row during `INSERT` without firing `BEFORE DELETE`. On
  `BEFORE INSERT`, check watches for `NEW`'s scope **and** for the existing
  row's scope on any unique-key conflict.
- **Scope-moving updates:** On `BEFORE UPDATE`, check watches for both `OLD`
  and `NEW` scopes. Moving a row out of a watched scope cannot bypass the guard.

### 4. Writer abort handling (pause, invalidate, delete by ticket, retry)

When a guarded D1 write fails:

1. **Retry only confirmed trigger aborts (`watch.active`):** Only a trigger
   abort proves SQLite rolled back the entire batch. Never blindly replay a
   mutation on a network timeout or unknown error that may have already
   committed.
2. **Insert a per-writer `pause` row:** Write `(scope, unique_token, until_s)`
   so concurrent writers each own their own pause. Delete **only your own
   `token`** in `finally`, and swallow cleanup errors so a committed mutation
   never turns into a caller retry.
3. **Synchronously invalidate watching DOs:** Read active `(do_id, ticket)`
   rows and call `targetDO.invalidateWatch(ticket)` over RPC. Use inline calls
   for small scopes or a coordinator DO for large fan-out.
   If the writing DO owns a matched watch row, release it locally instead of
   calling RPC on itself. This prevents self-deadlock.
4. **Drain and wipe inside the target DO:** Run `invalidateWatch(ticket)` on
   the DO's serialized turn queue. Finish in-flight admitted work, ignore
   mismatched tickets (`this.registration?.ticket !== ticket`), and clear RAM.
   Set a short re-registration backoff (for example, `retryAt = Date.now() + 2_000`)
   so busy traffic falls back to direct D1 reads without thrashing.
5. **Delete only acknowledged tickets:** Execute
   `DELETE FROM watch WHERE ... AND ticket IN (...)` strictly for tickets the
   target DO acknowledged. A delayed reply can never erase a newer registration.
6. **Retry the protected D1 mutation.** Under normal operation, every watching
   DO clears RAM **before** D1 commits the hold (`0 ms` revocation window).

## Bounded TTL fallback and rolling deploys

When using bounded D1-clock TTLs:

- **Unreachable Durable Object:** Leave the unacknowledged ticket in place if
  `invalidateWatch()` fails. Retry or report a `pending` hold until D1's clock
  passes `expires_at_ms` (`<= 30 s`).
- **External CLI writes (`wrangler d1 execute`):** Operator scripts have no DO
  binding. Waiting out the short TTL lets the script commit without disabling
  triggers.
- **Worker rollback:** Rolling back to an older Worker version clears existing
  watch rows within the TTL. You need no hard rollback fence.
- **Rolling deploy before migration:** Catch `no such table` during cold wake.
  Fall back to direct D1 reads until the watch migration applies.

## Verification checklist

Before shipping a trigger-guarded lease, prove each invariant with tests:

- [ ] Cold wake registers the watch before reading D1 primary. Warm requests
      issue zero D1 queries.
- [ ] A `DENY` result on cold wake deletes its own watch row immediately.
- [ ] Every table queried by the read path has `BEFORE INSERT`,
      `BEFORE UPDATE` (`OLD` and `NEW` scopes), and `BEFORE DELETE` triggers,
      and `INSERT OR REPLACE` aborts while an active watch exists.
- [ ] An `invalidateWatch(T1)` arriving while cold wake's D1 `SELECT` is in
      flight cannot leave a revoked `ALLOW` cached in RAM.
- [ ] A delayed `invalidateWatch(oldTicket)` cannot clear a newer `newTicket`
      in DO RAM or delete it from D1.
- [ ] A watching DO writing to a guarded table releases its own watch locally
      without self-RPC deadlock.
- [ ] The writer wrapper surfaces non-trigger D1 errors directly and never
      replays them.
- [ ] In bounded-TTL mode, an unreachable DO or raw SQL write unblocks once
      D1's clock passes `expires_at_ms`. Local RAM always expires strictly
      before D1's watch expiry (`clock_margin_ms`).

## Primary sources

- [Control and data plane architectural pattern for Durable Objects](https://developers.cloudflare.com/reference-architecture/diagrams/storage/durable-object-control-data-plane-pattern/)
- [Durable Objects Architecture guidance](https://developers.cloudflare.com/durable-objects/best-practices/architecture-guidance/)
- [D1 Read Replication](https://developers.cloudflare.com/d1/best-practices/read-replication/)
- [SQLite `CREATE TRIGGER` and conflict handling](https://www.sqlite.org/lang_createtrigger.html)
