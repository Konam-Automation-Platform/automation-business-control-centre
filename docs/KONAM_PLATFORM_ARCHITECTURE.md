# Konam Ecosystem — Platform Architecture

**Status:** Proposed ecosystem architecture baseline; documentation only  
**Version:** 1.0  
**Authority:** Subordinate to existing approved project specifications and ADRs  
**Primary references:** [Technical Architecture](TECHNICAL_ARCHITECTURE.md), [Cross-Repository Integration Specification](CROSS_REPOSITORY_INTEGRATION_SPECIFICATION.md), Workflow Gateway ADR-001/ADR-002

## 1. Purpose

Define the logical architecture and repository responsibility boundaries for the Konam ecosystem. This document consolidates the ecosystem view; it does not replace detailed service specifications, API contracts, threat models, database designs or project-specific backlogs.

Where a project-specific approved specification is more detailed, that specification remains authoritative. Conflicts must be resolved through a recorded architecture decision before implementation.

## 2. Architecture principles

- Modular platform before microservices.
- Explicit ownership for every authoritative record and decision.
- Versioned APIs and adapter contracts across repository boundaries.
- Tenant identity and permissions are validated by the platform, never trusted from caller-supplied identifiers.
- No direct, ungoverned execution of external tools or workflows.
- Model and workflow-engine providers are replaceable.
- Each product owns its user experience and product-specific domain data.
- Shared infrastructure owns platform identity, entitlements, capability policy, execution governance, usage and platform audit.
- No cross-tenant retrieval, execution, logging or data access.
- Use asynchronous execution for long-running tasks and connectivity interruption tolerance where appropriate.

## 3. Logical architecture

```mermaid
flowchart TB
  subgraph Products["Independent products and clients"]
    WG["Workflow Gateway application"]
    APP["Sector applications and customer systems"]
    DEV["External developers and integrations"]
  end

  subgraph Edge["External access boundaries"]
    WAPI["Workflow Gateway REST / OpenAPI / MCP adapters"]
    PAPI["Versioned Konam Platform API"]
  end

  subgraph Platform["Konam Automation Platform — governed control plane"]
    ID["Identity, tenants, workspaces and entitlements"]
    ROUTER["Konam Capability Router"]
    MODEL["Model registry and provider adapters"]
    AGENT["Agent and task orchestration"]
    TOOLS["Tool and integration registry"]
    POLICY["Policy, permissions and approvals"]
    WORK["Workflow registry and engine adapters"]
    USAGE["Usage, audit, observability and cost records"]
  end

  subgraph Shared["Shared capability services"]
    RAG["Konam RAG Engine / knowledge service"]
    EXEC["Approved replaceable execution runtime"]
  end

  subgraph External["External providers and customer systems"]
    LLM["Approved model providers"]
    EXT["Customer APIs and business systems"]
  end

  WG --> WAPI
  APP --> PAPI
  DEV --> PAPI
  WAPI --> PAPI
  PAPI --> ID
  ID --> ROUTER
  ROUTER --> MODEL
  ROUTER --> AGENT
  ROUTER --> TOOLS
  ROUTER --> WORK
  ROUTER --> POLICY
  ROUTER --> RAG
  MODEL --> LLM
  TOOLS --> EXT
  WORK --> EXEC
  EXEC --> EXT
  AGENT --> POLICY
  ROUTER --> USAGE
  POLICY --> USAGE
  RAG --> USAGE
```

This is a logical diagram. It does not prescribe one deployment per box or authorize a new service. The actual deployable topology must follow the approved technical architecture, validated cost and operational requirements.

## 4. Responsibility boundaries

### 4.1 Konam Automation Platform / control plane

The control plane is authoritative for:
- Tenant, organisation, workspace, membership and platform identity context.
- Product configuration, versions, entitlements and subscription state.
- Agent identities and grants.
- Model, tool, integration and workflow capability registries.
- Capability assessment and routing policy.
- Authorisation of every consequential capability invocation.
- Approval requests and approval decisions.
- Canonical task/execution state and correlation.
- Platform usage, cost and audit records.
- Secrets references and mediated access to credentials.
- Platform monitoring and administrative controls.

The control plane does not need to own every product's customer content or application-specific records.

### 4.2 Workflow Gateway application

The existing Workflow Gateway repository defines the customer-facing conversational product and external REST/OpenAPI/MCP access boundary.

It owns:
- Conversational user experience.
- User-facing sessions and canonical conversation/message history as specified in the cross-repository integration contract.
- External client adapters and edge request validation.
- Presentation state and user-facing status.
- Forwarding authenticated, scoped requests to the versioned Konam API.

It does not independently own authoritative platform tenant permissions, capability routing, model/provider selection policy, tool permissions, workflow execution supervision, approval policy, platform usage or platform audit.

### 4.3 Konam Capability Router

The Konam Capability Router is an internal logical responsibility, not automatically a separate service. It selects the simplest safe and suitable path:
1. Direct AI reasoning.
2. AI with authorised tools or data access.
3. Existing approved reusable workflow.
4. A governed combination of capabilities.
5. Human approval or a safe refusal/escalation where policy requires it.

An unmatched request does not automatically create or publish a workflow. The router must not bypass entitlement, tenant policy, permission, quota, approval, secrets or audit controls.

### 4.4 Konam RAG Engine

The RAG engine is a candidate shared knowledge service. Its detailed contract must define:
- Tenant and collection isolation.
- Ingestion, parsing and source provenance.
- Retrieval and evidence references.
- Access policy and document-level permissions.
- Retention, deletion and re-indexing.
- Provider/model independence.
- Evaluation and quality measurement.
- Operational limits and failure behaviour.

