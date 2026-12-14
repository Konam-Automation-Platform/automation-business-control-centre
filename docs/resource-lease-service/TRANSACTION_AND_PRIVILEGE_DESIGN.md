# Resource Lease Service — Transaction and Privilege Design

**Status:** Design-only proposal. No database, roles, functions, credentials, or runtime have been created. This document does not authorise implementation or activation.

## 1. Security boundary and invariants

PostgreSQL is the sole authority for lease ownership, fencing counters, idempotency records, dispatch claims, and the event ledger. Activepieces Tables remain non-authoritative audit/visibility mirrors.

The service must preserve these invariants:

1. At most one current lease owns a resource guard.
2. A lease is current only when the guard's lease ID, resource key, and fencing counter exactly match the lease row.
3. Fencing counters increase monotonically for each resource and are never reset by release, expiry, or reconciliation.
4. Expiry is a signal to reconcile, not permission to transfer ownership.
5. Every state transition, guard-pointer change, idempotency result, and corresponding event is committed in one database transaction.
6. An unresolved provider operation blocks a new operation and resource handover.
7. Workers never receive provider credentials and cannot write protected provider resources directly.
8. Any missing, stale, contradictory, or unavailable evidence fails closed.
9. All mutation paths enforce the global emergency stop, project/repository allowlist, and current owner-approved scope at the mutation boundary.
10. Database owner and infrastructure administrators remain privileged trust boundaries; SQL controls cannot protect against a malicious superuser.

## 2. Transaction protocol

All procedures below are conceptual contracts. Their SQL implementation must use parameterised statements, bounded lock waits, explicit isolation/locking, fixed search paths, and transaction-local identity context established by trusted middleware. Caller-supplied identity fields are never authoritative.

### 2.1 Acquire

Within one transaction:

1. Authenticate the workload outside the database and derive its immutable principal.
2. Lock the resource guard row with `SELECT ... FOR UPDATE`; create the guard row safely if absent, handling concurrent creation through its primary key.
3. Verify the resource is allowlisted and the global stop and project approval permit the requested operation.
4. Require guard state FREE, no current lease, no dispatch pointer, and no unresolved operation or reconciliation case.
5. Increment the per-resource fencing counter without permitting overflow; fail closed at the numeric limit.
6. Insert the lease with the new fencing token and bounded expiry.
7. Set the guard to HELD and point it to the exact lease/resource/token tuple.
8. Insert the append-only event and idempotency result.
9. Commit. Return the lease only after commit succeeds.

A unique constraint and the guard-row lock are both required. A unique index alone is not a substitute for transaction ordering or correct recovery.

### 2.2 Renew / heartbeat

Lock the guard and lease in the documented global lock order. Require exact equality of resource key, lease ID, authenticated principal, and fencing token; require the lease to be current, in an allowed state, and not past its permitted renewal window. Do not renew a revoked, quarantined, or reconciliation-required lease. Update expiry/heartbeat and append the event atomically. A stale worker must receive a conflict and must not change the current guard.

### 2.3 Queue a protected operation

In one transaction, lock the guard and current lease; verify the exact lease/token/principal tuple, active approval, emergency stop, resource allowlist, endpoint scope, payload limits, and idempotency fingerprint. Reject a duplicate idempotency key with a different fingerprint. Insert a QUEUED operation and its event, and set the guard's dispatch pointer to that exact operation/lease/resource/token tuple. Enforce one unresolved operation per resource. Commit before dispatch.

### 2.4 Claim and dispatch

A dispatcher uses a dedicated role and a short database transaction to lock the guard, operation, and lease in the global lock order. It must verify the guard pointer, current lease/token, operation status, approval, emergency stop, and dispatch-claim expiry. It then records a unique dispatch claim and DISPATCHING state, appending an event, and commits.

Only after commit may a narrowly scoped provider adapter make the external request. The adapter revalidates its short-lived authority and the operation's immutable target. The adapter must not accept arbitrary URLs, repositories, project IDs, or provider methods from a worker.

A database transaction cannot be atomic with an external provider API call. Therefore:
- use provider idempotency only where the provider documents and supports it;
- persist provider request identifiers and response evidence;
- never interpret a network timeout as provider failure;
- on ambiguous outcomes, transition to UNKNOWN and quarantine the resource;
- do not automatically retry an UNKNOWN operation or release its guard;
- reconcile against provider-side state before any retry, completion, or handover.

A lease fencing token protects only systems that validate it. Where a provider cannot validate fencing, the adapter must be the exclusive credential-holding mutation gateway and must serialize calls per resource. This reduces, but does not eliminate, risk from adapter compromise or out-of-band credentials.

