# Engine-Neutral Automation Adapter Interface Specification

**Work item:** P1-009 — Engine-Neutral Automation Interface  
**Status:** Phase 1 architecture specification; implementation not authorised  
**Version:** 0.1  
**Owner:** Konam Automation Platform  
**Related decisions:** ADR-003, ADR-004, ADR-013, ADR-016  
**Related work:** P1-002, P1-005, P1-006, P1-007, P1-032

> This document defines a vendor-neutral boundary between Konam's proprietary control plane and replaceable workflow execution engines. It is a logical contract, not a commitment to a specific engine, SDK, transport, deployment topology or production implementation.

## 1. Purpose and design principles

Konam owns the customer, policy and governance experience. A workflow engine is an execution component selected and supervised by Konam; it is not the platform's identity authority, capability router, customer API, workflow catalogue or source of commercial entitlements.

The adapter boundary must:

1. Keep engine-specific APIs, identifiers, payloads, states and errors out of Konam's core product contracts.
2. Permit more than one engine adapter and support migration or coexistence without changing customer-facing APIs.
3. Keep workflow definitions and versions under Konam governance, with an explicit mapping to engine-side artefacts.
4. Preserve tenant context, least privilege, approval gates, auditability and secrets mediation.
5. Support asynchronous, long-running executions with correlation, idempotency, cancellation and recovery semantics.
6. Make capability gaps explicit. The adapter must not silently pretend an unsupported feature is available.
7. Keep engine selection conditional on technical, operational, security and licensing evidence.

**AI-first, workflow-second:** the Konam Capability Router decides whether a request needs a reusable workflow. The adapter is used only after Konam has selected and authorised a workflow path. Direct AI reasoning and authorised tool use do not need to be forced through a workflow engine.

## 2. Scope and non-goals

### In scope

- Logical adapter responsibilities and operation groups.
- Engine capability discovery and negotiation.
- Workflow definition/version lifecycle mapping.
- Trigger registration and lifecycle.
- Execution dispatch, status, cancellation and controlled retry.
- Normalised asynchronous states, errors, logs and correlation.
- Tenant/security context and secret-reference handling.
- Versioning, portability limits and conformance-test requirements.

### Out of scope

- Selecting or purchasing an engine.
- Implementing a production adapter or connecting a live engine.
- Defining final HTTP paths, authentication provider, SDK, queue technology or deployment topology.
- Defining the full workflow authoring experience or marketplace.
- Giving an engine authority over Konam users, workspaces, entitlements, approvals or audit.
- Allowing an engine to call Gateway directly or expose its native API to customers.

## 3. Architectural boundary

The control plane invokes an engine only through a Konam-owned adapter interface.

```mermaid
flowchart LR
  CR[Konam Capability Router] --> POL[Policy and approval checks]
  POL --> SUP[Execution supervisor]
  SUP --> AD[Engine adapter interface]
  AD --> E1[Engine adapter A]
  AD --> E2[Engine adapter B]
  E1 --> R1[Workflow engine A]
  E2 --> R2[Workflow engine B]
  SUP --> DB[(Konam task and execution records)]
  AD --> AUD[Konam audit and usage]
```

The boxes are logical responsibilities and do not require separate microservices. The Konam execution supervisor remains authoritative for task state, dispatch policy, retry decisions, cancellation requests and reconciliation. An adapter translates between the stable Konam contract and one engine's native interface.

Workflow Gateway submits customer requests to the Konam platform API. It does not call an engine adapter or engine API directly. See the [Cross-Repository Integration Architecture Specification](CROSS_REPOSITORY_INTEGRATION_SPECIFICATION.md).

### 3.1 Authority allocation

| Concern | Authority |
|---|---|
| User, workspace, membership, role and entitlement | Konam control plane |
| Capability assessment and workflow selection | Konam Capability Router |
| Workflow product identity, ownership, version and availability | Konam workflow registry |
| Approval policy and approval decision | Konam |
| Canonical task/execution ID and lifecycle | Konam execution supervisor |
| Engine-specific workflow/run IDs and native payloads | Adapter-private mapping |
| Actual step scheduling and execution | Selected engine |
| Canonical audit, usage and customer-visible status | Konam |
| Native engine logs and diagnostics | Engine, retrieved and filtered through adapter |

An engine's project, folder, workspace, account or credential model must not be assumed to be equivalent to Konam tenancy or authorisation.

## 4. Core domain identifiers and context

The adapter contract uses Konam-owned identifiers:

