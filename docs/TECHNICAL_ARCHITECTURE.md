# Konam Automation Platform — Technical Architecture Specification

**Status:** Phase 1 baseline architecture; candidate technologies remain subject to validation  
**Version:** 0.1  
**Owner:** Konam Automation Platform

## 1. Architecture goals
1. Deliver an AI-powered problem-solving and workflow execution platform, not merely a catalogue of predefined workflows.
2. Support managed-hosted and customer-hosted deployments.
3. Keep the proprietary customer/control plane separate from replaceable workflow execution.
4. Enforce tenant isolation, least privilege, credential protection and auditability.
5. Support multiple workflow engines, AI model providers and external tools through replaceable adapters.
6. Use the Konam Capability Router to select the safest and most suitable handling path for each request.
7. Keep operational cost and vendor lock-in visible and manageable.

## 2. Logical architecture

```mermaid
flowchart TB
  U[Customer users and administrators] --> UI[Customer portal / product interfaces]
  UI --> API[Platform API and identity boundary]
  API --> CP[Proprietary control plane]
  CP --> CR[Konam Capability Router]
  CR -->|Direct reasoning| AI[AI intelligence services]
  CR -->|Authorised tools| TOOL[External tools and integrations]
  CR -->|Existing reusable process| AD[Execution engine adapter]
  CR -->|Human approval required| AP[Approval service / human]
  CP --> DB[(Platform relational data)]
  CP --> SEC[Secrets and credential references]
  CP --> AUD[Audit and usage records]
  AD --> ENG[Replaceable workflow execution engine]
  AI --> MOD[Model provider adapter]
  MOD --> LLM[Approved AI model provider]
  TOOL --> EXT[Customer and third-party integrations]
  ENG --> EXT
```

This is a logical view, not a deployment diagram or proof that any specific product is selected. The Konam Capability Router is an internal logical capability; its eventual service boundaries and implementation remain to be specified. It is distinct from the separate customer-facing Workflow Gateway application.

## 3. Architectural layers

### 3.1 Experience layer
Customer-facing web interfaces and administrative experiences. Next.js and TypeScript are candidate technologies. The experience layer must not hold privileged provider credentials or independently decide tenant access.

### 3.2 Proprietary control plane
Owns platform-level business and governance functions:
- Tenant, organisation, user and membership records.
- Product catalogue, product versions and configuration.
- Entitlements and subscription state.
- Deployment/installation records for managed and customer-hosted modes.
- Identity and authorisation policy enforcement.
- Agent identities, permission grants and approval requests.
- Credential references and access mediation.
- Usage, audit and execution metadata.
- Proposed resource lease coordination for exclusive ownership, fencing and uncertain-operation recovery. See [Resource Lease Service](resource-lease-service/RESOURCE_LEASE_SERVICE_SPEC.md); design only, not implementation or provider selection.
- API contracts and integration governance.

The control plane is the authoritative source for customer/product state. It delegates workflow execution rather than embedding engine-specific runtime assumptions throughout product logic.

### 3.3 Execution plane
Runs workflows, triggers, schedules, retries and integrations. Activepieces Community Edition is an initial candidate only. n8n, Node-RED, Kestra and custom orchestration remain alternatives pending comparative and licensing review.

The execution plane must be replaceable through an adapter contract. Engine-specific IDs and payloads should be mapped at the adapter boundary. The execution plane is not the platform's problem-solving brain: it runs approved reusable processes selected or invoked through the Konam Capability Router.

The Phase 1 engine-neutral contract is specified in [Engine-Neutral Automation Adapter Interface](ENGINE_ADAPTER_INTERFACE_SPECIFICATION.md), with a [reference OpenAPI binding](../schemas/engine-adapter/v1/engine-adapter.openapi.yaml) and [adapter conformance test specification](ENGINE_ADAPTER_CONFORMANCE_TEST_SPECIFICATION.md). These are planning contracts only; they do not select an engine or authorise an adapter implementation.

