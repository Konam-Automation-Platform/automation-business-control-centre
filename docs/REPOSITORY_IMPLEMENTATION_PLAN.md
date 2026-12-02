# Konam Ecosystem — Repository Implementation Plan

**Status:** Proposed delivery and repository-governance plan  
**Version:** 1.1  
**Control repository:** `Konam-Automation-Platform/automation-business-control-centre`  
**Mode:** Incremental integration; no mass migration or repository consolidation

## 1. Purpose and authority

Translate the approved Konam ecosystem strategy into a controlled repository plan. This is a portfolio-level plan, not a replacement for repository-specific READMEs, approved specifications, issue backlogs, ADRs, release gates or owner decisions.

The active Konam Automation Platform programme remains Phase 1. The current backlog comprises P1-001–P1-032 plus owner-approved P1-033. P1-032 is the mandatory exit review and formally depends on P1-001–P1-031 plus P1-033. P1-033 is a mandatory prerequisite to the exit decision: its Konam-owned Gateway-to-Konam API contract must be sufficiently complete, versioned, internally consistent and independently reviewed, with required owner decisions resolved or explicitly dispositioned. This does not require production implementation, deployed endpoints or a hosted migration. Phase 2 still requires explicit owner approval. Portfolio reconciliation below is a review activity, not a new backlog or a new phase.

## 2. Repository inventory and classification

### 2.1 Core Konam repositories

| Repository | Role | Planned action |
|---|---|---|
| `Konam-Automation-Platform/automation-business-control-centre` | Business control, governance, architecture, decision records, risk and cross-repository delivery | Maintain as the ecosystem control repository; host strategy and portfolio-level plan |
| `Konam-Automation-Platform/workflow-gateway` | Customer-facing conversational application and external REST/OpenAPI/MCP access boundary | Preserve its M0–M9 roadmap; integrate only through the Konam-owned versioned API |
| `Konam-Automation-Platform/konam-rag-engine` | Reusable model-independent RAG/knowledge infrastructure | Conduct a focused capability, security, API and maturity review before integration |

Workflow Gateway currently describes itself as a planning/foundation repository; its README states that application code and deployment have not started. Do not describe it as a running production service.

### 2.2 Platform candidates and research repositories

| Repository | Current known role/status | Planned action |
|---|---|---|
| `JennyJoshua/universal-automation-engine` | Modular API-first automation engine; pre-release, not production-ready; documented gaps include sandboxing, hard timeout, approval workflow and persistent execution history | Evaluate against the existing engine-neutral adapter contract; no production adoption until gaps and conformance are independently verified |
| `JennyJoshua/AI-Workforce-Laboratory` | Public, zero-budget GitHub-centred agent experiment; includes AI Research Factory | Keep as research/test environment; use synthetic data; transfer reviewed findings, not live credentials or customer data |

### 2.3 Independent products and potential platform consumers

| Repository | Product role | Integration posture |
|---|---|---|
| `JennyJoshua/universal-software-customizer` | Independent software inspection/customization product | Potential consumer of approved model, agent and evaluation APIs; preserve provenance, rights and isolated execution controls |
| `JennyJoshua/png-public-services-assistant` | PNG public information assistant | Potential consumer of RAG and model services only after data policy, source governance, latency, cost and availability review; preserve its existing v1.1 retrieval design and provider constraints |
| `JennyJoshua/png-materials-marketplace` | PNG goods/services marketplace | Optional future consumer for enquiry, quotation and provider workflows; do not alter current marketplace phases or production database |
| `JennyJoshua/png-school-management-system` | Reusable school management product; Phase 0 baseline | Keep independent; any integration must pass school-data privacy, access, offline and deployment requirements |
| `JennyJoshua/png-digital-intelligence` | Adjacent data/research and digital knowledge services venture | Treat as a potential commercial partner/customer and early service channel; do not presume it is a Konam-owned product or share client data |

Other portfolio repositories—including CityHaus, SenGo, SkillProof PNG and unrelated sector applications—remain independent by default. Do not force all projects into one organisation, database, release train or product.

## 3. Repository ownership rules

