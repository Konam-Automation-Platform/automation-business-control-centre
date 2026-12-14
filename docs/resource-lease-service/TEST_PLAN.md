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
