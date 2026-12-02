# Konam Ecosystem — Repository Implementation Plan

**Status:** Proposed delivery and repository-governance plan  
**Version:** 1.0  
**Control repository:** `Konam-Automation-Platform/automation-business-control-centre`  
**Mode:** Incremental integration; no mass migration or repository consolidation

## 1. Purpose

Translate the approved Konam ecosystem strategy into a controlled repository plan. The plan clarifies each repository's role, identifies integration candidates and sequences work without rewriting working applications or silently changing existing project scope.

This is a portfolio-level plan. Existing repository READMEs, approved specifications, issue backlogs, ADRs, release gates and owner decisions remain authoritative for each project.

## 2. Repository inventory and classification

### 2.1 Core Konam repositories

| Repository | Role | Planned action |
|---|---|---|
| `Konam-Automation-Platform/automation-business-control-centre` | Business control, governance, architecture, decision records, risk and cross-repository delivery | Maintain as the ecosystem control repository; host strategy and portfolio-level plan |
| `Konam-Automation-Platform/workflow-gateway` | Customer-facing conversational application and external REST/OpenAPI/MCP access boundary | Preserve its existing roadmap; reconcile affected issues with the existing cross-repository contract |
| `Konam-Automation-Platform/konam-rag-engine` | Reusable model-independent RAG/knowledge infrastructure | Conduct a focused capability, security, API and maturity review before integration |

### 2.2 Platform candidates and research repositories

| Repository | Current known role/status | Planned action |
|---|---|---|
| `JennyJoshua/universal-automation-engine` | Modular API-first automation engine; pre-release, not production-ready; README records sandbox, timeout, approval workflow and persistent history gaps | Evaluate against the existing engine-neutral adapter contract; no production adoption until gaps and conformance are independently verified |
| `JennyJoshua/AI-Workforce-Laboratory` | Public, zero-budget GitHub-centred agent experiment; includes AI Research Factory; human approval and read-only research workflow controls | Keep as research/test environment; use synthetic data; transfer reviewed findings, not live credentials or customer data |

### 2.3 Independent products and potential platform consumers

| Repository | Product role | Integration posture |
|---|---|---|
| `JennyJoshua/universal-software-customizer` | Independent software inspection/customization product | Potential consumer of approved model, agent and evaluation APIs; preserve its provenance, rights and isolated execution controls |
| `JennyJoshua/png-public-services-assistant` | PNG public information assistant | Potential consumer of RAG and model services only after data policy, source governance, latency, cost and availability review; preserve existing v1.1 scope and provider constraints |
| `JennyJoshua/png-materials-marketplace` | PNG goods/services marketplace | Optional future consumer for enquiry, quotation and provider workflows; do not alter current marketplace phases or production database |
| `JennyJoshua/png-school-management-system` | Reusable school management product; Phase 0 baseline | Keep independent; any integration must pass school-data privacy, access, offline and deployment requirements |
| `JennyJoshua/png-digital-intelligence` | Adjacent data/research and digital knowledge services venture | Treat as a potential commercial partner/customer and early service channel; do not presume it is a Konam-owned product or share client data |

Other portfolio repositories—including CityHaus, SenGo, SkillProof PNG and unrelated sector applications—remain independent by default. They may later become platform customers or consumers through explicit, scoped integration proposals. The portfolio must not force all projects into one organisation, database, release train or product.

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
| Tenant identity, entitlements and platform policy | Konam Automation Platform control plane (implemented within approved Konam platform scope) | Workflow Gateway and approved products |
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

## 5. Implementation sequence

### Batch 0 — Portfolio and architecture reconciliation

**Scope**
- Record repository inventory and authoritative role.
- Compare current Konam technical architecture with Workflow Gateway cross-repository integration specification.
- Identify duplicate or ambiguous capability ownership.
- Review existing issues and milestones affected by the ecosystem model.
- Establish a dependency map and list unresolved ADRs.
- Confirm that no project-specific scope or approval gate is being overridden.

**Acceptance**
- Every core repository has one clear role and owner.
- No duplicate authoritative identity, routing, execution, approval or audit system is planned.
- All unresolved decisions are recorded with an owner and evidence requirement.
- Existing product roadmaps remain intact.

### Batch 1 — Core platform contract baseline

**Scope**
- Confirm the versioned Workflow Gateway-to-Konam API boundary.
- Confirm principal, tenant/workspace and correlation semantics.
- Define capability invocation and task-state contracts.
- Define model adapter and execution adapter responsibilities.
- Define policy/approval decision and audit event contracts.
- Establish API compatibility and deprecation rules.

**Acceptance**
- Contracts are versioned, reviewed and covered by examples/schema validation.
- Caller-supplied tenant identifiers cannot elevate authority.
- Idempotency, errors, timeouts and asynchronous task status are specified.
- No production endpoint or deployment is implied by contract approval.

### Batch 2 — Execution engine and Universal Automation Engine evaluation

**Scope**
- Compare existing execution candidates, including the current Activepieces candidate and Universal Automation Engine.
- Map each candidate against the engine-neutral adapter specification and conformance tests.
- Evaluate license/commercial terms, isolation, secrets, timeout, approvals, retries, persistence, observability, portability and operating cost.
- Identify gaps and remediation estimates.

**Acceptance**
- Evidence-backed comparison and recommendation.
- No engine is selected solely because it exists or has an API.
- Any adoption decision is recorded in an ADR and follows the required owner approval gate.
- No paid service or production deployment without explicit approval.

### Batch 3 — Shared knowledge/RAG service assessment

**Scope**
- Inspect the actual Konam RAG Engine implementation, tests and documentation.
- Define tenant-scoped ingestion and retrieval contract.
- Define source provenance, permissions, retention, deletion and evaluation.
- Compare reuse requirements of the Public Services Assistant without changing its approved v1.1 retrieval design.

**Acceptance**
- Capability and security assessment based on code and tests, not README claims alone.
- Contract and data-lifecycle decisions documented.
- No production customer data moved or shared.
- Consumer integration remains optional until quality and operational requirements pass.

### Batch 4 — Integrated internal demonstrator

**Scope**
- Use synthetic data and non-production credentials.
- Demonstrate one request through Workflow Gateway, Konam routing, an approved model adapter, a controlled tool or workflow, and a human approval checkpoint.
- Record task correlation, status, audit and usage.
- Demonstrate failure, retry and recovery.

**Acceptance**
- End-to-end test evidence.
- Tenant isolation and authorization tests.
- No unsupported capability is silently simulated.
- No live customer or production data.
- No production deployment.

### Batch 5 — Pilot hardening and customer validation

**Scope**
- Select a narrow recurring business problem.
- Conduct customer discovery and secure explicit pilot participation.
- Complete security, privacy, support, cost and reliability review.
- Add metering, quotas, onboarding and incident handling needed for a bounded pilot.
- Validate pricing and renewal interest.

**Acceptance**
- Written pilot scope and customer consent.
- Measured cost per task and support effort.
- Security and data-handling controls demonstrated.
- Clear stop conditions and rollback plan.
- Separate owner approval before live onboarding or production deployment.

### Batch 6 — Commercial beta and distribution

**Scope**
- Developer documentation and onboarding.
- Subscription/usage packaging.
- Partner enablement.
- Managed-hosted and customer-hosted operating procedures.
- Reliability and customer-support processes.
- Repeatable customer acquisition and retention measurement.

**Acceptance**
- Demonstrated repeat usage and renewal intent.
- Positive or explicitly understood contribution margin.
- Supportable operations and documented service limitations.
- Commercial terms and pricing approved before sale.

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