- `workflow_id`: stable Konam identity for a reusable workflow product.
- `workflow_version_id`: immutable Konam identity for a specific approved workflow version.
- `engine_binding_id`: Konam-controlled reference to the adapter/engine installation or runtime binding.
- `konam_execution_id`: canonical execution identity created by Konam before dispatch.
- `engine_execution_ref`: opaque, adapter-private native execution reference.
- `correlation_id`: end-to-end trace identifier propagated across Gateway, Konam, adapter and engine.
- `idempotency_key`: unique key for a client or supervisor operation whose duplicate must not create a second side effect.
- `workspace_id`: trusted tenant context resolved by Konam, never accepted as authority solely because it appears in an untrusted payload.

Every operation must carry a validated execution context containing the principal/service identity, workspace, granted scopes, policy decision reference, correlation ID and applicable deadline. The adapter receives only the minimum context needed to perform its operation.

## 5. Logical adapter contract

The following operation groups define required semantics. They do not prescribe HTTP endpoints or programming-language method names.

| Operation group | Required behaviour |
|---|---|
| Discover capabilities | Report supported features, limits, execution modes and known constraints for this adapter/runtime version. |
| Register or update workflow version | Create or update the engine-side representation for a specific immutable Konam workflow version; return an opaque mapping reference. |
| Validate workflow version | Validate that the engine can accept the definition and required configuration; return structured errors and warnings. |
| Publish/activate | Make an approved version executable or enable an authorised trigger. Must be idempotent. |
| Deactivate/archive | Stop new invocations while preserving required execution history and safe handling of in-flight work. |
| Register/unregister trigger | Create, update, pause or remove a trigger binding without exposing native trigger details to core APIs. |
| Dispatch execution | Start an execution for a Konam execution ID using a validated input envelope and idempotency key. |
| Retrieve execution status | Return a normalised state, timestamps, safe result metadata and engine reference. |
| Cancel execution | Request cancellation and report whether it was accepted, completed, unsupported or not possible in the current state. |
| Request retry | Execute only when explicitly authorised by Konam policy and safe under idempotency/retry rules. |
| Retrieve logs/diagnostics | Return bounded, redacted, permission-filtered diagnostics with pagination or cursor semantics. |
| Health/readiness | Report adapter connectivity and runtime readiness without leaking secrets or infrastructure details. |

An adapter may implement optional operations only when it advertises the corresponding capability. Core product logic must not call native engine endpoints around the adapter.

### 5.1 Workflow definition envelope

Konam stores the canonical, versioned workflow definition and passes a validated representation to the adapter. The adapter may transform it into an engine-specific format, but that transformation must be deterministic and versioned.

Logical fields:

- Konam workflow and immutable version identifiers.
- Definition format identifier and schema version.
- Input and output contracts.
- Trigger declarations, if any.
- Required capability declarations.
- Data classification and required permissions.
- Timeout and resource hints.
- Idempotency and retry policy references.
- Secret references (never secret values).
- Approval requirements and policy references.
- Definition integrity digest.

Engine-specific JSON, node IDs, step IDs and native connection identifiers remain inside the adapter mapping. If an engine cannot represent a required semantic, validation must return an explicit unsupported-capability result.

### 5.2 Execution request envelope

A dispatch request contains:

- `konam_execution_id` and `workflow_version_id`.
- `engine_binding_id`.
- Validated input data or opaque, authorised data references.
- `workspace_id` and scoped service identity context.
- `correlation_id` and `idempotency_key`.
- Deadline/timeout and cancellation policy.
- Secret references resolved through an approved mediation path.
- A policy/approval decision reference where applicable.

The adapter must reject malformed, expired, unauthorised or duplicate requests safely. It must not infer approval from the presence of an approval reference; Konam validates that the reference is current and applicable before dispatch. The top-level `workspace_id` must match the trusted `context.workspace_id`; reject any mismatch.


### 5.3 Contract payload schemas

The companion [JSON Schema bundle](schemas/engine-adapter-contract-v0.1.schema.json) defines machine-readable payload shapes for capability documents, workflow-version registration, execution context, dispatch requests and acknowledgements, execution status, and normalised adapter errors.

The schemas are versioned planning contracts. They deliberately do not define final HTTP routes, authentication headers, callback transport or an OpenAPI document; those are implementation-level choices. Schema validation must be performed after Konam has authenticated the caller and resolved the trusted workspace context. The adapter must never treat a JSON field as proof of identity, permission or approval.


## 6. Capability negotiation and unsupported features

Each adapter advertises a versioned capability document. At minimum it reports:

