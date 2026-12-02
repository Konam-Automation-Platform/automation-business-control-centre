# Konam Ecosystem Roadmap

**Status:** Proposed portfolio roadmap aligned to the active Phase 1 programme  
**Version:** 1.1  
**Planning horizon:** Indicative 12-month outlook; gates and evidence determine timing

## 1. Roadmap intent and current position

This roadmap builds on the existing Konam programme. It does not create a second foundation programme or replace repository-specific milestones, approved issue scopes, ADRs or owner decisions.

**Current control point:** Konam Automation Platform remains in **Phase 1 — Platform Foundation**. The existing backlog contains P1-001 through P1-032 plus the owner-approved P1-033 scope addition. P1-032 is the mandatory Phase 1 exit review and formally depends on P1-001 through P1-031 plus P1-033. P1-033's reviewed, versioned and internally consistent contract, with required owner decisions resolved or explicitly dispositioned, is a mandatory prerequisite to the exit decision; production implementation or deployment is not required.

The portfolio-reconciliation work described in the repository implementation plan is an immediate review activity within the existing governance work. It is not a new numbered phase, does not reset the backlog and does not create duplicate issues.

## 2. Phases and gates

| Programme stage | Current scope | Exit gate |
|---|---|---|
| Phase 1 — Platform Foundation (active) | Complete the existing Phase 1 work programme: P1-001–P1-032 plus the approved P1-033 scope addition. P1-032 formally depends on P1-001–P1-031 plus P1-033; the contract must pass its specification/review gate, not a production deployment gate | P1-032 readiness review; owner explicitly approves or declines Phase 2 |
| Phase 2 — Controlled implementation (not yet authorised) | Only the scope separately approved after Phase 1; likely a narrow synthetic-data demonstrator and bounded internal integration | Approved scope, contract/security review, CI evidence and demonstrator acceptance |
| Phase 3 — Pilot readiness and validation (future, approval-gated) | Select one customer problem based on evidence; harden privacy, isolation, operations, support, metering and recovery | Written pilot scope, customer consent, legal/privacy review, cost and risk evidence, separate owner approval for live use |
| Phase 4 — Commercial beta (future, approval-gated) | Package the proven offer, onboarding, support, pricing, developer documentation and partner channel | Repeat usage, supportable operations, approved commercial terms and measured contribution economics |
| Phase 5 — Distribution and expansion (future) | Add integrations and customer-hosted/international distribution only when demand and operating capacity justify them | Repeatable acquisition, retention, service quality and sustainable unit economics |

Dates are deliberately not committed. A stage pauses or extends when its exit gate is not met. Phase 2 and later work must not be started merely because this roadmap describes it.

## 3. Phase 1 alignment and parallel commercial discovery

Market validation is not deferred until after infrastructure is built. During the active Phase 1 programme, use the existing:
- P1-029 — PNG Market Validation Plan.
- P1-030 — International Market Validation Plan.
- P1-031 — Commercial Pricing Experiments.

Run discovery in parallel with technical and architecture work, within those issue scopes. The objective is to discover a real recurring problem, the buyer, current workaround, value of solving it, buying authority, willingness to pay and constraints—not to sell an unbuilt platform or promise unsupported capabilities.

The three initial product candidates remain:
1. AI Business Enquiry Manager.
2. AI Business Administration Assistant.
3. AI Sales and Follow-up Assistant.

Treat these as hypotheses, not predetermined winners. Compare them using frequency and urgency of the problem, measurable customer value, access to buyers, repeat usage, integration effort, data sensitivity, support burden and realistic ability to pay. Select one narrow first offer only after evidence supports it.

## 4. Competitive positioning

The generic categories Konam might enter—model gateways, agent frameworks, RAG services, workflow automation and AI governance/orchestration—are already competitive and contain established open-source vendors, specialist providers and hyperscalers.