Until the contract and implementation are reviewed, products must not assume production-ready multi-tenant service guarantees merely from the repository's existence.

### 4.5 Automation execution runtime

Konam owns the engine-neutral execution contract and governance boundary. An execution engine is an implementation choice behind an adapter.

The current Konam technical architecture identifies Activepieces Community Edition as an initial candidate only, subject to technical and commercial licensing validation. The separate `JennyJoshua/universal-automation-engine` repository is an API-first pre-release candidate with useful capabilities, but its README documents important gaps including lack of a general plugin sandbox, hard execution timeout, built-in approval workflow and persistent execution history.

Therefore:
- Do not silently designate Universal Automation Engine as the production runtime.
- Do not silently replace the existing Activepieces candidate.
- Compare candidate engines against the existing engine-neutral adapter contract, licensing, isolation, security, reliability, observability, deployment and cost requirements.
- Record the decision in an ADR and obtain required owner approval before implementation or adoption.

### 4.6 AI Workforce Laboratory and AI Research Factory

`JennyJoshua/AI-Workforce-Laboratory` is a public, zero-budget, GitHub-centred research and experimentation environment. Its AI Research Factory is part of that repository. It must remain separated from production customer infrastructure.

It may produce reviewed research, test fixtures, evaluation methods and proposals. It must not receive production secrets, confidential customer records, school data or personal information. Research outputs are untrusted drafts and require human verification before being used as authoritative platform decisions.

### 4.7 Independent products

Each application retains its own:
- Product scope and release roadmap.
- User experience and domain workflows.
- Application database and data-controller responsibilities.
- Authentication and customer-facing operational requirements, integrated with platform identity only through an approved contract.
- Deployment and production approval gates.
- Security, privacy and retention obligations.

A product may call shared platform APIs, but it must not become dependent on undocumented internal database tables or another repository's private implementation details.

## 5. Data ownership and trust boundaries

| Data / decision | Authoritative owner |
|---|---|
| Platform tenant, workspace, membership and entitlement | Konam control plane |
| Capability and provider registry | Konam control plane |
| Capability routing and policy decision | Konam control plane |
| Approval request and decision | Konam control plane |
| Canonical task and execution status | Konam control plane |
| Platform usage and audit | Konam control plane |
| Gateway conversation and presentation history | Workflow Gateway, per existing integration specification |
| Product-specific records and transactions | Relevant product |
| Knowledge collections and retrieval permissions | RAG service with tenant authority enforced by Konam |
| Provider credentials | Approved secret store / credential mediation boundary; never client-side or in public repositories |

Every cross-repository request must carry verifiable caller identity and correlation metadata. Caller-supplied tenant/workspace IDs are data, not authority. The platform must derive or validate the effective tenant context from authenticated identity and membership.

## 6. Integration contracts

- Workflow Gateway calls a versioned, authenticated Konam platform API.
- Product integrations use documented, versioned external contracts; no direct database sharing by default.
- RAG calls are tenant-scoped and return source/provenance references.
- Model and execution providers are accessed through replaceable adapters.
- Tool execution requires a registered capability, explicit scope, policy decision and auditable invocation.
- Long-running jobs use durable task identifiers, status transitions and idempotency keys.
- API compatibility, deprecation and migration rules must be documented before external developer adoption.

Detailed request lifecycle and current Workflow Gateway/Konam boundaries remain defined in the existing Cross-Repository Integration Specification.

## 7. Security and reliability baseline

Before a multi-customer pilot, demonstrate:
- Tenant isolation across APIs, database access, RAG retrieval, execution, logs and exports.
- Authentication and authorization at every trust boundary.
- Least-privilege service and agent identities.
- Secrets never returned to clients or written to logs.
- Human approval for high-risk, external, financial, destructive or irreversible actions.
- Idempotency, bounded retries, timeouts, cancellation and recoverable execution state.
- Rate limits, quotas and cost controls.
- Audit records for policy decisions, approvals and consequential actions.
- Data retention, export and deletion procedures.
- Backup and recovery for authoritative platform records.
- Security testing and documented incident response.

AI model output, repository content, research reports, issue text and external tool results are untrusted inputs. They cannot grant permissions or override policy.

## 8. Deployment topology

Support the existing strategic direction of managed-hosted and customer-hosted delivery, subject to technical and cost validation.

Start with the smallest supportable deployment topology. Separate components operationally only where there is a clear requirement for independent scaling, security isolation, reliability or release ownership. Do not introduce Kubernetes, dedicated compute or paid managed services merely for architectural appearance.

Customer-hosted deployments must have a documented upgrade, configuration, secrets, backup, support and telemetry model. Customer data must not be copied into shared research repositories.

## 9. Architecture decisions still required

The following must be resolved through evidence-backed ADRs before the corresponding implementation:
- Platform API authentication and service-to-service identity.
- Canonical tenant and workspace model across platform and applications.
- Model provider adapter contract and routing policy.
- Execution engine selection and adapter conformance.
- RAG service API, tenancy and data lifecycle.
- Durable queue/task execution and recovery.
- Secret storage and credential mediation.
- Usage metering and subscription/billing design.
- Managed versus customer-hosted deployment boundaries.
- Data residency, privacy, retention and customer deletion requirements.

## 10. Non-authorisation statement

This document establishes a proposed ecosystem architecture baseline only. It does not authorize new application code, service provisioning, production credentials, public API exposure, paid infrastructure, database migrations, production deployments or changes to existing approved project scope. Each implementation batch must be mapped to the owning repository, existing issues and acceptance criteria, then approved under the applicable project governance.
