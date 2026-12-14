# Resource Lease Service — Adversarial Design Corrections

**Revision:** 0.6-design-correction  
**Status:** Normative design contract only. NOT implementation-approved.  
**Scope:** Exact GitHub organisation Konam-Automation-Platform.

This document controls wherever earlier drafts are weaker or ambiguous. It specifies design corrections for AR-01 through AR-14; it does not claim they are implemented or proven. The existing SQL migration is a non-deployable structural sketch.

## 1. Safety model and guarantees

PostgreSQL can serialize only mutations that pass through the trusted database/gateway boundary. A database commit cannot be atomic with a GitHub, Render, Supabase or other provider request. **No general exactly-once external-effect guarantee is made.** Exactly-once may be claimed only for a specific provider operation if that provider documents an adequate idempotency or conditional-write primitive, the adapter uses it correctly, and provider-side evidence confirms the outcome. Otherwise the safe contract is one unresolved attempt followed by reconciliation/quarantine on ambiguity. Availability may be sacrificed indefinitely.

A fencing token is a database coordination token. A provider that does not validate it cannot reject a stale request because PostgreSQL advanced the token. Non-negotiable rules: no automatic takeover/replay/release/successor because a timer expired; no worker has alternate provider-write credentials; all provider writes pass through one credential-holding per-resource serialized gateway; unresolved or ambiguous operations block the resource; untrusted or contradictory evidence fails closed. Adapter compromise, database-owner compromise or out-of-band credentials invalidate the guarantee.

## 2. External dispatch protocol (AR-01, AR-04)

Each attempt has immutable operation_id, canonical resource_key, immutable server-resolved provider target, lease_id, fencing_token, unique claim_id, unique attempt_id, monotonic per-resource dispatch_generation, adapter identity/version, provider capability profile and timestamps for claim, send-intent, response and reconciliation.

Claim expiry is an observability/reconciliation threshold only. It never invalidates a process at the provider network boundary and never authorises another attempt. The operation states are:

| State | Meaning | Allowed next states |
|---|---|---|
| QUEUED | Durable request committed; no send-intent | DISPATCHING, CANCELLED |
| DISPATCHING | Unique claim assigned; outcome pending | SUCCEEDED, FAILED, UNKNOWN |
| UNKNOWN | Send may have occurred; outcome unproven | SUCCEEDED/FAILED only after trusted reconciliation, or remain UNKNOWN |
| SUCCEEDED | Provider postcondition independently verified | Terminal |
| FAILED | Authoritative evidence proves definitive non-success | Terminal |
| CANCELLED | Cancelled before send-intent or provider cancellation confirmed | Terminal |

Dispatch sequence: (1) short DB transaction locks guard, lease, operation and idempotency ledger in the global order; verifies exact pointers, state, claim/generation, stop and approval; records unique claim and commits. (2) Adapter resolves immutable target from trusted registries; never accepts arbitrary worker URLs, repo names, project IDs or provider methods. (3) Immediately before send, adapter revalidates exact claim/generation, lease/token, stop, approval and target, then commits durable send-intent. (4) A durable single-owner queue/partition serializes requests per resource across replicas; a process-local mutex is insufficient. (5) Adapter sends once and records provider request ID, provider idempotency key if supported, response class and bounded evidence.

If the process pauses after final validation, the claim expires, or the response is lost, it cannot prove the request did not reach the provider. The attempt becomes UNKNOWN. A resumed stale process must revalidate and be denied if its claim/generation is no longer current; this cannot revoke a request already sent or eliminate the final check-to-network race. Never resend because a claim expired. Reconcile provider state; if outcome is inconclusive, quarantine indefinitely.

Provider capability profiles must be operation-specific and record documented idempotency support, key scope/retention/duplicate semantics, conditional-write support, authoritative outcome lookup, postcondition verification, cancellation and retry rules. Unknown capability is unsupported. Generic HTTP mutation retries are prohibited. Provider-specific retry is allowed only after proof the prior attempt was not applied, or under a documented idempotency primitive. Do not generalise one provider's capability to another.

## 3. Canonical idempotency protocol (AR-02, AR-07)

Use one authoritative idempotency_ledger for every mutating endpoint. Remove duplicate authoritative key ownership from operation rows. Unique key: authenticated principal + endpoint scope + idempotency key. Store fingerprint and algorithm version, RESERVED/COMPLETED/REJECTED state, one resulting lease/operation reference, durable response or protected response reference, and retention metadata.