Therefore Konam should not position itself as another generic chatbot, thin model proxy, all-purpose agent builder or workflow catalogue. Its initial differentiation should be tested around:
- Delivering a measurable business outcome rather than selling AI features alone.
- Integrating into the customer's existing communication and operating processes.
- Practical onboarding and managed implementation for customers without technical teams.
- Mobile-first, low-bandwidth and supportable delivery where customer evidence requires it.
- Clear permissions, human approval, audit, recovery and transparent usage costs.
- PNG relationships and local operational understanding, while keeping interfaces and security suitable for international use.

These are hypotheses, not proven competitive advantages. P1-029 to P1-031 should record evidence of alternatives customers already use, competitor pricing where available, switching barriers, unmet needs and actual willingness to pay. If customers are adequately served by existing products, narrow or change the offer rather than building a duplicate platform.

## 5. Commercial experiments during Phase 1

Within the existing market-validation and pricing issue scopes:
- Interview prospective PNG businesses and organisations, then a small set of international developers or automation providers.
- Ask about the last real occurrence of the problem, current process, time/cost, failure consequences, existing tools and decision-maker.
- Test simple service concepts or mock workflows before building platform features.
- Offer a bounded, clearly disclosed manual or assisted demonstration only where no unsupported production capability is implied.
- Record whether a prospect will commit time, data under an approved safe process, a pilot letter or payment—not just whether they say the idea sounds useful.
- Track estimated model/provider cost, hosting cost, implementation time and ongoing support effort.
- Test subscription, metered usage and managed-service packaging only when the service scope and costs can be explained.
- Do not promise unlimited usage, guaranteed savings or production reliability without evidence.

No illustrative price or revenue scenario is a forecast or customer commitment. Live customer onboarding, sensitive data handling and production pilots require separate readiness and owner approval.

## 6. Portfolio integration policy

- Integrate a product only when a shared capability materially reduces cost, risk or delivery time.
- Do not force every portfolio application to consume Konam services.
- Preserve application-specific data ownership, scope and release boundaries.
- Prioritise one synthetic-data internal demonstrator after Phase 1 approval before multiple integrations.
- Treat the Public Services Assistant, Materials Marketplace and School Management System as potential consumers only after their own constraints are reviewed.
- Treat AI Workforce Laboratory as a research/test source, never as a production runtime or secret store.
- Treat PNG Digital Intelligence as an adjacent venture and possible channel/customer, not automatically a Konam-owned application.

## 7. Portfolio scorecard

During Phase 1 discovery, report:
- Qualified customer conversations and buyer roles.
- Problem frequency, severity and current workaround.
- Evidence of customer commitment and willingness to pay.
- Competitor/alternative products encountered and reasons for switching or not switching.
- Estimated delivery and support effort.

Once pilots are separately approved, add:
- Active pilots, paying customers, monthly recurring revenue, renewal and churn.
- Gross margin, contribution margin and cost per successful task.
- Successful execution rate, failure/recovery rate and latency.
- API availability/error rate, active tenants and integration reuse.
- Tenant-isolation, authorization, approval, audit, backup and deletion test outcomes.
- Support effort per customer and unresolved high-severity security findings.

Targets must be based on measurements and approved before being used as commitments.

## 8. Stop/go rules

Pause and request owner review if:
- A contract conflict, unclear data owner or duplicated authoritative capability is discovered.
- Tenant isolation, authorization or secrets handling cannot be demonstrated.
- A provider or engine licence is uncertain.
- Free-tier limits make the proposed design unreliable.
- Paid infrastructure, upgrades or recurring spend are required.
- A hosted database migration, destructive action or production deployment is proposed.
- A customer asks for functionality outside the approved product scope.
- CI or security checks fail repeatedly.
- Customer evidence does not support the selected problem or commercial model.

## 9. Approval gates

This roadmap authorises planning and sequencing only. Existing repository approval gates remain in force. Explicit owner approval is required for protected merges where not already granted for that specific scope, production deployment, destructive actions, paid services/upgrades/spending, material scope changes and hosted database migrations. P1-032 remains the Phase 1 exit gate; this roadmap does not authorise Phase 2. Live customer onboarding and production use require a separate readiness and approval decision.