1. The control repository owns ecosystem strategy, portfolio classification, cross-repository architecture decisions, shared standards, dependency maps and portfolio milestones.
2. A product repository owns its product requirements, domain model, implementation, tests, release process and customer data.
3. A shared-service repository owns its service contract, implementation, security model, versioning and service-level evidence.
4. Consumers integrate through versioned contracts, not direct access to another repository's internal database.
5. No repository may independently recreate an authoritative platform capability already assigned to another repository without an ADR and explicit justification.
6. Repository names, visibility and ownership do not by themselves determine runtime trust or production readiness.
7. Cross-repository work must link the originating issue, consumer issue, provider contract and acceptance evidence.

## 4. Recommended responsibility map

| Capability | Primary owner | Consumers |
|---|---|---|
| Ecosystem strategy and portfolio governance | Automation Business Control Centre | All included projects |
| Customer conversation and external access | Workflow Gateway | Users, external agents and approved clients |
| Tenant identity, entitlements and platform policy | Konam Automation Platform control plane | Workflow Gateway and approved products |
| Capability routing | Konam Capability Router within Konam platform | Workflow Gateway and approved applications |
| Model/provider adapters | Konam platform | Agents, gateway and approved applications |
| Agent/task supervision | Konam platform | Workflow Gateway and approved applications |
| Workflow registry and execution governance | Konam platform | Workflow Gateway and approved applications |
| Execution runtime | Selected engine behind Konam adapter | Konam platform |
| Knowledge/RAG | Konam RAG Engine, subject to contract/maturity approval | Public Services Assistant and other approved products |
| Experimental agent workforce/research | AI Workforce Laboratory | Research and evaluation only |
| Software customization | Universal Software Customizer | Independent customers; optional platform consumer |
| Product-specific commerce data | Materials Marketplace | Marketplace only |
| School records | School Management System | School product only |

## 5. Implementation sequence and existing backlog mapping

### Batch 0 — Portfolio and architecture reconciliation (review activity; begin now)

**Scope**
- Reconcile repository inventory and authoritative roles against current READMEs, approved specifications and active issues.
- Compare the Konam technical architecture with the cross-repository integration specification and Gateway's current planning documents.
- Identify duplicate or ambiguous ownership of identity, routing, execution, approvals, task state and audit.
- Map the portfolio plan to existing issues; do not create duplicate backlog items.
- Record unresolved decisions with an owner, dependency and evidence requirement.

**Findings already confirmed**
- Workflow Gateway is the customer-facing edge application; Konam owns authoritative platform identity, routing, execution, approvals, task state and audit.
- The repositories specify no shared database; integration is through a versioned API.
- Konam PR #38 merged the Konam-owned Gateway API contract draft 0.1 and its OpenAPI schema. P1-033 remains open; the contract's decisions are provisional and P1-018 still owns identity-provider selection.
- Workflow Gateway's consumer proposal is explicitly superseded by the Konam-owned draft. Its database re-baseline still awaits owner review and independent cross-document consistency review.
- The engine-neutral adapter contract exists under P1-009; Activepieces and Universal Automation Engine remain candidates, not adopted production runtimes.
- Existing independent product scope and release controls remain authoritative.

**Acceptance**
- Each core repository has one clear role and owner.
- No duplicate authoritative identity, routing, execution, approval or audit system is planned.
- All unresolved decisions are recorded with an owner and evidence requirement.
- Existing product roadmaps and approval gates remain intact.

### Batch 1 — Complete existing Phase 1 contract and architecture work

This is not a new contract project. Continue the existing issue scopes:
- P1-033 / issue #36: review and close the Konam-owned Gateway API contract draft 0.1 only after its remaining acceptance and owner decisions are satisfied. P1-033 is a formal prerequisite to P1-032; the readiness review must not pass while its required contract evidence or owner decisions remain unresolved. This is a specification/review gate, not a production deployment requirement.
- P1-018 / issue #18: identity and authorisation provider/flow decision; retain ownership of identity-provider selection here.
- P1-009–P1-016: engine-neutral adapter, workflow standards, triggers/recovery, agent architecture, tools/MCP, permissions/approval and model abstraction.
- Reconcile the Gateway database specification's OD-5–OD-8 and its remaining owner/independent review items against the Konam API contract. No hosted schema or migration work is implied.

**Acceptance**
- Existing issue acceptance criteria are met with evidence.
- Contract versions, identity semantics, task states, idempotency, errors, event semantics and compatibility rules agree across both repositories.
- Caller-supplied tenant/workspace identifiers cannot elevate authority.
- No production endpoint, deployment or database migration is implied.

### Batch 2 — Complete existing Phase 1 technology and infrastructure evaluations

