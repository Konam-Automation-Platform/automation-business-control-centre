# Konam Ecosystem Roadmap

**Status:** Proposed portfolio roadmap  
**Version:** 1.0  
**Planning horizon:** Initial 12-month sequence; dates are indicative and gate-dependent

## 1. Roadmap intent

The roadmap builds on existing Konam and product work. It is not a replacement for repository-specific milestones or issue backlogs. Existing project priorities continue unless changed through the owning project's approval process.

The roadmap deliberately prioritises architecture reconciliation, customer evidence and reusable infrastructure over creating more repositories or starting a broad implementation programme.

## 2. Phases and gates

| Phase | Indicative window | Focus | Exit gate |
|---|---|---|---|
| 0. Portfolio reconciliation | Weeks 1–3 | Inventory, repository roles, existing ADRs, duplicate ownership and dependency map | Owner-reviewed ecosystem baseline |
| 1. Contract foundation | Months 1–2 | Platform API, identity/tenant semantics, task lifecycle, model/tool/workflow adapter contracts | Contract and security review passed |
| 2. Capability integration | Months 3–4 | Model routing, agent/task supervision, execution adapter evaluation, RAG assessment | Synthetic end-to-end demonstrator |
| 3. Reliability and governance | Months 5–6 | Tenant isolation, approvals, audit, usage, recovery, monitoring and data lifecycle | Pilot-readiness evidence package |
| 4. Customer validation | Months 7–8 | Narrow PNG use case, discovery, bounded pilots, cost and pricing validation | Evidence of repeat usage and willingness to pay |
| 5. Commercial beta | Months 9–10 | Developer onboarding, managed service packaging, support and partner channel | Supportable paid beta with measured economics |
| 6. Ecosystem distribution | Months 11–12+ | Additional integrations, international developer distribution and customer-hosted option | Repeatable acquisition, retention and positive contribution economics |

Time windows are planning estimates, not delivery promises. A phase may pause or extend if its exit gate is not met.

## 3. Initial commercial wedge

Do not attempt to commercialize every platform capability simultaneously. Validate one narrow recurring operational problem, with initial candidates:
- Business enquiry intake, classification, response drafting and escalation.
- Business administration and document workflows.
- Sales lead follow-up and coordination.

Choose the first wedge based on customer evidence, repeat frequency, measurable value, integration feasibility, privacy risk and support burden.

## 4. Commercial experiments

Before setting permanent pricing:
- Interview prospective PNG businesses and organisations.
- Interview international developers or small automation providers.
- Test a free technical trial with explicit usage limits.
- Offer a paid, bounded managed pilot where the customer outcome is measurable.
- Track model/provider cost, infrastructure cost, support time and successful task rate.
- Test monthly subscription, metered usage and managed-service packaging.
- Measure repeat usage, renewal intent and actual renewals.

No illustrative pricing or revenue scenario in planning material is a forecast or customer commitment.

## 5. Portfolio integration policy

- Integrate products only when a shared capability materially reduces cost, risk or delivery time.
- Do not force all portfolio applications to consume Konam services.
- Preserve application-specific data and deployment boundaries.
- Prioritise one internal demonstrator before multiple production integrations.
- Treat the Public Services Assistant, Materials Marketplace and School Management System as potential pilot consumers only after their own project constraints are reviewed.
- Treat AI Workforce Laboratory as a research/test source, never as a production runtime or secret store.
- Treat PNG Digital Intelligence as an adjacent service venture and possible commercial channel, not automatically a Konam-owned application.

## 6. Portfolio scorecard

Report monthly once pilots begin:

### Commercial
- Qualified customer conversations.
- Active pilots.
- Paying customers.
- Monthly recurring revenue.
- Renewal and churn.
- Revenue concentration.
- Gross margin and contribution margin.
- Cost of acquisition and support effort.

### Product and platform
- Active tenants.
- Successful task completion rate.
- Failed and recovered executions.
- Median and high-percentile task latency.
- Cost per successful task.
- API availability and error rate.
- Provider and engine portability.
- Integration reuse.

### Trust and operations
- Tenant-isolation test results.
- Authorization and approval test results.
- Secrets exposure incidents.
- Audit completeness.
- Backup and recovery test outcomes.
- Data deletion/export completion.
- Open high-severity security findings.

Targets should be baselined from real measurements and approved before being used as commitments.

## 7. Stop/go rules

Pause and request owner review if:
- Required repository or production access is unavailable.
- A contract conflict or unclear data owner is discovered.
- Tenant isolation or secrets handling cannot be demonstrated.
- A required provider or engine license is uncertain.
- Free-tier limits make the design unreliable.
- Paid infrastructure or an upgrade is needed.
- A hosted database migration, destructive action or production deployment is proposed.
- A customer asks for functionality outside the approved product scope.
- CI or security checks fail repeatedly.
- Customer evidence does not support the proposed commercial wedge.

## 8. Approval gates

This roadmap authorises planning and sequencing only. Every repository retains its own merge and release controls. Explicit owner approval remains required for protected merges where specified, production deployment, destructive actions, paid services/upgrades/spending, material scope changes and hosted database migrations. Live customer onboarding and production use require a separate readiness and approval decision.
