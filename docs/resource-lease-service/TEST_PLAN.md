# Resource Lease Service — Verification and Acceptance Plan

**Status:** Proposed; NOT RUN. **Environment:** isolated non-production PostgreSQL and mock adapters. **Data:** synthetic only.

## Test profiles
Unit/state/schema/fingerprint; DB concurrency/locking/rollback/isolation; API auth/idempotency/scope; provider simulation; security/bypass; crash and recovery.

## Lease and database tests

| ID | Scenario | Expected result |
|---|---|---|
| L-001 | 20 concurrent acquire requests for one resource | Exactly one succeeds. |
| L-002 | Concurrent acquire for unrelated resources | Both may succeed. |
| L-003 | Same idempotency key and fingerprint | Original result replayed. |
| L-004 | Same key, different fingerprint | Conflict; no second lease. |
| L-005 | Acquire while HELD | Conflict. |
| L-006 | Acquire while reconciliation/quarantine | Rejected. |
| L-007 | Fencing token on reacquire | Strictly monotonic. |
| L-008 | Stale-token heartbeat/renew/release | Rejected. |
| L-009 | Renew after expiry | Rejected. |
| L-010 | Heartbeat | Liveness only; expiry unchanged. |
| L-011 | Release with QUEUED/DISPATCHING/UNKNOWN op | Rejected. |
| L-012 | Mid-transaction failure | No partial lease/guard/event. |
| L-013 | DB unavailable | Fail closed. |
| L-014 | Wrong org/repo or forged principal | Rejected; authenticated identity prevails. |
| L-015 | Event mutation by worker DB role | Permission denied. |
| L-016 | Dispatch pointer wrong resource or old lease/token | Composite FK rejects. |
| L-017 | Event wrong lease/token or operation tuple | Composite FK rejects. |
| L-018 | FREE guard retains lease or dispatch pointer | CHECK rejects. |

## Provider and gateway tests

| ID | Scenario | Expected result |
|---|---|---|
| P-001 | Valid operation with current token and approvals | Durable outbox acceptance. |
| P-002 | Stale token | Rejected before dispatch. |
| P-003 | Duplicate request | Same operation; no duplicate side effect. |
| P-004 | Same key, changed payload | Conflict. |
| P-005 | Same resource concurrent operations | Serialised. |
| P-006 | Unrelated resources | May dispatch concurrently. |
| P-007 | Provider succeeds but response lost | UNKNOWN; resource blocked. |
| P-008 | Retry after timeout | Reconcile before retry. |
| P-009 | Provider postcondition differs | Quarantine/escalate. |
| P-010 | Direct worker provider write | No credential; denied. |
| P-011 | Native bypass discovered | Activation readiness fails. |
| P-012 | Global stop active or approval absent/expired | Mutation denied. |
| P-013 | Duplicate provider verification POST | Idempotent replay. |

## Recovery tests

| ID | Scenario | Expected result |
|---|---|---|
| R-001 | Worker crashes while lease held | Reconciliation; no automatic release. |
| R-002 | API crash after outbox commit, before dispatch | QUEUED operation safely resumes. |
| R-003 | Dispatcher crashes after provider request | UNKNOWN until reconciled. |
| R-004 | DB restart/backup restore | Guard, token and event integrity retained. |
| R-005 | Reconciliation lacks/conflicts on evidence | Remains blocked/quarantined. |
| R-006 | Verified safe completion | Audited guard release. |

## Exit criteria

All mandatory tests pass; no security-critical failure waived; reproducible 20-way same-resource test; independent SQL/isolation/lock-order review; provider failure simulation; complete bypass inventory. Record commit, schema version, tool versions, timestamps, results and redacted logs. Test completion is not production approval or permission to lift the global stop.


## Additional adversarial scenarios — NOT RUN

