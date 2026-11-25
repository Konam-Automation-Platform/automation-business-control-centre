# Konam Automation Platform — Technical Architecture Specification

**Status:** Phase 1 baseline architecture; candidate technologies remain subject to validation  
**Version:** 0.1  
**Owner:** Konam Automation Platform

## 1. Architecture goals
1. Deliver repeatable AI-enabled business products.
2. Support managed-hosted and customer-hosted deployments.
3. Keep the proprietary customer/control plane separate from replaceable workflow execution.
4. Enforce tenant isolation, least privilege, credential protection and auditability.
5. Support multiple workflow engines and AI model providers through adapters.
6. Keep operational cost and vendor lock-in visible and manageable.

## 2. Logical architecture

```mermaid
flowchart TB
  U[Customer users and administrators] --> UI[Customer portal / product interfaces]
  UI --> API[Platform API and identity boundary]
  API --> CP[Proprietary control plane]
  CP --> DB[(Platform relational data)]
  CP --> SEC[Secrets and credential references]
  CP --> AUD[Audit and usage records]
  CP --> AD[Execution engine adapter]
  AD --> ENG[Replaceable workflow execution engine]
  ENG --> AG[Agent and tool services]
  AG --> MOD[Model provider adapter]
  MOD --> LLM[Approved AI model provider]
  ENG --> EXT[Customer and third-party integrations]
  AG --> EXT
```

This is a logical view, not a deployment diagram or proof that any specific product is selected.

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
- API contracts and integration governance.

The control plane is the authoritative source for customer/product state. It delegates workflow execution rather than embedding engine-specific runtime assumptions throughout product logic.

### 3.3 Execution plane
Runs workflows, triggers, schedules, retries and integrations. Activepieces Community Edition is an initial candidate only. n8n, Node-RED, Kestra and custom orchestration remain alternatives pending comparative and licensing review.

The execution plane must be replaceable through an adapter contract. Engine-specific IDs and payloads should be mapped at the adapter boundary.

### 3.4 Intelligence and agent services
Provide bounded AI reasoning, classification, drafting and tool orchestration. Python and TypeScript are candidate implementation languages. Agent reasoning should hand off deterministic and repeatable tasks to workflows where appropriate.

Agents must use scoped identities and mediated tools. High-risk actions require human approval. Agent memory/context must be tenant-scoped, purpose-limited and subject to retention controls.

### 3.5 Data layer
PostgreSQL is the initial relational data foundation candidate. Supabase is a candidate platform for database/authentication capabilities, subject to evaluation.

Logical data domains include:
- Identity and tenant membership.
- Product catalogue and configuration.
- Entitlements and subscriptions.
- Workflow definitions and execution references.
- Agent identities, permissions and approvals.
- Credential metadata/references (not plaintext secrets).
- Audit, usage and operational records.

### 3.6 Infrastructure and operations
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
5. **Agent/tool interface:** typed, scoped tool invocation with tenant context and audit.
6. **Model adapter:** provider-neutral request/response, capability metadata, policy and cost controls.
7. **Events/webhooks:** authenticated, idempotent and tenant-routed event delivery.

Detailed contracts are assigned to P1-009 through P1-016 and related data/security issues.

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
- Model privacy, cost, latency and provider-specific capability differences.
- Cost and reliability of persistent workers, queues, storage, backups and observability.
- Data residency, privacy and sector-specific obligations in target markets.

## 10. Phase 1 architecture acceptance
This document establishes the system-level baseline. Detailed contracts, threat models, data model, operational requirements and product-specific requirements remain assigned to their corresponding Phase 1 issues. Any material architecture change must be recorded and approved under project governance.

## 11. Non-authorisation
This specification does not authorise production implementation, paid infrastructure, production deployment, live customer data processing, production database migrations or irreversible technology commitment.