Protocol: authenticate and validate; begin transaction; reserve the idempotency key under its unique constraint **before** locking any resource guard; on conflict read the committed winner in a new statement under READ COMMITTED (or bounded retry after serialization abort under SERIALIZABLE); compare fingerprints; changed fingerprint returns deterministic conflict with no mutation; same fingerprint COMPLETED replays the exact response; same fingerprint RESERVED returns bounded in-progress/re-read behavior and never starts another mutation. Winner performs guard/lease/operation changes, event, result reference and response update in the same transaction. Rollback removes reservation too. No network call occurs in this transaction. Cross-resource duplicates share the same reservation, so the loser must not touch its own resource. Define retention/tombstones so a key cannot become reusable while any replay window remains; permanent compact tombstones are preferred for high-risk operations.

## 4. Commit-time relational invariants (AR-03, AR-06)

Enforce both directions at commit using deferred constraint triggers or an equivalent fully guarded stored-procedure boundary plus constraints. Runtime roles have no direct DML.

Guard/lease parity: FREE means no current lease, dispatch pointer or nonterminal lease. HELD means exactly one current lease matching resource, lease ID and fencing token, with lease status CLAIMED/RENEWED. RECONCILIATION_REQUIRED retains exact ownership/history and blocks acquisition/dispatch. QUARANTINED remains blocked except a distinct approved reconciliation transition. A released/terminal lease cannot be current in HELD.

Operation/pointer parity: every QUEUED, DISPATCHING or UNKNOWN operation has exactly one matching guard pointer; every non-null pointer targets exactly one unresolved operation. Operation/resource/lease/token tuple must match both ways and the lease must be current. Terminal transition and pointer clear are atomic. At most one unresolved operation exists per resource. FKs alone validate an existing pointer; they do not prove a required pointer exists.

## 5. Claim consistency and guarded transitions (AR-04, AR-05)

QUEUED has no active claim/send-intent. DISPATCHING has exactly one claim, attempt and generation bound to current operation/lease/token and immutable claim history. UNKNOWN cannot use its old claim to send again; send-intent and attempt history remain immutable. Terminal states have no active claim but retain history. Claim and attempt IDs are unique; generation is monotonic and cannot reset on guard deletion. Expiry only triggers reconciliation.

Only role-specific stored functions may change state. Runtime roles have no direct UPDATE/DELETE on guards, leases, operations, idempotency or events. Each function validates trusted actor, current state, exact tuple, approval/stop, evidence and writes event atomically.

| Entity | From | To | Authority / condition |
|---|---|---|---|
| Guard | FREE | HELD | Acquire; lease inserted and counter incremented |
| Guard | HELD | RECONCILIATION_REQUIRED | Expiry/revocation/worker uncertainty; retain ownership |
| Guard | HELD | QUARANTINED | Security conflict or ambiguous external outcome |
| Guard | RECONCILIATION_REQUIRED | HELD | Approved evidence proves same lease remains safe |
| Guard | RECONCILIATION_REQUIRED/QUARANTINED | FREE | Approved reconciliation proves no live worker/effect; clear exact pointers; next acquire increments token |
| Guard | QUARANTINED | RECONCILIATION_REQUIRED | Approved evidence collection only; remains blocked |
| Lease | CLAIMED | RENEWED | Exact owner/token, before expiry |
| Lease | CLAIMED/RENEWED | RELEASED | No unresolved operation; verified postconditions |
| Lease | CLAIMED/RENEWED | RECONCILIATION_REQUIRED | Expiry or uncertainty |
| Lease | nonterminal | REVOKED/QUARANTINED | Authorised revocation or security/ambiguity escalation |
| Lease | RECONCILIATION_REQUIRED | RELEASED | Approved reconciliation; no unresolved side effect |
| Operation | QUEUED | DISPATCHING | Dispatcher claim; exact tuple and policy gates |
| Operation | QUEUED | CANCELLED | Before send-intent |
| Operation | DISPATCHING | SUCCEEDED/FAILED | Authoritative provider success/definitive failure evidence |
| Operation | DISPATCHING | UNKNOWN | Timeout, crash, stale claim or ambiguity |
| Operation | UNKNOWN | SUCCEEDED/FAILED | Trusted reconciliation proves outcome |
| Operation | UNKNOWN | UNKNOWN | Evidence inconclusive; remain quarantined |

All unlisted transitions are forbidden, including RELEASED→CLAIMED, EXPIRED→RENEWED, UNKNOWN→QUEUED/DISPATCHING, and terminal→nonterminal. A new lease is a new row and a new token, never resurrection.

