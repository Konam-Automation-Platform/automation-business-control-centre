# Resource Lease Service — Threat Model

**Status:** Proposed; no implementation tested.

| Threat | Impact | Required mitigation |
|---|---|---|
| Concurrent workers acquire one resource | Conflicting writes | Guard-row transaction lock and unique constraints. |
| Stale worker resumes after expiry | Old write overwrites new work | Monotonic fencing; gateway rejects stale token; no takeover on uncertainty. |
| Provider succeeds but response is lost | Duplicate side effect | Durable outbox; UNKNOWN state; provider reconciliation before retry. |
| Worker bypasses gateway | Fencing/approval bypass | No provider credentials for workers; inventory native and alternate write routes. |
| Forged owner identity | Lease theft | Derive identity from authenticated workload credential. |
| Cross-org/repository request | Out-of-scope mutation | Exact org and server-side allowlist. |
| Idempotency key reused with changed payload | Wrong replay | Fingerprint; conflict on mismatch. |
| Expiry automatically frees resource | Overlap with live worker | Reconciliation, never automatic takeover. |
| Event tampering/cross-linked evidence | False audit history | Composite lease/resource/token/operation FKs; append-only runtime privileges; restricted owner role and integrity checks. DB owner/superuser remains privileged. |
| DB unavailable | Workers assume ownership | Fail closed; no offline lease mode. |
| API/provider credential theft | Unauthorised changes | Short-lived scoped identity; adapter-only secrets; rotation and audit. |
| Global stop bypass | Execution continues during stop | Check every mutation route and adapter; fail closed. |
| Reconciler abuse | Unsafe guard release | Separate role, trusted evidence provenance and audited decision. |
| Payload injection/oversize | Parser/resource exhaustion | Schema validation, limits, parameterised SQL and bounded logs. |
| Token-check/provider-call race | Stale dispatch | Serialize per resource; pointer must match current lease/token; no takeover on UNKNOWN. |

## Residual risk

Provider APIs do not natively enforce Konam fencing. A database token check is not atomic with an external API call. The design cannot protect against gateway compromise or alternate credentials. Credential isolation, provider-side restrictions and bypass-path audits are mandatory before live use.

## Security checklist
- [ ] Exact organisation and repository allowlist enforced server-side.
- [ ] Worker credentials cannot call provider write APIs.
- [ ] Native workflow/CI/alternate write paths inventoried.
- [ ] Global stop and current approval checked by every mutation route.
- [ ] Runtime DB roles cannot mutate event ledger or own protected tables.
- [ ] DB owner/superuser trust boundary and break-glass process documented.
- [ ] Secrets excluded from prompts, logs, events and responses.
- [ ] Backup/restore and credential revocation tested.
- [ ] Reconciliation uses trusted evidence.
- [ ] Security and concurrency tests pass in isolation.