- Supported lifecycle operations.
- Supported trigger categories and trigger-management operations.
- Synchronous and/or asynchronous execution support.
- Status granularity and event/log retrieval support.
- Cancellation semantics (strong, best-effort, unsupported).
- Retry/replay semantics and idempotency guarantees.
- Input/output size limits and timeout limits.
- Secret-reference integration support.
- Concurrency and rate-limit information where known.
- Multi-tenant isolation characteristics and limitations.
- Export/import and portability characteristics.
- Adapter version, supported engine versions and deprecation status.

Capability values should distinguish **native**, **adapter-emulated**, **limited**, and **unsupported**. An emulated feature must document its limitations and additional failure modes.

Before workflow publication or dispatch, Konam validates that the workflow's required capabilities are satisfied by the selected binding. If not, Konam must choose another eligible binding, request a justified change, or return a clear unsupported-capability outcome. It must never silently downgrade a security, approval, durability or data-handling guarantee.

### 6.1 Tenant isolation

The adapter must state how isolation is achieved and tested: separate engine instances, separate credentials/accounts, engine-native partitions, or Konam-enforced mediation. A label such as project/workspace is not proof of isolation.

P1-005's preliminary Activepieces CE assessment identifies native Projects/multi-tenancy as a paid-plan limitation and runtime isolation tests as outstanding. Therefore, no architecture may assume that Activepieces CE provides Konam's tenant boundary. The eventual strategy may require Konam-enforced isolation, separate runtime instances, or another validated approach. This specification does not select one.

## 7. Workflow lifecycle mapping

Konam's workflow registry remains the source of truth for lifecycle and customer availability. The adapter maps only the engine-side state needed to perform execution.

| Konam lifecycle intent | Adapter operation | Required outcome |
|---|---|---|
| Draft version prepared | Register/update | Engine representation stored but not customer-executable |
| Validate | Validate | Structured pass/fail, warnings and unsupported features |
| Approved for activation | Publish/activate | Version enabled only after Konam approval and policy checks |
| Pause availability | Deactivate/pause trigger | No new dispatches or trigger starts; in-flight policy is explicit |
| Retire version | Deactivate/archive | No new executions; history remains retrievable per retention policy |

A successful engine publish must not itself make a workflow commercially available. Konam controls lifecycle, entitlements and customer visibility.

## 8. Asynchronous execution and state model

Dispatch is asynchronous by default. The adapter acknowledges acceptance and returns an engine reference; Konam retains the canonical execution ID and state. If a specific adapter supports synchronous completion, the response is still normalised into the same execution record model.

Recommended normalised states:

- `ACCEPTED`: Konam accepted the request; dispatch may not yet have occurred.
- `QUEUED`: accepted by the engine/runtime and waiting to start.
- `RUNNING`: work is actively executing.
- `WAITING_EXTERNAL`: execution is paused on an external event or callback.
- `SUCCEEDED`: execution completed successfully and passed required output validation.
- `FAILED`: execution ended unsuccessfully.
- `CANCEL_REQUESTED`: Konam requested cancellation; completion is not yet confirmed.
- `CANCELLED`: cancellation is confirmed.
- `TIMED_OUT`: the applicable deadline expired and the final outcome is known or safely reconciled.
- `REQUIRES_ATTENTION`: adapter/engine state cannot be reconciled automatically and needs operator intervention.

Approval waiting is a Konam policy state, not an engine-owned approval authority. Konam may expose `AWAITING_APPROVAL` in its broader task lifecycle while the engine has not yet been dispatched or has been safely paused.

### 8.1 Sequence: dispatch and completion

```mermaid
sequenceDiagram
  participant CR as Capability Router
  participant S as Konam Execution Supervisor
  participant A as Engine Adapter
  participant E as Workflow Engine
  CR->>S: Authorised workflow request
  S->>S: Create canonical execution and idempotency record
  S->>A: Dispatch(execution_id, version, context)
  A->>E: Translate and submit native run
  E-->>A: Accepted(native execution reference)
  A-->>S: Normalised acknowledgement
  S-->>CR: Accepted(canonical execution_id)
  E-->>A: Native completion/status
  A-->>S: Normalised status and safe result reference
  S->>S: Validate result, update canonical state and audit
  S-->>CR: Final execution outcome
```

### 8.2 Correlation and reconciliation

Every hand-off carries the same correlation ID. The adapter stores a durable mapping between the Konam execution ID and native engine reference. If the adapter times out after the engine may have accepted a dispatch, it must query/reconcile using the idempotency key or a supported lookup operation before attempting another dispatch. It must not blindly resubmit.

The supervisor periodically reconciles executions that remain in non-terminal states beyond expected thresholds. A lost callback must not make the canonical execution disappear.

