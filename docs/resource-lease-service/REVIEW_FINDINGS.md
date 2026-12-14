# Resource Lease Service — Static Review Findings

**Revision:** 0.3-review  
**Disposition:** Architecture direction accepted for further design; not implementation/production approved.  
**Scope:** Static review only; no database, API server, provider adapter or workflow was run.

| ID | Finding | v0.3 correction | Still required |
|---|---|---|---|
| RV-01 | Guard could reference another resource's lease. | Composite guard/lease FK. | PostgreSQL negative tests. |
| RV-02 | Operation lease/token association was weak. | Composite operation/lease/resource/token FK. | PostgreSQL negative tests. |
| RV-03 | Dispatch pointer did not bind current lease/token. | Composite pointer FK binds resource, lease and fencing counter. | Migration and dispatcher tests. |
| RV-04 | Resource key may contain slash. | Query-based resource lookup. | API routing tests. |
| RV-05 | Provider verification route absent. | Restricted adapter verification endpoint. | Identity/correlation tests. |
| RV-06 | Reconciliation relied on caller assertions. | Server-resolved evidence references. | Evidence provenance/access tests. |
| RV-07 | Approval reference could imply authority. | Lookup hint only. | Expiry/revocation tests. |
| RV-08 | Idempotency scope ambiguous. | Principal + endpoint + key. | Concurrent duplicate tests. |
| RV-09 | Caller owner/org fields could imply identity. | Identity from trusted workload; org/repo resolved server-side. | Issuer/audience review. |
| RV-10 | Append-only ledger was policy only. | Trigger plus runtime role restrictions. | Privilege and owner-boundary tests. |
| RV-11 | Dispatcher crash could cause unsafe replay. | Durable claim and UNKNOWN quarantine. | Provider-specific failure injection. |
| RV-12 | Multi-resource lock order unclear. | Lexical guard-row lock order. | Deadlock/concurrency tests. |
| RV-13 | Renewal allOf conflicted with additionalProperties=false and rejected extension_seconds. | Closed standalone renewal schema; representative valid/invalid cases checked. | Full OpenAPI validator/API tests. |
| RV-14 | Dispatch pointer did not prove current lease/token. | Composite pointer FK. | PostgreSQL adversarial tests. |
| RV-15 | Events could pair mismatched lease/operation/token. | Composite event FKs and null checks. | PostgreSQL adversarial tests. |
| RV-16 | Verification POST lacked idempotency header. | Idempotency-Key added. | Duplicate verification tests. |

## Residual risk

Provider APIs do not natively enforce Konam fencing. A provider request may succeed while its response is lost; mark UNKNOWN and block successors until authoritative reconciliation. If provider idempotency/outcome lookup is inadequate, indefinite quarantine is safer than retry or takeover. This trades availability for safety.

All provider credentials must remain inside controlled adapters. Ordinary agents/workers must have no alternate write credentials or direct mutation routes. Any bypass invalidates the fencing guarantee.

## Required before implementation

1. Execute migration against supported PostgreSQL in an isolated disposable database.
2. Review non-login owner and least-privilege API/dispatcher/reconciler/provider/auditor roles.
3. Review REVOKE/GRANT, fixed-search_path SECURITY DEFINER functions and transaction lock order.
4. Enforce deferred consistency: every unresolved operation must be represented by the guard pointer; enforce legal transitions.
5. Implement atomic acquire/heartbeat/renew/release/enqueue/dispatch/verify/reconcile functions.
6. Verify provider idempotency and outcome lookup; no blind retry after ambiguous effects.
7. Complete TLS, secrets, backups/restore, audit retention and incident recovery design.
8. Run concurrency, security, failure-injection and recovery tests.
9. Obtain separate owner approval for implementation, infrastructure and activation.

## Validation boundary

OpenAPI YAML parsed; local refs resolved; ten operation IDs unique; all state-changing POSTs include Idempotency-Key; renewal schema passed representative valid/missing/extra-property checks. Not a full OpenAPI conformance test. SQL received structural assertions only; it has not been parsed by PostgreSQL, applied or tested with roles/transactions/concurrency. No runtime, load, security or provider test was performed.


## Adversarial review update — revision 0.5

A deeper static adversarial review is recorded in [ADVERSARIAL_REVIEW.md](ADVERSARIAL_REVIEW.md). It identifies 10 critical/high design blockers and 4 medium findings. Highest priority: external side-effect fencing and stale dispatcher behavior; concurrent idempotency winner/replay protocol; deferred unresolved-operation/guard-pointer parity; dispatch-claim constraints; database-enforced state transitions; and guard/lease state parity. These are not runtime findings because no database or service exists. The design must address AR-01 through AR-10 before implementation is proposed.


## Adversarial correction status — revision 0.6

[DESIGN_CORRECTIONS.md](DESIGN_CORRECTIONS.md) specifies the normative contracts for AR-01 through AR-14: provider side-effect ambiguity/no general exactly-once claim; canonical concurrent idempotency; bidirectional deferred pointer parity; claim-state consistency; guarded transition matrix; guard/lease parity; event provenance; independent reconciliation; trusted identity; canonical resource keys; precise expiry; permanent fencing history; and data minimisation.

**Disposition:** all 14 findings are DESIGN-SPECIFIED, NOT IMPLEMENTED, NOT TESTED. The current SQL remains non-deployable and must not be applied. Next gate is independent design review, then separately approved isolated implementation and tests. No finding is marked technically closed.