| ID | Scenario | Expected result |
|---|---|---|
| A-001 | Same idempotency key/fingerprint concurrently against two resource guards | One canonical reservation; loser replays exact durable result; no second side effect. |
| A-002 | Same key with different fingerprint under concurrency | Conflict; no second mutation. |
| A-003 | Dispatcher resumes after claim expiry/reconciliation | Old claim cannot authorise a new send; resource remains blocked until authoritative reconciliation. |
| A-004 | Process pauses after final adapter validation before provider send | No exactly-once claim; ambiguous outcome remains UNKNOWN/quarantined. |
| A-005 | Unresolved operation missing guard pointer | Deferred invariant rejects transaction. |
| A-006 | Guard points to terminal or mismatched operation | Deferred invariant rejects transaction. |
| A-007 | Forbidden lease/guard/operation transition | Runtime role/function rejects transition and writes no event. |
| A-008 | HELD guard references RELEASED/EXPIRED lease | Commit rejected. |
| A-009 | Runtime attempts guard deletion/counter reset | Permission denied; counter history preserved. |
| A-010 | Caller spoofs identity through custom DB session variable | Rejected; principal comes only from trusted service identity. |
| A-011 | Reconciler submits forged/self-approved evidence | Rejected; independent evidence/approval required. |
| A-012 | Noncanonical alias maps to same provider resource | Rejected or resolved to one canonical resource key before locking. |

These scenarios supplement, not replace, the original acceptance matrix. No test in this section has been executed.


## Revision 0.6 — expanded adversarial verification (ALL NOT RUN)

| ID | Scenario | Expected result |
|---|---|---|
| A-013 | Same key/fingerprint concurrently against different resources | One ledger winner; loser replays exact response; second resource untouched. |
| A-014 | Same key/different fingerprint races with winner | Deterministic conflict; no second mutation/provider call. |
| A-015 | Winner rolls back after reservation before commit | Reservation and related writes roll back. |
| A-016 | Duplicate arrives while winner is RESERVED | Bounded in-progress/re-read; never starts second mutation. |
| A-017 | DISPATCHING row lacks claim/attempt/generation | Commit rejected. |
| A-018 | QUEUED or terminal row has active claim/send-intent | Commit rejected. |
| A-019 | Claim or attempt ID reused | Unique constraint/function rejects. |
| A-020 | Expired claim then old dispatcher resumes | No second send; ambiguous prior send stays UNKNOWN/quarantined. |
| A-021 | Pause after final adapter check; provider receives request | No exactly-once claim; reconcile or remain UNKNOWN. |
| A-022 | Provider lacks idempotency and authoritative lookup | No automatic retry; quarantine accepted. |
| A-023 | HELD guard references RELEASED/EXPIRED lease | Deferred commit check rejects. |
| A-024 | FREE guard coexists with nonterminal lease | Deferred commit check rejects. |
| A-025 | Unresolved operation lacks pointer or pointer targets terminal op | Deferred bidirectional commit check rejects. |
| A-026 | Runtime role attempts direct protected-table DML | Permission denied. |
| A-027 | Forbidden reverse/skip transition through function | Rejected; no state/event mutation. |
| A-028 | Worker spoofs identity via GUC or caller scope fields | Trusted identity unchanged; spoof rejected. |
| A-029 | Reconciler self-approves evidence | Denied; independent approver/provenance required. |
| A-030 | URL alias/case/encoding maps to existing target | Noncanonical input rejected before guard selection. |
| A-031 | Guard archival and resource recreation | Prior fencing generation retained; no reset. |
| A-032 | Expiry boundary equals DB time; client clock differs | Database predicate governs; reconciliation only. |
| A-033 | Deep/oversized/secret-bearing payload or evidence | Rejected/redacted; no secret in events/logs. |

All A-001 through A-033 scenarios remain NOT RUN. Test evidence must record schema/function commit, PostgreSQL version, runtime role, concurrency harness and provider-specific capability profile. Static checks are not a substitute. Testing requires a separately approved isolated environment; global stop remains ACTIVE.


| A-034 | Old adapter pauses after final validation and a provider request is delayed in the network while reconciliation considers a successor | Sender/egress barrier and provider outcome proof required; otherwise resource remains quarantined indefinitely. |
| A-035 | API acquires resource guard before idempotency reservation while another request uses canonical order | Static/function review rejects inconsistent lock order; all paths reserve idempotency first, then sorted guards, lease, operation, event. |

A-034 and A-035 are NOT RUN. All A-001 through A-035 remain NOT RUN.