## 9. Idempotency, retry and cancellation

- Dispatch, workflow registration, activation and trigger registration must be idempotent for a supplied key or stable operation identity.
- Duplicate dispatch requests for the same Konam execution ID must return the existing mapping/result, not start a second run.
- Retry decisions belong to Konam policy/supervision. Engine-native automatic retries must be disabled, constrained or represented so they cannot bypass Konam's retry budget and audit.
- Retries of side-effecting steps require idempotency/deduplication or explicit confirmation that repeating the action is safe.
- Retry metadata records attempt number, reason, actor/system policy, next delay and prior execution reference.
- Cancellation is best-effort unless the adapter advertises stronger guarantees. The result must distinguish cancellation requested from cancellation confirmed.
- A terminal success received after a cancellation request must be reconciled and audited rather than overwritten as cancelled.

## 10. Error model

Errors returned by adapters use a stable Konam category plus a safe diagnostic reference.

| Category | Meaning | Default handling |
|---|---|---|
| `VALIDATION_ERROR` | Definition or input does not satisfy contract | Do not retry without correction |
| `UNSUPPORTED_CAPABILITY` | Required feature unavailable | Try another eligible binding or fail clearly |
| `AUTHENTICATION_ERROR` | Adapter/runtime credentials rejected | Stop; alert operator; do not retry repeatedly |
| `AUTHORIZATION_ERROR` | Operation not permitted | Stop and audit |
| `RATE_LIMITED` | Engine/adapter limit reached | Bounded backoff if deadline permits |
| `TRANSIENT_UNAVAILABLE` | Temporary network/runtime failure | Bounded retry with jitter and idempotency |
| `TIMEOUT` | Operation exceeded deadline | Reconcile before retry |
| `EXECUTION_FAILED` | Workflow ran and failed | Apply workflow-specific retry/fallback policy |
| `CANCEL_UNSUPPORTED` | Runtime cannot cancel this execution | Report honestly; apply containment policy |
| `STATE_UNRECONCILED` | Native state cannot be mapped safely | Mark requires-attention and alert |
| `INTERNAL_ADAPTER_ERROR` | Adapter defect or unexpected response | Fail safely; retain redacted diagnostics |

Raw engine errors may be retained in restricted diagnostics, but customer-facing messages must be normalised and must not expose secrets, internal hostnames, native credentials or sensitive payloads.

## 11. Secrets, identity and security

- Konam resolves the authenticated user, workspace, entitlements, permissions and approval state before dispatch.
- Adapters authenticate to their configured runtime using a least-privilege service identity.
- Workflows receive secret references or short-lived scoped credentials through a controlled mediation mechanism; the adapter must not put plaintext secrets in workflow definitions, logs, error messages or ordinary execution metadata.
- Secret retrieval is tenant-scoped, purpose-limited, audited and time-bounded.
- Engine credentials are stored in a Konam-governed secret system or a separately approved customer-hosted secret boundary; this document does not select a provider.
- Engine webhooks/callbacks must be authenticated, integrity-protected, replay-resistant and correlated to a known execution.
- Inputs and outputs are untrusted. Apply schema validation, size limits, content handling and redaction.
- Adapter and engine network access should be allow-listed where practical; arbitrary outbound destinations require separate policy.
- A compromised or unavailable engine must not be able to alter Konam identity, entitlements, approval records or canonical audit history.

## 12. Results, logs and observability

The adapter returns structured result metadata and opaque result references. Konam validates the result against the workflow output contract before marking the task successful.

Logs and diagnostics must be:
- bounded by size and time range;
- paginated/cursor-based for large histories;
- redacted for secrets and sensitive data;
- filtered according to tenant and operator permissions;
- correlated with Konam execution and trace IDs;
- retained according to Konam policy, not an engine's default retention alone.

Konam records canonical lifecycle transitions, retry decisions, approval references, dispatch outcomes and adapter health. Engine logs supplement but do not replace Konam audit records.

## 13. Versioning and compatibility

- Version the adapter contract independently from each adapter implementation.
- Every adapter declares supported contract versions and engine release ranges.
- Changes to required fields, state semantics, idempotency guarantees or security behaviour require a new compatible contract version or a documented migration.
- Engine-native IDs and schemas must never become public Konam identifiers.
- Workflow versions are immutable once approved for execution; updates create a new Konam workflow version.
- Deprecate adapter capabilities explicitly and provide a compatibility window where practical.
- Unknown fields should be handled according to a documented forward-compatibility policy; unknown states must not be treated as success.

## 14. Portability and lock-in controls

