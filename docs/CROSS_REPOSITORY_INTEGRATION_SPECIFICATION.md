# Cross-Repository Integration Architecture Specification

> **Status:** Owner-confirmed integration defaults; proposed architecture baseline. Documentation only. This specification does not authorise application implementation, public API exposure, infrastructure provisioning, paid services, production credentials, database migrations or deployment.
>
> **Repositories:** [Konam Automation Platform](https://github.com/Konam-Automation-Platform/automation-business-control-centre) and [Workflow Gateway](https://github.com/Konam-Automation-Platform/workflow-gateway).

## 1. Purpose

This document defines the proposed responsibility boundary and integration contract between the Workflow Gateway application and the Konam Automation Platform.

The two repositories are components of one intended product ecosystem, but they remain independently versioned and managed. The objective is to prevent duplicated orchestration, identity, workflow execution, tenant governance, approval and audit systems.

The governing product principle is **AI-first, workflow-second**: use direct AI reasoning when it is sufficient; add authorised tools when external data or actions are required; use reusable workflows when repeatability and operational controls justify them.

## 2. Terminology: distinguish the product from the routing capability

The name “Workflow Gateway” is currently used in two related senses. This specification separates them:

1. **Workflow Gateway application (this repository):** the customer-facing conversational product, user experience and external access boundary.
2. **Konam Capability Router (proposed logical name):** the internal Konam capability-assessment and routing responsibility that selects direct AI, tools, existing workflows or a governed combination.

“Konam Capability Router” is a clarifying architectural term, not a decision to create a separate microservice. It may initially be implemented as modules within existing Konam platform services. The product/repository name Workflow Gateway is unchanged.

The Workflow Gateway application submits requests to Konam and presents results. It must not independently recreate Konam's authoritative capability routing, workflow registry, execution supervisor, tenant policy or approval engine.

## 3. System context and request path

```mermaid
flowchart TD
  U[Customer or external AI client] --> W[Workflow Gateway application]
  W -->|Authenticated, scoped request| K[Konam platform API]
  K --> I[Konam Capability Router]
  I --> A[Direct AI model adapter]
  I --> T[Authorised tool and integration adapters]
  I --> E[Reusable workflow registry and engine adapter]
  I --> P[Policy, entitlement and approval services]
  A --> K
  T --> K
  E --> K
  P --> K
  K -->|Task state, result, events| W
  W --> U
  K --> D[(Konam platform records and audit)]
```

This is a logical architecture, not a deployment diagram. It does not require separate services for each box.

### 3.1 Standard request lifecycle

1. A user or external assistant submits a goal to Workflow Gateway.
2. Workflow Gateway authenticates the caller at its boundary and obtains/forwards an appropriately scoped, verifiable identity context to Konam.
3. Konam validates the principal, workspace membership, entitlements, scopes, request limits and policy. Caller-supplied workspace or organisation identifiers are not authority.
4. Konam creates or accepts an idempotent request and returns an acknowledgement with a platform request ID and correlation ID.
5. Konam's Capability Router assesses whether direct AI, AI with tools, an existing workflow, or a combined plan is the simplest safe and suitable route.
6. Konam independently authorises each consequential capability and step. If approval is required, execution pauses in an awaiting-approval state.
7. Konam supervises execution, records authoritative task state and audit events, and makes progress/result information available to Workflow Gateway.
8. Workflow Gateway presents the status, any approval request, and the final response or structured result to the caller.

A request may be completed directly by a model without invoking any workflow. An unmatched request must not automatically create or publish a workflow.

## 4. Responsibility and authority boundary

| Capability | Authoritative owner | Workflow Gateway responsibility |
|---|---|---|
| Customer conversational UI | Workflow Gateway | Own and operate the experience |
| External REST/OpenAPI and inbound MCP edge adapters | Workflow Gateway | Authenticate at the edge, validate contracts, forward authorised requests |
| Principal and workspace authority | Konam identity/control plane | Present authenticated identity; never invent or elevate tenant context |
| Membership, roles and entitlements | Konam | Display permitted account information |
| Capability assessment and routing decision | Konam | Submit goal and permitted preferences; display safe explanation |
| Model/provider registry and selection policy | Konam | No independent authoritative registry or provider routing |
| Tool/integration registry and permissions | Konam | No direct ungoverned tool execution |
| Reusable workflow registry and lifecycle | Konam | Display only capabilities returned as visible/available |
| Workflow execution, retries and cancellation state | Konam | Submit commands and display authoritative status |
| Approval policy and approval decision record | Konam | Present approval details and submit the authenticated user's decision |
| Canonical task/execution records | Konam | Retain only UI/session data needed for the experience |
| Platform audit and usage records | Konam | Forward correlation and client context; do not replace platform audit |
| User-facing presentation state | Workflow Gateway | Own transient UI state and display preferences |

### 4.1 Data ownership clarification

Konam is authoritative for workspace identity, permissions, entitlements, routing decisions, capability invocations, approvals, execution state, usage and platform audit.

Workflow Gateway may maintain UI-specific session and presentation data. Workflow Gateway owns canonical customer conversation and message history. Konam owns canonical task, execution, approval, usage and platform audit records, and should retain only the minimum task context or references needed to execute and govern the request. Do not create duplicate canonical conversation histories by default. If conversation content is stored by both systems for a justified reason, define a single source of truth, synchronisation rules, retention, export and deletion behaviour first.

## 5. Interface layers

There are two distinct API boundaries.

### 5.1 External client to Workflow Gateway

The public REST/OpenAPI and inbound MCP interfaces belong at the Workflow Gateway application boundary for this product. They provide stable customer/agent-facing contracts and must not expose internal engine identifiers, provider secrets, database structures or privileged platform operations.

External clients must receive only the capabilities and operations their authenticated principal is entitled to discover and invoke. MCP tools and REST operations are interface adapters, not separate execution systems.

### 5.2 Workflow Gateway to Konam

Workflow Gateway calls a versioned, authenticated Konam platform API. This is a platform-to-application integration contract, not a second public workflow API.

The initial logical operation set is:

| Operation | Purpose |
|---|---|
| Submit problem-solving request | Send a goal, permitted context, attachment references and request options |
| Retrieve request/task | Read authoritative state and safe result metadata |
| Retrieve request events | Obtain ordered progress and approval-state changes |
| Cancel request | Request cancellation where the current state and policy permit |
| Submit approval decision | Submit an authenticated decision for a specific pending approval |
| Discover available capabilities (where needed) | Retrieve permission-filtered capability summaries for UI display |

Exact URL paths, HTTP methods, schemas and transport choices are to be defined in the implementation contract/OpenAPI work. This document defines the boundary and semantics, not a final endpoint naming commitment.

### 5.3 Proposed request envelope

A request should carry, as applicable:

- A client-generated idempotency key.
- A client request/reference ID.
- The user's goal and explicitly supplied constraints.
- Conversation reference and only the context needed for the task.
- Opaque, permission-checked attachment references.
- Optional user preferences, such as response format or a permitted model preference.
- A requested response mode and locale where relevant.
- Trace/correlation context.

The authenticated principal, authorised workspace and granted scopes must be derived from validated identity and membership, not trusted from arbitrary request fields. User preferences never override platform policy, entitlement, capability availability, safety requirements or approval gates.

### 5.4 Acknowledgement and asynchronous execution

Long-running or multi-step work must be asynchronous. The submit operation should return an acknowledgement containing:

- A Konam-generated request/task ID.
- A correlation ID.
- The initial state (normally queued or accepted).
- A status resource reference.
- A creation timestamp.

The acknowledgement means the request was accepted for processing, not that the task succeeded. Workflow Gateway must not report completion until Konam returns a terminal success state and result.

### 5.5 Task state model

The shared external state vocabulary should include:

- `accepted` or `queued`
- `running`
- `awaiting_approval`
- `succeeded`
- `failed`
- `cancel_requested` (if supported)
- `cancelled`
- `timed_out`

Konam owns state transitions. Workflow Gateway displays them and must not independently mark a task successful, failed or approved.

### 5.6 Progress and event delivery

**Confirmed planning default:** begin with authenticated status polling. Evaluate server-sent events only when user experience or scale justifies them; defer webhooks until a concrete server-to-server need exists.

Events should include a stable event ID, request ID, correlation ID, event type, sequence or timestamp, and a minimal structured payload. Consumers must tolerate duplicate delivery and out-of-order arrival. Webhooks, if later adopted, require signature verification, replay protection and idempotent handling.

## 6. Identity, tenancy and authorisation

**Confirmed planning default:** Konam is the authoritative platform identity and authorisation boundary. Use OIDC for interactive user authentication and a short-lived, audience-restricted delegated token or equivalent token-exchange pattern for Gateway-to-Konam requests. Keep the represented end-user identity distinct from the Gateway service identity. The concrete identity provider and exact protocol flow remain unselected and require technical validation.
2. Tokens must be short-lived, audience-restricted and limited to required scopes. Browser credentials must not be reused as privileged server credentials.
3. Konam validates issuer, audience, expiry, signature, principal, workspace membership, entitlements and requested scopes on every operation.
4. A workspace ID, organisation ID, role, approval status or entitlement supplied in a JSON body or URL is a selector/reference only; it is never proof of authority.
5. Konam re-authorises at execution time and for every consequential step, including retries and resumed jobs.
6. External client identity, end-user identity and service identity must remain distinguishable in audit records.
7. Revocation, membership removal, token expiry and permission changes must take effect according to centrally enforced policy, including for queued work.
8. The Gateway must not have direct database access to Konam's production data or direct credentials for model providers and workflow engines.

## 7. Approval and high-risk actions

Konam is the authority for approval requirements and approval records.

When Konam returns `awaiting_approval`, Workflow Gateway may display the exact action, scope, relevant context, consequences and expiry to the authorised approver. The decision is sent to Konam with the approval reference and authenticated actor context.

An approval is bound to the specific action, parameters, scope and context shown. Material changes invalidate the approval. A client-side confirmation, model output, tool response, Gateway UI state or external MCP acknowledgement cannot grant permission or bypass Konam policy.

## 8. Files and attachments

- Files are passed by opaque references, not unrestricted public URLs or local filesystem paths.
- Konam must validate that the authenticated principal may access each reference and that the reference is within its validity period.
- Any download capability should use short-lived, scoped access and enforce tenant isolation.
- File size, content type, malware scanning, retention, deletion and data-residency rules must be defined before live customer-file processing.
- Secrets, API keys and provider credentials must never be embedded in prompts, ordinary task payloads or file references.

**Confirmed planning default:** use a tenant-scoped storage abstraction, opaque file references, encryption, short-lived authorised access and malware/content validation before processing. Keep the storage vendor and exact transfer mechanism open until evaluated.

## 9. Idempotency, reliability and error handling

- Submission must support idempotency so network retries do not create duplicate consequential actions.
- Konam generates globally unique task IDs and correlation IDs; Gateway preserves them across UI requests and logs.
- Cancellation is a request, not a guarantee that an already completed external action can be reversed.
- Retries are controlled by Konam, bounded, observable and safe for the action's idempotency characteristics.
- Errors use a stable machine-readable code, safe message, retryability indicator and correlation ID. Internal stack traces, secrets and provider payloads are not returned to clients.
- Gateway must distinguish validation, authentication, authorisation, quota, conflict, timeout, unavailable capability, approval-required and internal-service errors.
- If Konam is unavailable, Gateway reports temporary unavailability and must not silently execute the request through a different, ungoverned provider or engine.

## 10. Security and trust boundaries

- Treat all user content, model output, tool output, files and external agent payloads as untrusted.
- Enforce authentication, authorisation, tenant isolation, rate limits, quotas and input/output limits at the appropriate boundaries.
- Protect against prompt injection, confused-deputy behaviour, replay, cross-tenant references, SSRF, unsafe file handling and duplicate external actions.
- Do not expose internal service credentials, provider API keys, workflow-engine credentials, secrets references or privileged internal endpoints to browsers, prompts or external agents.
- Redact sensitive values from logs. Keep platform audit records append-only or tamper-evident according to the platform audit design.
- Apply data minimisation and defined retention, export and deletion policies.
- Gateway edge checks are defence in depth; Konam remains authoritative for platform authorisation and execution policy.

## 11. Versioning and compatibility

- Version the external Gateway API and the internal Gateway-to-Konam contract independently where their compatibility needs differ.
- Use additive changes where possible; breaking changes require a new major API version or a documented migration window.
- Publish machine-readable schemas and validate requests/responses in CI when implementation begins.
- Maintain backward-compatibility tests between supported Gateway and Konam releases.
- Include a compatibility declaration so a Gateway release can identify the minimum and maximum supported Konam API versions.
- Do not expose engine-specific IDs or provider-specific response structures as stable public contract fields.

## 12. Observability and support

Propagate a correlation ID across Gateway, Konam, model/tool/workflow adapters and any external callbacks. Konam records authoritative routing, policy, approval, usage and execution events. Gateway records edge request handling and UI failures with the same correlation reference.

Logs should avoid unnecessary prompt, file or personal data. Operational dashboards should distinguish Gateway availability from Konam platform availability and from individual provider/engine availability.

## 13. Implementation and validation sequence

This document is a planning baseline. When implementation is separately authorised, the recommended order is:

1. Confirm the ownership boundary and resolve open decisions below.
2. Define and review the machine-readable internal API schema and compatibility policy.
3. Define delegated identity, service identity, workspace resolution and revocation behaviour.
4. Implement a minimal request submission/status path with no consequential external actions.
5. Add event delivery, idempotency, cancellation and stable error mapping.
6. Integrate approval display/decision flow and permission-checked file references.
7. Add REST/MCP edge adapters over the same Konam services.
8. Run cross-repository contract, security, tenant-isolation, failure and compatibility tests before any controlled pilot.

No implementation is authorised by this sequence.

## 14. Acceptance criteria for this architecture baseline

- [x] Separates the Workflow Gateway application/repository from Konam's internal capability-routing responsibility.
- [x] Assigns authoritative ownership for routing, registries, execution, identity, entitlements, approvals and audit to Konam.
- [x] Defines the two API boundaries: external clients to Gateway, and Gateway to Konam.
- [x] Defines the logical request lifecycle, asynchronous task states, progress, result and cancellation semantics.
- [x] Defines identity, tenancy, authorisation and approval trust boundaries.
- [x] Defines idempotency, correlation, error, file-reference and versioning requirements.
- [x] Preserves AI-first, workflow-second and model-/engine-neutral principles.
- [x] Records unresolved decisions and implementation non-authorisation.

These criteria indicate that the proposed architecture document is complete for review; they do not claim that any software implementation or security control exists.

## 15. Confirmed integration defaults and remaining design work

The owner has confirmed the following planning defaults. These establish responsibility and sequencing without selecting vendors, committing to production service levels or authorising implementation.

| Area | Confirmed planning default | Still to validate before implementation |
|---|---|---|
| Identity | Konam is authoritative for platform identity and authorisation. Use OIDC for user authentication and short-lived, audience-restricted delegated tokens or equivalent token exchange for Gateway-to-Konam. Keep user and service identities distinct. | Identity provider, exact grant/token-exchange flow, claims, scopes, revocation and client compatibility. |
| Conversation history | Workflow Gateway owns canonical customer conversation/message history. Konam owns canonical task, execution, approval, usage and audit records; retain only minimum task context/references. | Export, deletion, retention periods, consent and cross-system correlation. |
| API ownership | Konam owns the internal platform API/schema. Workflow Gateway owns external REST/OpenAPI/MCP contracts and translates between them. Version independently. | Exact endpoint paths, schemas, compatibility matrix and generated contract tests. |
| Event delivery | Start with authenticated polling. Add SSE only if justified; defer webhooks until a concrete server-to-server need exists. | Polling intervals, rate limits, freshness and event ordering semantics. |
| Files | Use tenant-scoped storage abstraction, opaque references, encryption, short-lived access and malware/content validation. Keep vendor open. | Storage provider, scanning service, residency, size/type limits, lifecycle and deletion. |
| Deployment | Keep applications independently deployable and communicate through the versioned Konam API. No direct database sharing or mandatory co-deployment. | Environment topology, networking, secrets delivery and supported customer-hosted variants. |
| Availability | Define measurable pilot objectives before live pilot. Initially use bounded timeouts/retries, idempotency and explicit unavailable states; do not promise unvalidated SLAs. | Pilot SLOs, timeout budgets, retry ceilings, recovery and partial-outage behaviour. |
| Retention | Gateway governs conversation retention; Konam governs task/audit retention, with coordinated export/deletion and justified audit retention. | Exact periods, legal obligations, customer controls and deletion propagation. |

These confirmed defaults are architecture decisions for planning, not authorisation to implement, provision infrastructure, expose APIs, process live customer data or incur costs.

### 15.1 Remaining decisions before implementation

1. **Identity provider and exact token flow:** select and validate the concrete provider, claims, scopes, revocation and delegated/service-to-service flow.
2. **Conversation and task retention:** define exact retention periods, customer export/deletion and coordinated deletion semantics.
3. **API contract details:** define endpoint paths, schemas, error envelope, compatibility and version support.
4. **Event semantics:** define polling cadence, limits, ordering and any future SSE criteria.
5. **File implementation:** select storage and scanning components and define residency, size/type limits and lifecycle.
6. **Deployment topology:** validate network, secrets and environment arrangements for independently deployable applications.
7. **Pilot reliability objectives:** define measurable availability, latency, timeout and recovery objectives before any live pilot.

Resolve these through existing architecture governance and approved issue scopes. No technology provider, paid service or production implementation is selected by the defaults above.

## 16. Non-authorisation and change control

This specification does not:

- authorise application code, API exposure, MCP hosting or external client connections;
- select an identity, database, hosting, model or workflow-engine vendor;
- authorise paid services, upgrades or material spend;
- authorise production credentials, live customer data processing or production deployment;
- authorise hosted database migrations or destructive data changes;
- create a new Phase 1 implementation deliverable or alter the approved Konam 32-issue backlog;
- authorise automatic workflow creation, publication or high-risk autonomous actions.

The document is subject to owner review. Changes to approved scope or material architecture require the normal decision and approval process.

## Related documents

- [Konam Technical Architecture](TECHNICAL_ARCHITECTURE.md)
- [Konam Architecture Decision Register](ARCHITECTURE_DECISIONS.md)
- [Konam Project Governance](PROJECT_GOVERNANCE.md)
- [Konam P1-009: Engine-Neutral Automation Interface](https://github.com/Konam-Automation-Platform/automation-business-control-centre/issues/9)
- [Workflow Gateway Technical Architecture](https://github.com/Konam-Automation-Platform/workflow-gateway/blob/main/docs/TECHNICAL_ARCHITECTURE.md)
- [Workflow Gateway Routing and Orchestration Specification](https://github.com/Konam-Automation-Platform/workflow-gateway/blob/main/docs/ROUTING_AND_ORCHESTRATION_SPECIFICATION.md)
- [Workflow Gateway External AI Agent Integration Specification](https://github.com/Konam-Automation-Platform/workflow-gateway/blob/main/docs/EXTERNAL_AI_AGENT_INTEGRATION_SPECIFICATION.md)

## Addendum A: Authentication sequence and trust model (added 2 December 2026)

Following the independent review recorded in Workflow Gateway issue #54 (finding B-01), the provider-neutral authentication sequence, required claims, independent service authentication, user-versus-service audit representation, token lifecycle and the rule that a caller-supplied header is not authentication are specified in section 5 of the [Gateway API Contract](GATEWAY_API_CONTRACT.md). That section is the authoritative statement of the trust model. It does not select an identity provider; open decision 1 remains open.