Use existing P1-005–P1-008:
- Compare Activepieces Community Edition, alternatives and Universal Automation Engine against the engine-neutral adapter contract.
- Evaluate licensing, isolation, secrets, timeouts, approvals, retries, persistence, observability, portability and operating cost.
- Distinguish documentary review from runtime evidence; do not mark a capability verified without tests.
- Record an evidence-backed recommendation and unresolved risks. No engine adoption is implied.

### Batch 3 — Assess shared knowledge/RAG capability

Perform this only within approved Phase 1 scope or a separately approved issue:
- Inspect the actual Konam RAG Engine implementation, tests and documentation.
- Assess tenant-scoped ingestion/retrieval, provenance, permissions, retention, deletion and evaluation.
- Compare Public Services Assistant reuse requirements without changing its approved v1.1 retrieval design.

**Acceptance**
- Assessment is based on code and tests, not README claims alone.
- Contract and data-lifecycle decisions are documented.
- No production customer data is moved or shared.
- Consumer integration remains optional until quality and operational requirements pass.

### Batch 4 — Run customer discovery and pricing experiments during Phase 1

Use existing P1-029–P1-031; do not wait until after a platform demonstrator:
- Validate the three initial product hypotheses: Business Enquiry Manager, Business Administration Assistant and Sales/Follow-up Assistant.
- Interview actual buyers about recurring problems, current workarounds, measurable value, decision authority and willingness to pay.
- Compare existing alternatives and competitors; record why a customer would switch or stay.
- Estimate delivery, model, hosting and support costs.
- Select one narrow first offer only when evidence supports it.

**Acceptance**
- Evidence and interview findings are recorded in the existing issue deliverables.
- The selected problem has a clear buyer, recurring need, measurable outcome and feasible delivery path.
- Pricing remains a hypothesis until validated.
- No live customer onboarding or sensitive-data processing is authorised by discovery work.

### Batch 5 — Integrated internal demonstrator (requires Phase 1 exit and separate Phase 2 approval)

**Scope**
- Use synthetic data and non-production credentials.
- Demonstrate one request through Workflow Gateway, Konam routing, an approved model adapter and a controlled tool/workflow, with a human approval checkpoint where applicable.
- Record correlation, task state, audit and usage; demonstrate failure, retry and recovery.

**Acceptance**
- End-to-end test evidence and tenant-isolation/authorization tests.
- No unsupported capability is silently simulated.
- No live customer or production data and no production deployment.

### Batch 6 — Pilot hardening and commercial beta (future, separately approved)

Select the validated narrow offer. Complete security, privacy, support, cost, reliability, quotas, metering, onboarding, incident handling and rollback planning. Require written pilot scope, customer consent, legal/privacy review where applicable and separate owner approval before live onboarding or production use.

Commercial beta requires repeat usage, supportable operations, approved commercial terms and measured contribution economics.

## 6. Cross-repository delivery workflow

For every integration:
1. Create or identify the provider-side contract issue.
2. Create or identify the consumer-side integration issue.
3. Link both to a control-repository dependency record.
4. Agree the contract and version before implementation.
5. Implement provider and consumer changes in small, independently testable PRs.
6. Test compatibility against the agreed contract.
7. Review security, data ownership and failure behaviour.
8. Merge only under the relevant repository's owner-approved process.
9. Deploy only after separate production approval where required.
10. Update the dependency register and operational documentation.

A successful CI run is evidence of checks passing, not proof of security, production readiness, customer value or deployment approval.

## 7. Explicit exclusions

This plan does not authorise:
- Mass repository moves, renames, merges or archiving.
- Replacing existing applications with one monolith.
- A shared cross-product production database.
- Rewriting working applications to use the platform.
- Adopting Universal Automation Engine or Activepieces as a final runtime without comparison and approval.
- Moving production credentials or customer/school data into public research repositories.
- Paid infrastructure, subscriptions or upgrades.
- Production deployments, destructive changes or hosted database migrations.
- Expanding any product's approved scope.
- Starting Phase 2 before P1-032 and explicit owner approval.

## 8. Progress reporting

Each batch report must state:
- Repositories and issues affected.
- Deliverables completed.
- PRs, commits and CI evidence.
- Architecture decisions made or still pending.
- Security/privacy review outcome.
- Acceptance criteria passed or failed.
- Blockers and owner decisions required.
- Next bounded batch.

Do not report a repository integration as complete until both sides of the contract and their tests are verified.