The interface reduces coupling but cannot make all workflow definitions portable. Portability depends on connector availability, trigger semantics, data mapping, code steps, scheduling, concurrency, transaction behaviour, retries, credentials, and engine-specific features.

Each adapter must maintain a portability report identifying:
- features represented directly in the neutral workflow contract;
- features requiring transformation or emulation;
- features that cannot be moved;
- external dependencies and proprietary connectors;
- export/import limitations and expected migration effort.

A workflow using a non-portable capability may still be accepted when the owner/product policy justifies it, but the limitation must be recorded before publication. No engine-specific syntax may leak into the customer-facing Gateway or core Konam product API.

## 15. Adapter conformance test specification

Every adapter must pass a common conformance suite before it can be approved for a non-production prototype or later production use. Test fixtures must be synthetic.

| Test area | Minimum test |
|---|---|
| Contract/version | Correct negotiation; reject unsupported contract versions |
| Workflow lifecycle | Register, validate, activate, deactivate and archive mapping |
| Capability gaps | Reject unsupported trigger, secret or execution guarantees explicitly |
| Tenant context | Attempt cross-workspace access and prove denial at every reachable boundary |
| Least privilege | Verify adapter identity cannot administer unrelated tenants or platform policy |
| Dispatch/idempotency | Duplicate request produces one execution only |
| Async state | Queued, running, terminal and unknown states map correctly |
| Recovery | Adapter timeout after engine acceptance reconciles without duplicate dispatch |
| Retry safety | Transient retry bounded; non-idempotent side effect is not repeated blindly |
| Cancellation | Requested and confirmed outcomes distinguished |
| Error mapping | Authentication, authorisation, rate-limit, validation and runtime errors normalised |
| Secrets | No plaintext secret in definition, request log, response, exception or trace |
| Logs/results | Pagination, redaction, tenant filtering and output schema validation |
| Callback security | Invalid signature, replay and unknown execution are rejected |
| Resource limits | Timeout, concurrency, payload and rate limits enforced |
| Upgrade compatibility | Adapter/engine version change preserves or explicitly rejects contract behaviour |
| Backup/restore | Engine binding and Konam mapping can be reconciled after a controlled restore |

Conformance results must include adapter version, engine release, test environment, evidence, failures, limitations and reviewer. Passing this suite does not itself authorise production deployment.

## 16. Initial adapter lifecycle and approval gates

1. Register an adapter implementation as a proposed, non-enabled capability.
2. Review its contract version, supported engine releases, security model, licensing status and isolation model.
3. Run the conformance suite in a controlled non-production environment.
4. Record capability gaps, portability limitations, operational burden and recovery evidence.
5. Obtain the applicable owner approval before enabling a prototype binding.
6. Require separate owner approval for production use, paid services, customer data, migrations or material scope changes.

The Phase 1 work defines the interface and tests only. It does not enable an engine, create an adapter implementation or authorise a deployment.

## 17. Open decisions

The following remain unresolved and must not be inferred from this specification:

- Initial engine and exact pinned release.
- Adapter transport and implementation language.
- Whether adapters run in-process, as a service, or in customer-hosted agents.
- Tenant isolation strategy for each engine and deployment mode.
- Secret manager and credential mediation implementation.
- Callback transport and event delivery mechanism.
- Exact contract serialization and endpoint/method names.
- Operational SLOs, concurrency limits and resource budgets.
- Licensing/commercial clearance and any engine-specific restrictions.

P1-005, P1-006 and P1-007 evidence must be considered before an engine prototype or selection. In particular, Activepieces CE's documented Projects/multi-tenancy limitation and uncompleted runtime tests remain material constraints.

## 18. Acceptance criteria traceability

| P1-009 acceptance criterion | Specification section |
|---|---|
| Interface specification and sequence diagrams exist | Sections 3, 5, 8 |
| Machine-readable adapter payload schemas exist | Section 5.3 and companion JSON Schema bundle |
| Engine-specific concepts do not leak into core product APIs | Sections 3–5, 13, 14 |
| Asynchronous execution and correlation IDs are defined | Sections 4, 8 |
| Errors and retries are normalised | Sections 9, 10 |
| Adapter conformance tests are specified | Section 15 |
| Portability limitations are explicit | Sections 6, 14, 17 |

## 19. Governance statement

This document is a Phase 1 architecture deliverable for P1-009. It does not select an engine, implement an adapter, change the approved 32-issue backlog, add a new Phase 1 deliverable, authorise spending, create production credentials, deploy infrastructure, process live customer data, run migrations or authorise production use. The existing approval gates remain in force.