### 2.5 Complete, fail, cancel

A completion transaction must verify the same operation ID, resource key, lease ID, fencing token, and dispatch claim. Persist bounded result evidence, transition the operation, clear the guard dispatch pointer only when it still references that exact operation, append the event, and update the idempotency response atomically.

A definitive provider rejection may become FAILED only when supported by authoritative provider evidence. Cancellation is allowed only before dispatch or after provider-side cancellation is confirmed. An ambiguous provider response becomes UNKNOWN, not FAILED.

### 2.6 Release, expiry, and reconciliation

Release locks the guard and lease and requires exact current ownership. It is permitted only when no dispatch pointer, unresolved operation, or reconciliation condition exists. The transaction marks the lease released, clears the guard pointer, sets FREE, and appends the event.

Expiry changes eligibility for reconciliation only. A reconciler must collect trusted worker-run, checkpoint, and provider-side evidence. If evidence is incomplete or contradictory, mark the guard QUARANTINED / RECONCILIATION_REQUIRED and escalate. Reassignment requires a distinct, audited reconciliation decision and a fresh acquisition that increments the fencing counter.

## 3. Lock ordering and isolation

Use one global lock order in every function to reduce deadlocks:

1. resource guard row;
2. lease row;
3. protected operation row;
4. idempotency record / event insertion.

For multi-resource work, acquire guard locks in lexicographically sorted resource-key order. Do not perform network calls, wait for user input, or call Activepieces while holding database locks. Use short transactions and bounded lock/statement timeouts. Retry only known serialization/deadlock aborts with bounded jitter and the same idempotency key; never retry an ambiguous provider side effect.

The initial implementation should use PostgreSQL READ COMMITTED with explicit row locks and constraints, or a reviewed SERIALIZABLE design. The implementation must document why the chosen isolation level is sufficient and include concurrent adversarial tests. Isolation level alone does not replace constraints and explicit locking.

## 4. Proposed database role matrix

| Role | Login | Allowed capabilities | Explicit prohibitions |
|---|---:|---|---|
| `lease_owner` | No | Own schema, tables, sequences, functions, policies; migration ownership | No application login; no provider credentials |
| `lease_migrator` | Controlled | Execute approved migrations under a separate deployment identity | No routine runtime use; no provider calls |
| `lease_api` | Yes, private service only | Execute approved acquire/renew/queue/release functions; read narrowly scoped own lease views | No direct table DML, DDL, event mutation, arbitrary SQL, provider secrets |
| `lease_dispatcher` | Yes, private service only | Execute claim/complete/fail functions; read only claimed operation payloads | No acquire/release authority, DDL, direct table DML, unrestricted provider credentials |
| `lease_reconciler` | Yes, isolated service only | Read reconciliation evidence; execute narrowly scoped quarantine/reconcile functions | No arbitrary guard edits, no routine provider writes, no event mutation |
| `lease_auditor` | Yes, read-only | SELECT approved views and integrity reports | No writes, function execution with side effects, or secret access |
| Provider adapter identity | Not a DB owner | Short-lived, operation-scoped access through dispatcher contract | No database ownership; no broad provider token; no worker-supplied target authority |
| Break-glass administrator | Controlled human access | Time-bound incident recovery with independent approval and audit | No routine use; no silent event alteration |

All runtime roles must be non-superuser, non-createdb, non-createrole, non-replication, and must not inherit owner or migration privileges. Revoke PUBLIC schema/table/function privileges explicitly. Default privileges must prevent future objects from becoming public. Runtime identities must not own tables or sequences.

## 5. Function and privilege hardening requirements

- Expose a narrow set of typed functions; revoke direct INSERT/UPDATE/DELETE/TRUNCATE on all protected tables from runtime roles.
- Use SECURITY DEFINER only where necessary, with a non-login owner, fixed `search_path` (prefer schema qualification and `pg_catalog`), safe argument validation, and no dynamic SQL built from caller input.
- Revoke EXECUTE from PUBLIC and grant each function only to its intended role.
- Do not let API roles set arbitrary session variables used as trusted identity. Identity context must be established by a trusted gateway or cryptographically verified mechanism.
- Separate provider adapter credentials from database credentials and worker execution environments.
- Use TLS, private networking, secret-manager storage, rotation, short credential lifetimes, and audited access.
- Protect backups, WAL, logs, traces, query parameters, and error messages from secret or payload leakage.
- Add event integrity checks and external/immutable audit export. Triggers are not protection against table owners or superusers.
- Define backup/restore, point-in-time recovery, credential revocation, key rotation, incident response, and break-glass procedures before production.

