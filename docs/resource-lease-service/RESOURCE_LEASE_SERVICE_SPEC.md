# Resource Lease Service — Technical Specification

**Status:** Proposed; not implementation-approved  
**Version:** 0.3-review  
**Scope:** Exact GitHub organisation `Konam-Automation-Platform`

## Outcome

Provide one authoritative coordination service that prevents conflicting workers from concurrently mutating the same protected resource, rejects stale workers at the controlled mutation boundary, records durable operation evidence, and supports safe recovery after crashes, timeouts and provider outages. A lease is a coordination primitive; it never grants project permission or overrides governance.

## Architecture

Approved agents/workers call the Lease API. It validates trusted workload identity, task context, exact organisation/repository scope, project permission, owner approvals and global stop. A mutation gateway records protected operations in a durable outbox, serialises them by resource and delegates to restricted provider adapters. PostgreSQL is authoritative for guards, leases, fencing counters, idempotency, operation state and event history. Activepieces Tables are audit/visibility mirrors only, never locks.

Ordinary agents/workers must not hold alternate provider-write credentials. All automated writes must use the gateway; bypass paths invalidate the safety model.

## Resource identity and scope

Use canonical stable keys with provider and scope, e.g. `github:Konam-Automation-Platform/konamcad:branch:feature-x`, `github:Konam-Automation-Platform/konamcad:pull-request:123`, `render:service:<id>:deploy`, `supabase:project:<id>:migration`. Never accept arbitrary provider URLs as identity. Resolve references through trusted registries. Enforce exact organisation equality; no personal or external fallback. Lock the smallest safe scope. Multi-resource operations lock guard rows in lexical resource-key order.

## State model

Guard: `FREE`, `HELD`, `RECONCILIATION_REQUIRED`, `QUARANTINED`. Lease: `CLAIMED`, `RENEWED`, `RELEASED`, `EXPIRED`, `RECONCILIATION_REQUIRED`, `REVOKED`, `QUARANTINED`. Operation: `QUEUED`, `DISPATCHING`, `SUCCEEDED`, `FAILED`, `UNKNOWN`, `CANCELLED`.

Expiry never means automatic reassignment. It moves the guard to reconciliation. An `UNKNOWN` provider outcome blocks successors until authoritative state is reconciled.

## Database and transaction invariants

1. One guard row serialises each canonical resource key; acquire locks it with `SELECT ... FOR UPDATE`.
2. Composite FK binds current lease to the same resource and fencing counter.
3. Each operation is bound to exact `(lease_id, resource_key, fencing_token)`.
4. Guard dispatch pointer is bound to same resource, current lease and fencing token.
5. Partial unique indexes permit at most one nonterminal lease and one unresolved operation per resource.
6. Fencing counter increments monotonically under guard-row lock.
7. Lease, guard, idempotency result and event insertion commit atomically.
8. Heartbeat/renew/release compare authenticated principal, lease ID, resource and token against both lease and guard.
9. Database clock is authoritative for expiry.
10. Outbox commit precedes dispatch; dispatcher claim, operation transition and guard pointer update are atomic.
11. Timeout after dispatch is `UNKNOWN`; claim expiry alone never permits replay.
12. Event FKs bind event to exact lease/resource/token and, when present, operation/lease/token tuple.
13. Event mutation triggers are defence in depth. Runtime roles must lack UPDATE/DELETE/TRUNCATE, must not own the table and must write only through reviewed functions. DB owner/superuser remains privileged.
14. Idempotency scope is authenticated principal + endpoint + key; SHA-256 request fingerprint mismatch is conflict.
15. Principal derives from validated workload credential, never caller-supplied owner metadata.
16. All code paths use lock order: guard rows lexical, lease rows, operation rows, idempotency rows, event inserts.

**Implementation gap:** schema/indexes do not alone prove every unresolved operation is exactly the guard dispatch pointer or enforce all legal transitions. Reviewed transaction functions and deferred consistency enforcement are mandatory.

## Lifecycle

**Acquire:** authenticate; validate exact org/repo allowlist, task/project, permission, global stop and current approval; lock guard; reject non-FREE/unresolved state; increment token; create lease; update guard; write event/idempotency result; commit.

**Heartbeat/renew:** require exact current ownership proof. Heartbeat updates liveness only. Renew requires unexpired current lease and bounded TTL. Neither revives expired/superseded ownership.

**Release:** reject while operation is QUEUED, DISPATCHING or UNKNOWN. Verify provider postconditions; release lease, clear guard and append event atomically.

**Expiry/reconciliation:** expiry marks lease and guard reconciliation-required; it never clears guard. A separately authorised reconciler resolves worker and provider evidence. Missing/conflicting evidence means quarantine.

## Fencing and provider boundary

GitHub, Render and Supabase do not natively enforce Konam fencing tokens. PostgreSQL cannot atomically commit external provider effects. A provider request may succeed while its response is lost. Credentials therefore stay inside restricted adapters; all writes use gateway; guard remains held in flight; uncertainty becomes UNKNOWN; no successor may overtake; provider postconditions are independently verified. If idempotency/outcome lookup cannot prove the result, quarantine rather than retry/take over. This trades availability for safety and cannot protect against gateway compromise or credential bypass.

Protected merges/releases retain separate owner approvals. Hosted migrations require explicit target project, migration digest, owner approval and restricted DB identity.

## API and policy

The OpenAPI draft defines ten operations: acquire/heartbeat/renew/release/get lease; get resource using `GET /v1/resources?resource_key=...`; submit/get operation; restricted provider verification; restricted reconciliation. Every state-changing POST requires `Idempotency-Key`. Approval references are lookup hints only; server resolves current scope/status/expiry. Evidence references are resolved server-side; caller assertions are not evidence.

Every mutation requires global stop inactive, exact org/repo allowlist, authenticated scoped identity, eligible task/project, current approval where required, current lease/token, permitted operation and healthy restricted adapter. Lease never overrides another gate.

## Defaults and readiness

Proposed only: 300-second TTL, 60-second heartbeat, 900-second renewal cap, 256 KiB payload, retain nonterminal idempotency indefinitely and terminal at least 72 hours. No automatic takeover; retry only safe database serialization failures.

Before implementation: independent SQL/API/security review and owner provider/cost decision. Before prototype: separate approval for isolated resources; synthetic data; no provider write credentials; global stop stays active. Before activation: full platform readiness and explicit owner authorisation.

This document authorises no database creation/migration, implementation, provider credentials, paid service, workflow execution, deployment, release or production use.


## Adversarial design correction — revision 0.6

The normative safety contract is [DESIGN_CORRECTIONS.md](DESIGN_CORRECTIONS.md) and controls wherever earlier wording is less precise. The service does not promise general exactly-once external effects. Claim expiry cannot authorise retry, release or successor dispatch; ambiguous send outcomes remain UNKNOWN/quarantined until trusted provider reconciliation. Dispatch claims bind unique claim/attempt IDs and monotonic per-resource generation to the exact operation/resource/lease/token; durable send-intent precedes network I/O. One canonical idempotency ledger reserves principal/endpoint/key before resource locks. Deferred commit-time checks enforce both directions of guard/lease and unresolved-operation/pointer parity. Trusted identity, independent reconciliation evidence/approval, canonical resource identity, precise expiry, persistent fencing history and bounded/redacted evidence are mandatory. Existing SQL is a structural sketch only and must not be applied. AR-01 through AR-14 remain design-specified but unimplemented and untested.
