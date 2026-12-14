# Risk and Decision Register

**Status:** Initial baseline; review and update throughout Phase 1.

## Risk scale
- **Likelihood:** Low / Medium / High.
- **Impact:** Low / Medium / High / Critical.
- **Status:** Open / Monitoring / Mitigated / Accepted / Closed.
- Risk acceptance for material business, security or legal exposure belongs to the owner.

## Initial risk register

| ID | Risk | Likelihood | Impact | Mitigation / evidence required | Owner / linked issue | Status |
|---|---|---:|---:|---|---|---|
| R-001 | Automation engine licence may restrict managed hosting, redistribution or commercial use. | Medium | Critical | Review exact licence and official commercial terms; obtain legal clarification where needed before adoption. | Owner / P1-006 | Open |
| R-002 | Initial engine may lack required capabilities or create operational lock-in. | Medium | High | Capability evaluation, alternatives comparison and engine-neutral adapter contracts. | Architecture / P1-005, P1-007, P1-009 | Open |
| R-003 | Cross-tenant data leakage through API, database, queues, workflows, agents, logs or storage. | Medium | Critical | Threat model, tenant context propagation, isolation design and negative security tests. | Security / P1-017, P1-021 | Open |
| R-004 | Customer or provider credentials may be exposed to agents, logs or workflow definitions. | Medium | Critical | Central secrets governance, scoped access, redaction, rotation and audit. | Security / P1-015, P1-022 | Open |
| R-005 | Agent performs an unauthorised external, financial, destructive or irreversible action. | Medium | Critical | Risk tiers, least privilege, human approval, expiry, revocation and emergency stop. | Architecture / P1-013, P1-015 | Open |
| R-006 | Model provider changes, privacy terms, cost or outages affect product reliability. | Medium | High | Provider abstraction, evaluation, privacy review, cost limits and safe fallback. | Architecture / P1-016 | Open |
| R-007 | Free-tier hosting limits prevent reliable workers, queues, storage, backups or monitoring. | High | High | Infrastructure feasibility and cost-trigger analysis; no upgrade without approval. | Architecture / P1-008 | Open |
| R-008 | Customer-hosted deployments create difficult support, upgrade and connectivity obligations. | Medium | High | Define responsibility matrix, deployment topology, update and support model. | Architecture / P1-002, P1-008 | Open |
| R-009 | PNG or international customer demand and willingness to pay may be weaker than assumed. | Medium | High | Structured interviews, competitor research, pricing experiments and pilot metrics. | Product / P1-029, P1-030, P1-031 | Open |
| R-010 | Initial product scope becomes too broad before validation. | Medium | High | Shared framework first, explicit MVP boundaries and P1-032 exit gate. | Product / P1-025–P1-028 | Monitoring |
| R-011 | Inadequate backup or restore capability causes prolonged outage or data loss. | Medium | Critical | Define RPO/RTO, backup security, restore tests and customer-hosted responsibilities. | Operations / P1-024 | Open |
| R-012 | Privacy, consumer, messaging or AI regulatory requirements differ across markets. | Medium | High | Identify jurisdiction-specific questions during validation and obtain local legal review before launch. | Owner / P1-029, P1-030 | Open |
| R-013 | Concurrent workers or uncertain provider retries create conflicting or duplicate external mutations if ownership, fencing and reconciliation are not enforced end-to-end. | Medium | Critical | Transactional guards, monotonic fencing, adapter-only credentials, durable outbox, UNKNOWN quarantine, least-privilege DB roles, bypass inventory and concurrency/failure-injection tests. See docs/resource-lease-service/. | Architecture / proposed ADR-017 | Open |

## Initial decision register

| ID | Decision / question | Current position | Evidence or next action |
|---|---|---|---|
| D-001 | Is GitHub the production workflow runtime? | No. GitHub is development control and source management. | Maintain separation in architecture. |
| D-002 | Is delivery managed-only? | No. Hybrid managed and customer-hosted delivery is the approved direction. | Validate operational split. |
| D-003 | Is Activepieces the final engine? | No. It is a conditional initial candidate. | Complete P1-005, P1-006 and P1-007. |
| D-004 | Is Supabase the final database/identity platform? | Not yet. It is a candidate over PostgreSQL. | Evaluate requirements, limits and cost. |
| D-005 | Are product prices established? | No. Pricing remains experimental. | Complete P1-029–P1-031. |
| D-006 | Can Phase 2 start when issues are closed? | No. Owner approval is mandatory after P1-032. | Preserve exit gate. |

## Review procedure
At each batch review:
1. Reassess likelihood and impact using new evidence.
2. Update mitigation, owner and linked issues.
3. Escalate critical or newly material risks.
4. Record accepted risks with explicit owner decision.
5. Update the architecture decision register when a decision changes.

This register is an initial planning artefact, not a legal opinion, security certification or proof that a risk has been eliminated.


## Infrastructure assessment update — 2026-11-25

P1-008 documentary findings are recorded in [Infrastructure Feasibility Assessment](INFRASTRUCTURE_FEASIBILITY_ASSESSMENT.md).

- **R-007 remains Open:** free tiers are suitable for selected development/prototype components but not a complete continuously available managed automation platform. Persistent execution, durable data, backups, monitoring and support create cost triggers.
- **R-008 remains Open:** customer-hosted delivery requires an outbound connector, clear customer/Konam responsibility boundaries, supported versions, upgrade procedures and explicit support expectations.
- **D-004 remains unchanged:** Supabase is a candidate, not the final database/identity platform. Free-tier pausing and backup limits mean it must not be assumed production-suitable.
- No provider, region, paid plan, RPO/RTO, production deployment or customer-hosted package has been approved.

Reassess these risks after workload benchmarking, data-residency review and P1-024 backup/recovery design.


| D-007 | How should concurrent workers coordinate protected external mutations? | Proposed transactional PostgreSQL resource lease service; Activepieces Tables are audit-only. | Complete SQL/API review, provider failure model and concurrency/security tests before implementation approval. See [Resource Lease Service](resource-lease-service/README.md). |
