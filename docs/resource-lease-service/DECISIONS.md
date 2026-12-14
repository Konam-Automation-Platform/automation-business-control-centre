# Resource Lease Service — Decision Register

**Status:** Proposed; no implementation or infrastructure approval implied.

| ID | Decision | Recommendation | Status |
|---|---|---|---|
| RLS-ADR-001 | Authoritative lock backend | PostgreSQL guard rows and transactional lease functions | Proposed |
| RLS-ADR-002 | Prototype provider | Neon preferred after cost/security evaluation; isolated synthetic-data prototype only | Owner approval required; no project created |
| RLS-ADR-003 | Production provider | Re-evaluate after prototype and recovery evidence | Open |
| RLS-ADR-004 | Activepieces Tables | Audit/visibility only; never authoritative locks | Design constraint |
| RLS-ADR-005 | External mutations | Central gateway and restricted provider adapters only | Proposed |
| RLS-ADR-006 | Expiry | Reconciliation, not automatic takeover | Safety invariant |
| RLS-ADR-007 | Fencing | Monotonic per-resource token checked at gateway | Proposed |
| RLS-ADR-008 | Provider ordering | One unresolved operation per resource; UNKNOWN blocks successors | Safety invariant |
| RLS-ADR-009 | Organisation | Exact Konam-Automation-Platform; no personal/external fallback | Existing constraint |
| RLS-ADR-010 | Global stop | Remains ACTIVE for autonomous execution; this owner-authorised documentation PR is a narrow exception only | Current constraint |

## Owner decisions still required
1. Approve/reject an isolated Neon prototype project with synthetic data, explicit region/scope and a budget ceiling.
2. Select production provider only after prototype evidence.
3. Approve paid plans or recurring costs separately.
4. Approve implementation and provider-write permissions separately.
5. Authorise general autonomous activation only after platform-wide readiness.