### 3.4 Intelligence and agent services
Provide bounded AI reasoning, classification, drafting and tool orchestration. Python and TypeScript are candidate implementation languages. Agent reasoning should hand off deterministic and repeatable tasks to workflows where appropriate.

Agents must use scoped identities and mediated tools. High-risk actions require human approval. Agent memory/context must be tenant-scoped, purpose-limited and subject to retention controls.

### 3.5 Konam Capability Router

The Konam Capability Router is the decision and coordination capability between incoming requests and the platform's available problem-solving resources. It should progressively evaluate:

1. Can an approved AI model solve the request directly within its permissions, data policy, cost and risk limits?
2. Are external tools, APIs or integrations required, and are they authorised and available?
3. Is there an existing approved reusable workflow that matches the task and its required guarantees?
4. If no suitable path exists, is a new workflow justified by recurrence, deterministic execution, business rules, trigger requirements, auditability or operational value? A one-off problem that AI or tools can handle should not automatically generate a workflow.
5. Does the selected action or workflow require human approval before execution or before a consequential step?

The Capability Router may combine AI reasoning, tools and workflows in one task. It must explain or record the selected route and rationale at an appropriate level, preserve correlation across hand-offs, and provide a safe fallback when a capability is unavailable. Unsupported capabilities must be surfaced rather than silently simulated. It must not bypass tenant authorisation, entitlements, data controls, approval policy, rate limits, audit or secrets mediation. AI suggestions do not grant permission to execute.

The Capability Router is model-agnostic and must not be hard-wired to a single model vendor or workflow engine. Detailed contracts, policy evaluation, capability discovery, routing and audit requirements are to be specified within existing Phase 1 issue scopes; this paragraph does not authorise implementation or create new backlog scope.

