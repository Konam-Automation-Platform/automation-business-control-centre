# Resource Lease Service — Adversarial Review

**Revision:** 0.5-adversarial-review  
**Disposition:** Further design required. NOT implementation-approved.  
**Scope:** Static review of the proposed migration, API specification, transaction/privilege design, and acceptance plan. No PostgreSQL parser, database, runtime, provider adapter, workflow, or external mutation was executed.

## Executive result

The architecture direction remains viable, but the current schema and transaction contracts are not yet sufficient to claim safe concurrency or crash recovery. The findings below are design-level blockers. They must be resolved in revised schema/function contracts and later proven in an isolated PostgreSQL environment.

## Critical findings

### AR-01 — External side effects cannot be fenced by a PostgreSQL token alone

**Evidence:** The design correctly acknowledges that GitHub, Render, and Supabase do not natively enforce Konam fencing tokens and that a provider call may succeed while its response is lost.

**Attack/failure sequence:** A dispatcher claims operation A and pauses. Its claim expires. A recovery process assumes the dispatcher is dead and authorises a successor or replay. The original process resumes and sends the old provider request. Database state may now describe a newer owner while the old external side effect still occurs.

**Required correction:**
- Claim expiry must never, by itself, authorise replay, a successor, or resource release.
- A dispatcher claim must have a unique claim ID and monotonic per-resource dispatch generation/epoch, bound to the operation, lease and fencing token.
- The adapter must validate the exact live claim immediately before sending and must accept only a server-resolved immutable provider target.
- The adapter must serialize calls per resource and persist a durable send-intent before network I/O.
- A process crash or timeout after send-intent but before authoritative outcome is UNKNOWN. Reconciliation must inspect provider state; if outcome cannot be proven, quarantine indefinitely.
- Provider idempotency may reduce duplicate effects only where documented and verified; it is not a universal guarantee.
- Document the irreducible check-to-network race: a process can pause after its final database check. The system must not claim absolute exactly-once execution unless the provider itself supplies an adequate idempotency/conditional-write primitive.

**Severity:** Critical. Availability must be sacrificed rather than permitting an unsafe replay.

### AR-02 — Concurrent idempotency replay protocol is incomplete

**Evidence:** The SQL has unique idempotency keys in both `protected_operations` and `lease_idempotency`, while the transaction design says duplicate requests replay the original result.

**Attack/failure sequence:** Two requests with the same principal/endpoint/key arrive simultaneously. They may lock different resource guards, then race to insert the idempotency record. One transaction can receive a uniqueness error. The design does not yet define a safe winner/loser protocol, visibility wait, fingerprint comparison, or retrieval of the committed original response. The separate idempotency table can also drift from the operation row unless all references are written and constrained together.

**Required correction:**
- Make one canonical idempotency ledger authoritative for every mutating endpoint.
- Reserve the key using a unique constraint before resource-specific mutation, in a defined transaction/lock order.
- Define how a concurrent loser waits/re-reads the committed winner under the chosen isolation level.
- Same fingerprint returns the original durable result; different fingerprint returns conflict; no second side effect.
- Ensure idempotency reservation, lease/operation mutation, response record and event are atomic.
- Define retention and key reuse explicitly; a key must not become reusable while an old request could still be replayed.
- Add cross-resource concurrent duplicate tests and crash/rollback tests.

**Severity:** Critical for duplicate prevention.

### AR-03 — Unresolved-operation / guard-pointer parity is not enforced by the current DDL

**Evidence:** The partial unique index limits unresolved operations per resource, and the guard FK validates a pointer when present. Neither guarantees that every QUEUED, DISPATCHING or UNKNOWN operation has a matching guard pointer, nor that a guard pointer refers to an operation in an allowed unresolved state.

**Failure sequence:** A transaction or privileged maintenance path inserts an unresolved operation without setting the guard pointer, or leaves a pointer after an operation becomes terminal. A later acquisition/dispatcher may observe inconsistent state unless every code path is perfect.

**Required correction:**
- Enforce parity at transaction commit with deferred constraint triggers or an equivalent single guarded stored-procedure design.
- Validate both directions: unresolved operation implies exact guard pointer; non-null pointer implies exact unresolved operation and current lease/resource/token.
- Restrict direct table writes so runtime roles cannot bypass the invariant.
- Add negative tests for missing pointer, stale pointer, terminal operation still pointed, mismatched lease/token, and multiple unresolved operations.

**Severity:** Critical.

## High-severity findings

### AR-04 — Dispatch-claim state constraints are incomplete

**Evidence:** The migration only checks that `dispatch_claim_id` and `dispatch_claim_expires_at` are both null or both non-null. It does not require a claim for DISPATCHING, prohibit a claim for QUEUED/terminal states, make claim IDs unique, or define the transition that clears/replaces a claim.

**Required correction:**
- Add a unique claim identifier and per-resource dispatch generation.
- Add status/claim consistency checks or enforce them exclusively through guarded transition functions plus deferred constraints.
- Specify whether an expired claim remains recorded for forensic purposes; do not erase history when a claim expires.
- Only a reconciler with verified evidence may transition an abandoned DISPATCHING operation to UNKNOWN/quarantine.
- A new claim must not be issued for an ambiguous prior provider attempt.

### AR-05 — State transitions are not database-enforced

**Evidence:** The migration uses CHECK constraints for allowed state names but has no transition matrix or transition trigger/function. A role with direct UPDATE could move RELEASED back to CLAIMED or UNKNOWN to SUCCEEDED without evidence.

**Required correction:**
- Define a complete transition matrix for guard, lease and operation states.
- Permit state changes only through role-specific functions.
- Verify actor, current status, exact resource/lease/token/claim tuple, policy and evidence in each function.
- Use append-only events for each accepted transition.
- Test every permitted transition and every forbidden reverse/skip transition.