## 6. Required schema changes before implementation

The current proposed migration is a structural draft, not a deployable security boundary. Before any migration is approved, a separate reviewed migration and function package must:

1. Create roles and schema ownership with least privilege; revoke PUBLIC and default privileges.
2. Add guarded transition functions and enforce legal state transitions.
3. Enforce guard/current-lease and dispatch-pointer/unresolved-operation parity, including deferred constraint triggers or equivalent transactional checks.
4. Ensure every event is correctly bound to its lease, resource, operation, and fencing token; define which system events legitimately have no lease.
5. Prevent direct runtime mutation of all protected tables, including event ledger, guard rows, idempotency rows, and sequences.
6. Define retention, partitioning, backup, restore, and event export without weakening append-only semantics.
7. Validate identifier canonicalisation, exact organisation/repository scope, payload size/depth, and JSON schema at both API and database boundaries.
8. Define trusted identity propagation and prevent caller-controlled role/session spoofing.
9. Specify provider-specific idempotency and reconciliation semantics without assuming all providers offer equivalent guarantees.

## 7. Static design review findings

| Severity | Finding | Required resolution |
|---|---|---|
| Critical | Existing SQL has no runtime roles or grants | Add separately reviewed role/function migration; no direct runtime DML |
| Critical | Database fencing is not atomic with provider side effects | Exclusive adapter gateway, provider idempotency where available, UNKNOWN quarantine, bypass-path audit |
| High | Guard/operation pointer parity is not fully enforced by current DDL | Deferred consistency enforcement and transaction-function tests |
| High | Legal state transitions are not fully constrained | Central transition functions and transition matrix |
| High | Trustworthy principal establishment is not implemented | Authenticated gateway identity; reject caller metadata as authority |
| High | Global stop and owner approval are not yet wired into every mutation path | Fail-closed policy check at each mutation boundary |
| High | Current event triggers do not stop table owner/superuser tampering | Restricted ownership, runtime grants, external immutable audit |
| Medium | Provider idempotency guarantees vary | Provider capability matrix and adapter-specific tests |
| Medium | Retention/backup/restore and break-glass are unspecified | Operational controls and recovery exercises |

## 8. Acceptance gates

No implementation or provider provisioning should begin until:
- this design is independently reviewed;
- owner approves the selected database provider, cost ceiling, and deployment boundary;
- the global execution stop policy and exception process are explicitly preserved;
- SQL and functions pass PostgreSQL parser/execution tests in an isolated disposable environment;
- role tests prove every denied operation is denied;
- concurrency tests prove one current lease and monotonic fencing under contention;
- failure injection covers process death before/after provider call, network timeout, duplicate delivery, database outage, and reconciliation ambiguity;
- security review confirms workers cannot bypass the adapter and no alternate provider credentials exist;
- backup/restore, revocation, and audit integrity tests pass.

**Current result:** design specification only. No database or migration has been executed. No provider credentials, runtime services, or automation have been enabled.


## 9. Adversarial revision 0.6 — normative corrections

The detailed normative contract is in [DESIGN_CORRECTIONS.md](DESIGN_CORRECTIONS.md), which controls wherever this document conflicts. It specifies no general exactly-once external-effect guarantee; claim expiry never authorises replay/successor/release; immutable claim/attempt/generation and durable send-intent; UNKNOWN quarantine; one canonical idempotency ledger reserved before resource locking; bidirectional deferred guard/lease and operation/pointer parity; guarded transition matrix; trusted identity; independent evidence/approval; canonical resource keys; precise DB-clock expiry; permanent counter history; and payload/evidence controls. These are requirements only. The existing SQL sketch does not implement them and has not been executed or tested.


## 10. Superseding lock order and stale-sender recovery clarification

The earlier guard-first ordering in this draft is superseded by revision 0.6. The normative global order is: idempotency reservation first; resource guard rows in sorted canonical-key order; lease rows; operation/dispatch-attempt rows; then event/result inserts. Every mutation function must follow this order. The idempotency winner/loser protocol is defined in DESIGN_CORRECTIONS.md.

A stopped heartbeat or presumed-dead dispatcher is not proof that an already-submitted provider request cannot arrive. Quarantine release requires a controlled sender/egress barrier, revocation/termination where possible, drained or accounted-for in-flight requests, and authoritative provider outcome evidence. If these cannot be established, quarantine remains indefinitely. No database claim check alone can fence an external provider.