**Cross-repository terminology:** the customer-facing Workflow Gateway application is maintained separately in [Konam-Automation-Platform/workflow-gateway](https://github.com/Konam-Automation-Platform/workflow-gateway). Within this Konam control-plane architecture, the internal request-assessment and capability-routing responsibility is referred to as the **Konam Capability Router** (a logical name, not a commitment to a separate service). The application submits requests to Konam and presents results; Konam remains authoritative for routing, identity, tenant policy, capability registries, execution, approvals and platform audit. See [Cross-Repository Integration Architecture Specification](CROSS_REPOSITORY_INTEGRATION_SPECIFICATION.md) for the proposed contract.

### 3.6 Data layer
PostgreSQL is the initial relational data foundation candidate. Supabase is a candidate platform for database/authentication capabilities, subject to evaluation.

Logical data domains include:
- Identity and tenant membership.
- Product catalogue and configuration.
- Entitlements and subscriptions.
- Workflow definitions and execution references.
- Agent identities, permissions and approvals.
- Credential metadata/references (not plaintext secrets).
- Audit, usage and operational records.

### 3.7 Infrastructure and operations
Cloudflare and suitable application hosting are candidates. Managed and customer-hosted deployment patterns must document responsibility boundaries for networking, secrets, updates, monitoring, backup and incident response.

No infrastructure provider or paid tier is approved by this document.

## 4. Deployment modes

### 4.1 Managed hosting
Konam operates the control plane and execution services. Tenant context must be enforced at every API, data, queue, storage, workflow, agent and audit boundary. Customer credentials must be encrypted, tenant-scoped and accessed only through controlled mediation.

### 4.2 Customer-hosted
The customer operates some or all execution components in its own environment. The platform must define how the control plane communicates with customer-hosted agents/runners, how credentials remain within customer control where required, how updates are delivered, and how telemetry is minimised and secured.

The exact split between central control plane and customer-hosted components remains an architecture decision to validate.

## 5. Trust boundaries and security requirements
- Authenticate every user, service and agent identity.
- Resolve tenant context from trusted identity/membership, not caller-supplied tenant IDs alone.
- Enforce tenant authorisation server-side on every request and background job.
- Separate platform operator access from customer roles; audit privileged access.
- Store secrets in an appropriate secret manager or encrypted store; workflows hold references, not plaintext.
- Do not expose provider credentials to model prompts or ordinary agent context.
- Validate webhook signatures, timestamps and replay/idempotency keys.
- Apply rate limits, input validation, output limits and timeouts to tools and integrations.
- Redact secrets and unnecessary personal data from logs.
- Require approval for high-risk external, financial, destructive or irreversible actions.
- Define retention, export and deletion requirements before handling live customer data.

## 6. Core interfaces
1. **Customer/API interface:** authenticated customer and admin requests.
2. **Identity interface:** user, organisation membership, role and service identity checks.
3. **Product interface:** product configuration, version and entitlement checks.
4. **Execution adapter:** engine-neutral workflow lifecycle, trigger registration, dispatch, status, cancellation and logs.
5. **Konam Capability Router interface:** request assessment, route selection, capability discovery, policy checks, approval hand-off and route/audit correlation.
6. **Agent/tool interface:** typed, scoped tool invocation with tenant context and audit.
7. **Model adapter:** provider-neutral request/response, capability metadata, policy and cost controls.
8. **Events/webhooks:** authenticated, idempotent and tenant-routed event delivery.

Detailed contracts are assigned to P1-009 through P1-016 and related data/security issues. Their existing acceptance criteria and scope remain controlling; ADR-016 is a design principle, not an additional implementation authorisation.

### 6.1 Resource lease coordination (proposed)

Concurrent workers must not rely on Activepieces Tables or workflow-level checks as an exclusive lock. The proposed Resource Lease Service uses transactional PostgreSQL guard/lease records, monotonic fencing tokens, a durable provider-operation outbox and reconciliation for uncertain outcomes. Provider credentials remain inside restricted adapters. Expiry never authorises automatic takeover. This is not implemented or approved for infrastructure creation; see the [specification](resource-lease-service/RESOURCE_LEASE_SERVICE_SPEC.md), [threat model](resource-lease-service/THREAT_MODEL.md) and [acceptance plan](resource-lease-service/TEST_PLAN.md).

## 7. Reliability and observability
The design must include correlation IDs across API, agent, workflow and integration activity; structured logs; execution state; retry/timeout policies; dead-letter or equivalent failure handling; alerting; safe replay; and tenant-scoped operational views. P1-012 and P1-023 define the detailed specifications.

## 8. Technology candidates and validation status

| Area | Candidate direction | Status |
|---|---|---|
| Customer interface | Next.js + TypeScript | Proposed |
| Platform services | Python and TypeScript | Proposed |
| Relational data | PostgreSQL | Proposed |
| Database platform | Supabase | Candidate |
| Automation engine | Activepieces Community Edition | Conditional candidate |
| Alternatives | n8n, Node-RED, Kestra, custom | Under evaluation |
| AI integration | Provider adapter; MCP-compatible tools where useful | Proposed |
| Hosting/network | Cloudflare and suitable application hosting | To validate |

Activepieces capability review and commercial licensing review are separate mandatory work items. No engine is commercially approved by this specification.

## 9. Key architecture risks and open questions
- Commercial licensing and hosted-service restrictions for the selected execution engine.
- True multi-tenant isolation and safe managed-hosting model.
- Customer-hosted connectivity, upgrade and support responsibilities.
- Secrets management and credential delegation across execution engines.
- Model privacy, cost, latency, provider-specific capability differences and reliable capability/routing evaluation.
- Avoiding over-automation: deciding when direct AI/tool handling is preferable to building and maintaining a workflow.
- Safe routing fallback, routing transparency, and consistent policy enforcement across AI, tools and workflows.
- Cost and reliability of persistent workers, queues, storage, backups and observability.
- Data residency, privacy and sector-specific obligations in target markets.

## 10. Phase 1 architecture acceptance
This document establishes the system-level baseline. Detailed contracts, threat models, data model, operational requirements and product-specific requirements remain assigned to their corresponding Phase 1 issues. Any material architecture change must be recorded and approved under project governance.

## 11. Non-authorisation
This specification does not authorise production implementation, paid infrastructure, production deployment, live customer data processing, production database migrations or irreversible technology commitment.