## 6. Identity, evidence and reconciliation (AR-08 to AR-10)

API authenticates workload using trusted issuer, audience, signature, expiry and subject mapping. Database access is restricted to trusted API/adapter services with distinct principals where feasible. Workers cannot connect directly or choose identity through custom session variables. Caller principal/org/repository/project/task/actor/approval fields are assertions only. Resolve scope and immutable provider target from server-side registries; recheck approval and global stop at every mutation boundary. DB owner/superuser and infrastructure administrators are explicit break-glass trust boundaries with separate audit.

Evidence records include source system, immutable source ID, fetch time, digest, collector identity, correlation ID, schema version and verification result. Fetch server-to-server from allowlisted sources; caller URLs/screenshots are not authoritative. Evidence collection and approval are separate roles. Reconciler cannot self-approve or invent evidence. Quarantine release requires independent evidence and owner decision where governance requires it; inconclusive evidence stays quarantined. Event schemas constrain actor/evidence/state combinations; events are inserted only by transition functions and exported to separately protected audit storage.

## 7. Resource identity, time, counters and data (AR-11 to AR-14)

Provider-specific parsers derive canonical resource keys from trusted registry IDs. Reject noncanonical aliases, URL encodings, case variants and ambiguous names; do not silently canonicalize free text. Store lock key separately from immutable provider target.

Use PostgreSQL time only. Define expired as clock_timestamp() >= expires_at at the guarded decision point. Ignore client timestamps; cap TTL server-side; renew only unexpired current ownership. Long DB stalls fail closed and trigger reconciliation. No clock-skew assumption authorises takeover.

Runtime guard deletion is forbidden. Resource identity tombstones and fencing counters persist for the resource lifetime. Archival/recreation must retain the prior generation registry; counter reset is prohibited.

Use per-operation allowlisted payload schemas and bounded depth/strings/arrays. Reject secrets and credentials. Encrypt sensitive evidence, redact logs/traces, store large provider responses as access-controlled references, and define retention, access, deletion and backup policy before implementation.

## 8. Required gates and disposition

Before implementation: replace the structural SQL sketch with a separately reviewed schema/functions/roles design; produce provider capability profiles; specify global lock order including idempotency; design deferred invariants and negative cases; prove transition/privilege matrix and identity propagation; define evidence provenance and independent reconciliation; then pass isolated PostgreSQL, concurrency, failure-injection, provider-mock and bypass/security tests. Obtain separate owner approval for provider, cost, implementation, credentials and activation.

AR-01 through AR-14 are **DESIGN-SPECIFIED, NOT IMPLEMENTED, NOT TESTED**. No SQL/runtime implementation, provider provisioning, workflow execution, deployment, merge or autonomous activation is authorised. The global autonomous execution stop remains ACTIVE.

## 11. Additional stale-sender barrier and lock-order clarification

A database claim check immediately before network I/O is not a hard fence. A process can pause after that check, and an already-submitted network request can be delayed. Therefore reconciliation must not release a quarantined resource merely because a dispatcher heartbeat stopped or a process is presumed dead.

Before any successor can be considered, the reconciliation protocol must establish a sender barrier:
1. Identify every adapter process, execution, credential and network session that could send the attempt.
2. Terminate or isolate the old adapter execution using an independently controlled execution boundary; revoke its short-lived provider credential/session where the provider supports revocation.
3. Drain or account for all in-flight network requests at the controlled egress boundary. A local process exit alone does not prove a request already handed to the network cannot arrive.
4. Query authoritative provider state using operation/request correlation and verify the postcondition or prove non-application.
5. If the provider cannot prove outcome and the sender/network path cannot prove that no old request can still arrive, keep the resource quarantined indefinitely. Do not create a successor merely because the old worker is unreachable.

Where a provider offers neither adequate idempotency/conditional writes nor authoritative outcome lookup, safe automatic recovery may be impossible. This is an explicit availability limitation, not a reason to weaken the invariant.

**Canonical lock order clarification:** idempotency reservation occurs before any resource guard lock. The normative order is: (1) idempotency ledger key reservation/row, (2) resource guard rows in sorted canonical-key order, (3) lease rows, (4) operation/dispatch-attempt rows, (5) event/result inserts. Every function must follow this order. The earlier guard-first ordering in legacy draft text is superseded. No network I/O or external wait occurs while any DB lock is held.