### AR-06 — Cross-table guard/lease status parity is incomplete

**Evidence:** Composite FKs bind guard current lease/resource/token, but do not prove that the referenced lease is CLAIMED/RENEWED or that guard state agrees with lease state.

**Required correction:**
- Enforce HELD iff the current lease is in an allowed live state and the guard points to it.
- Enforce reconciliation/quarantine semantics consistently across guard and lease.
- Ensure FREE has no current lease or dispatch pointer and cannot coexist with a nonterminal lease.
- Perform these checks at transaction commit, not only in application code.

### AR-07 — Idempotency storage and references can diverge

**Evidence:** `lease_idempotency` permits a lease or operation reference but does not enforce endpoint-to-record consistency, principal ownership, matching fingerprint, or one canonical result relationship. The operation table independently carries a second uniqueness key.

**Required correction:** Consolidate or formally constrain the two structures. Add composite FKs/uniqueness to bind idempotency reservation, principal, endpoint, fingerprint and resulting lease/operation. Define response replay semantics for in-progress requests and transaction rollback.

### AR-08 — Event evidence integrity is not complete

**Evidence:** Composite FKs protect the lease/resource/token and operation/lease/resource/token relationship when those identifiers are present. They do not validate event type against the referenced object's state transition, evidence provenance, or actor authority.

**Required correction:** Define event schemas by event type; restrict event insertion to transition functions; derive actor from trusted service identity; store provenance and correlation identifiers; reject impossible transitions; export events to an independently protected audit destination. Triggers do not protect against table owners/superusers.

### AR-09 — Reconciler authority is too broadly described

**Evidence:** The role matrix says the reconciler may execute quarantine/reconcile functions, but does not specify evidence source trust, separation between evidence collection and approval, or dual control for releasing quarantined resources.

**Required correction:** Reconciler must not invent or self-approve evidence. Separate evidence collection from release authorisation; require independently verified provider/worker evidence and an auditable decision. If the evidence is ambiguous, retain quarantine. Owner approval remains separate where governance requires it.

### AR-10 — Identity and scope checks need explicit database trust contract

**Evidence:** The design says trusted middleware establishes transaction-local identity, while also warning against caller-controlled session variables. The cryptographic/transport binding is not specified.

**Required correction:** Document how the DB trusts the API service identity (e.g. dedicated DB principal per service boundary, or signed short-lived assertion verified by a trusted gateway). A worker must never be able to choose the principal by setting a custom GUC or arbitrary request field. Resolve org/repository/project/task from server-side registries and recheck current approval at every mutation boundary.

## Medium-severity findings

### AR-11 — Canonical resource-key uniqueness and normalisation are not enforced

Different spellings, case variants, URL encodings, aliases, or provider-specific identifiers could map to the same external resource but produce different guard rows.

**Required correction:** Define provider-specific canonicalisation rules and resolve identifiers through trusted registries before locking. Store canonical key and immutable provider target separately. Reject aliases and noncanonical inputs rather than normalising ambiguous user input silently.

### AR-12 — TTL, clock and renewal boundaries need precise semantics

The spec proposes a 300-second TTL, 60-second heartbeat and 900-second renewal cap but does not fully define maximum clock skew, heartbeat grace, exact expiry boundary, transaction start versus commit time, or behavior during long DB stalls.

**Required correction:** Use database time consistently; define expiry as a precise predicate; cap TTL server-side; never accept client timestamps; test boundary conditions and long transaction pauses. Expiry must route to reconciliation, never direct reassignment.

### AR-13 — Fencing counter exhaustion and resource deletion/recreation need policy

The design says fail closed at BIGINT limit, but resource guard deletion/recreation could reset the counter if deletion were allowed.

**Required correction:** Forbid runtime guard deletion; preserve tombstones/counter history permanently or use a separately durable generation registry. Define controlled administrative recovery without counter reset.

### AR-14 — Payload/result retention and sensitive data handling are underspecified

A 256 KiB JSON payload limit does not define nesting depth, schema, secret redaction, result evidence limits, or retention of potentially sensitive provider responses.

**Required correction:** Define allowlisted payload schemas, depth/string/array limits, redaction, encryption, retention and access policy. Prefer references to protected evidence objects over embedding secrets or large provider responses.

## Required additions to acceptance plan

1. Concurrent same idempotency key across two different resource guards; same fingerprint and different fingerprint.
2. Dispatcher pauses after claim, after final adapter validation, immediately before send, during send, and after provider success before response persistence.
3. Old dispatcher resumes after claim expiry and after reconciliation begins; prove it cannot trigger an unsafe replay or successor mutation.
4. Missing/stale/terminal dispatch pointer and unresolved operation parity negative tests.
5. Every forbidden state transition tested against the actual runtime DB roles.
6. Guard/lease state mismatch and guard deletion/counter-reset attempts.
7. Custom session-variable/principal spoofing and cross-org/resource alias attempts.
8. Reconciler forged evidence, reused evidence, and self-approval attempts.
9. DB outage, failover, clock skew, long transaction and restore tests.
10. Provider-side idempotency and outcome lookup behavior tested separately for each adapter; do not generalise one provider's guarantee to another.

## Decision and next gate

The design must be revised to address AR-01 through AR-10 before any implementation is proposed. AR-11 through AR-14 must be resolved or explicitly accepted with documented compensating controls before a prototype.

This review is not an implementation or security certification. No database was created, no migration was executed, no workflow was run, no provider credential was used, and no external mutation occurred. The global autonomous execution stop remains ACTIVE.
