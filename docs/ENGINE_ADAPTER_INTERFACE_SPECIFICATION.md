# Engine-Neutral Automation Adapter Interface Specification

**Internal tracking:** P1-009  
**Status:** Proposed Phase 1 architecture specification  
**Version:** 0.1  
**Scope:** Contract and conformance requirements only; no production adapter or engine selection.

## 1. Purpose

Define a stable boundary between the Konam proprietary control plane and one or more replaceable workflow execution engines. Konam owns business intent, tenant authority, capability routing, workflow governance, execution policy, approvals, canonical task state and audit. An execution engine runs an authorised, versioned workflow; it does not become the platform's control plane or problem-solving brain.

This contract is deliberately engine-neutral. Activepieces CE, n8n, Node-RED, Kestra or a custom runtime are candidates only. P1-005, P1-006 and P1-007 remain the evidence and licensing gates. Nothing in this specification selects an engine or authorises production use.

## 2. Design principles and authority

1. **Control plane authority:** Konam creates platform workflow identities, versions, tenant bindings, execution IDs, correlation IDs, idempotency keys, retry policy and approval decisions.
2. **Execution-plane replaceability:** Engine-specific identifiers, statuses, payloads, trigger formats and error codes remain inside the adapter.
3. **Explicit capability negotiation:** The adapter declares verified capabilities and limitations. Unsupported operations fail explicitly; they are never simulated silently.
4. **Asynchronous by default:** Dispatch returns an acknowledgement. Execution completion is observed separately.
5. **At-least-once delivery is assumed:** Dispatch may be retried after timeouts. Idempotency and reconciliation are mandatory to prevent duplicate side effects.
6. **Least privilege:** The adapter receives only the tenant context, workflow inputs and short-lived secret references required for the operation.
7. **Policy before execution:** The adapter cannot grant permissions, approve actions, change entitlements or override Konam policy.
8. **Auditable mapping:** Every platform operation maps to an adapter operation and an opaque engine reference, with correlation preserved.
9. **Portable semantics, honest limits:** The contract standardises common behaviour but does not pretend every engine has identical features or guarantees.

### 2.1 Authority matrix

| Concern | Authority |
|---|---|
| Tenant, workspace, user, service identity and permissions | Konam |
| Workflow product identity, ownership, lifecycle and approved version | Konam |
| Workflow definition storage and canonical version metadata | Konam |
| Engine-specific workflow deployment artefact | Adapter / execution engine |
| Routing, entitlement, risk and approval decisions | Konam |
| Platform execution ID, attempt number, correlation and idempotency | Konam |
| Actual runtime execution and engine-local state | Execution engine, translated by adapter |
| Canonical execution state and customer-facing status | Konam |
| Retry policy and retry authorisation | Konam |
| Engine runtime logs | Execution engine; exposed through adapter with policy filtering |
| Platform audit and usage records | Konam |

## 3. Logical adapter boundary

The adapter is a replaceable implementation of a versioned contract. It may initially be an in-process module or a separately hosted service. This specification does not decide that deployment boundary or require a particular language, protocol, queue or engine.

Required logical operations:

- `getCapabilities`: return contract version, supported operations, feature flags, limits and verified isolation mode.
- `createWorkflow`: create or bind an engine-side workflow resource to a Konam workflow reference.
- `createVersion`: materialise a specific immutable workflow version.
- `validateVersion`: validate the version without activating it.
- `publishVersion`: publish a validated version to the engine's deployable state.
- `activateVersion` / `deactivateVersion`: make a published version eligible or ineligible for execution.
- `registerTrigger` / `updateTrigger` / `removeTrigger`: manage approved trigger bindings.
- `dispatchExecution`: submit an authorised execution attempt and return an acknowledgement.
- `getExecution`: retrieve the latest normalised state for an execution attempt.
- `cancelExecution`: request cancellation; cancellation is not reported as complete until confirmed.
- `retryExecution`: start a new attempt only when Konam has authorised it and the previous attempt is in a retryable terminal state.
- `getExecutionLogs`: retrieve bounded, policy-filtered log events.
- `health`: report adapter connectivity and operational readiness.

An implementation may expose these operations through a local interface, RPC or HTTP. The reference HTTP binding is in [engine-adapter.openapi.yaml](../schemas/engine-adapter/v1/engine-adapter.openapi.yaml).

## 4. Contract identifiers and common envelope

All requests carry:

- `contractVersion`: semantic contract version, currently `1.0`.
- `requestId`: unique ID for this adapter call.
- `correlationId`: stable ID spanning the originating user request and all hand-offs.
- `tenantRef`: opaque Konam tenant reference; not a caller-supplied authority claim.
- `issuedAt`: timezone-aware RFC 3339 timestamp.
- `deadlineAt`: optional timezone-aware deadline.
- `actor`: platform-issued user or service principal reference and authorised scopes.

Workflow references, version references, execution IDs and trigger references are opaque Konam identifiers. Engine-native IDs must never be used as public platform identifiers.

### 4.1 Workflow definition and version

A workflow definition is an engine-neutral logical description owned by Konam. The adapter receives a versioned deployment package or a supported reference to one. It must not rewrite the canonical source definition or silently change its meaning.

A version is immutable after validation/publishing. A change creates a new version. The adapter returns validation findings in a normalised structure with severity, stable code, message, and optional safe location pointer. Raw engine output may be retained only as restricted diagnostic evidence, not as the platform contract.

### 4.2 Trigger registration

A trigger binding includes a Konam trigger reference, workflow/version reference, trigger kind, enabled state, configuration reference and delivery/idempotency expectations. Secret material is never embedded in trigger configuration. The adapter must declare supported trigger kinds and any delivery guarantee limitations.

External trigger events must be authenticated and mapped to a tenant and approved workflow by Konam before dispatch. A trigger endpoint must not be treated as proof of tenant authority.

## 5. Execution contract

### 5.1 Dispatch request

A dispatch request includes:

- platform-generated `executionId` and `attemptNumber`;
- stable `Idempotency-Key` request header for that attempt;
- tenant and workflow/version references;
- validated input payload conforming to the workflow input schema;
- correlation and causation references;
- actor/service principal and granted capability scopes;
- approved secret references, never raw secret values;
- deadline, timeout and resource limits where supported;
- data classification and approval evidence references where applicable.

The adapter must reject missing required fields, invalid schema, unsupported features, invalid tenant context and expired authorisation. It must not infer permission from the workflow definition or model output.

### 5.2 Acknowledgement and asynchronous result

Dispatch returns one of:
- `accepted`: execution was durably accepted and an opaque engine execution reference is available;
- `already_accepted`: the same idempotency key was previously accepted; return the same logical attempt/reference;
- a normalised error with an explicit retry-safety classification.

Acceptance does not mean execution succeeded. Konam records the acknowledgement, then polls or receives an adapter event through a future validated mechanism. Initial implementation planning uses authenticated polling; event push is not required by P1-009.

### 5.3 Normalised execution states

| Platform state | Meaning |
|---|---|
| `ACCEPTED` | Adapter accepted the request |
| `QUEUED` | Waiting for runtime capacity or trigger |
| `RUNNING` | Work is actively executing |
| `WAITING` | Runtime is waiting on an external condition or supported pause |
| `CANCEL_REQUESTED` | Cancellation requested, not yet confirmed |
| `RETRYING` | Konam-authorised next attempt is being created |
| `SUCCEEDED` | Execution completed successfully |
| `FAILED` | Execution ended unsuccessfully |
| `CANCELLED` | Runtime confirms cancellation |
| `TIMED_OUT` | Platform deadline or execution timeout was reached |
| `UNKNOWN` | Adapter returned an unrecognised runtime state; treat as non-terminal diagnostic until reconciled |

The adapter maps engine statuses to these states. Unknown engine statuses map to a safe `UNKNOWN` diagnostic condition and raise an adapter compatibility signal; they must not be guessed as success.

### 5.4 Idempotency and duplicate protection

- The platform generates an idempotency key scoped to tenant, workflow version and execution attempt.
- Repeated dispatch with the same key must not create a second logical attempt or duplicate side effects.
- If the engine cannot provide native idempotency, the adapter must maintain a durable deduplication/reconciliation record before acknowledging acceptance.
- A timeout after dispatch is an uncertain outcome, not proof of failure. Konam queries by idempotency key or adapter reference before issuing a replacement attempt.
- New retries use a new attempt number and idempotency key while retaining the parent execution ID and correlation ID.

### 5.5 Retry ownership

Konam owns retry eligibility, maximum attempts, backoff, deadline, approval and final retry decision. The adapter reports failure classification and whether the engine has already retried internally. Hidden/unbounded engine retries are not permitted. If an engine performs internal retries, the adapter must expose attempt counts and ensure they do not violate Konam's policy.

An adapter must not retry non-idempotent side effects unless the operation is proven safe or a compensating/duplicate-prevention mechanism exists.

### 5.6 Cancellation

Cancellation is a request, not an instantaneous guarantee. The adapter returns whether cancellation was accepted, unsupported or already terminal. Konam retains `CANCEL_REQUESTED` until a subsequent status confirms `CANCELLED` or a terminal race outcome is recorded. The contract must surface engines that cannot reliably stop in-flight work.

## 6. Capability negotiation and portability

At connection/initialisation time the adapter returns a capability document containing:

- supported contract versions and operations;
- workflow definition/versioning and validation support;
- publish/activate/deactivate semantics;
- trigger kinds and delivery guarantees;
- synchronous/asynchronous dispatch and maximum payload sizes;
- status retrieval, cancellation and log retrieval support;
- idempotency and deduplication guarantees;
- retry visibility and internal retry controls;
- secret-reference integration mode;
- tenant isolation mode and evidence status;
- rate limits, concurrency limits and timeout ceilings;
- known limitations and unsupported behaviours.

Capability states are `SUPPORTED`, `LIMITED`, `UNSUPPORTED` or `UNVERIFIED`. `UNVERIFIED` must be treated as unavailable for production policy decisions. A capability is not considered verified merely because an engine vendor claims it.

### 6.1 Minimum conformance profile

A conformant adapter must support capability discovery, workflow/version binding, validation, asynchronous dispatch, idempotency or durable deduplication, status retrieval, normalised errors, correlation propagation, tenant-context enforcement, and bounded logs. Publish/activate, triggers, cancellation, retries and secret-reference support must be explicitly declared; any unsupported capability blocks use cases that depend on it.

### 6.2 Unsupported-feature behaviour

If a workflow requires a capability the selected adapter does not support, Konam must reject the deployment or route the request to another approved capability. It must not silently drop a step, weaken a guarantee, translate to a materially different behaviour or claim success.

Portability is semantic, not absolute. Engine-specific constructs may be used only behind a clearly marked extension boundary with documented portability classification:
- `PORTABLE`: represented by the common contract;
- `ADAPTER_EXTENSION`: supported only by named adapter(s);
- `ENGINE_NATIVE`: tied to one engine and not portable.

## 7. Secrets, identity and tenant isolation

- The adapter authenticates to Konam using a dedicated service identity and narrowly scoped credentials.
- Every call includes a platform-verified tenant context; the adapter must not accept an arbitrary tenant supplied only in workflow input.
- Raw provider credentials, passwords, refresh tokens and signing secrets must not appear in workflow definitions, logs, error messages or API payloads.
- Secret references are opaque, tenant-bound, purpose-bound and short-lived. The adapter obtains secret material only through a separately approved mediation mechanism at execution time.
- The adapter reports whether the runtime supports isolated credentials, tenant-level execution boundaries and secure log separation.
- Konam must not mark an adapter tenant-safe until isolation is tested. Shared-runtime isolation claims require negative cross-tenant tests.
- The adapter must not authorise tools, integrations, network destinations or data access beyond the scopes granted by Konam.

P1-009 defines the contract only. Secret broker implementation, identity provider selection and tenant-isolation proof remain governed by their existing Phase 1 issues and approval gates.

## 8. Normalised errors

Every adapter failure maps to a common error object:

| Code | Meaning | Default retry posture |
|---|---|---|
| `VALIDATION_FAILED` | Definition or input invalid | No |
| `UNSUPPORTED_CAPABILITY` | Required feature not available | No |
| `AUTHENTICATION_FAILED` | Adapter/runtime identity invalid | No; security alert |
| `AUTHORIZATION_DENIED` | Scope or tenant policy denied | No |
| `NOT_FOUND` | Referenced resource absent | No, unless eventual-consistency evidence |
| `CONFLICT` | State/version/idempotency conflict | Reconcile before retry |
| `RATE_LIMITED` | Capacity or quota limit | Yes, bounded by retry-after and policy |
| `TRANSIENT_UNAVAILABLE` | Temporary dependency failure | Yes, bounded |
| `TIMEOUT` | Deadline exceeded or outcome uncertain | Reconcile before retry |
| `EXECUTION_FAILED` | Workflow runtime failed | Policy-dependent |
| `CANCELLED` | Execution cancelled | No |
| `INTERNAL_ERROR` | Unexpected adapter/runtime failure | Policy-dependent |

Error payload fields: stable code, safe message, retryable boolean, outcome-known boolean, optional retry-after seconds, correlation ID, adapter diagnostic reference and sanitised details. Engine-native codes may be included only as opaque diagnostic metadata. Secrets, raw prompts, customer payloads and stack traces must not leak into ordinary error responses.

## 9. Observability and audit

For every operation, preserve request ID, correlation ID, tenant reference, workflow/version reference, execution ID/attempt, adapter identity/version, operation, timestamps, duration, normalised outcome and safe diagnostic reference. Konam records authoritative audit and execution events. The adapter provides bounded logs with pagination/size limits and redaction. Logs are evidence, not the source of platform permission or execution state.

## 10. Versioning and compatibility

- Contract versions use semantic versioning.
- Backward-compatible optional fields and new error details may be added in a minor version.
- Removing/renaming fields, changing state meaning, weakening idempotency or changing required semantics requires a major version.
- Adapters advertise supported contract versions and fail fast on unsupported major versions.
- Conformance fixtures are versioned with the contract.
- Engine upgrades must pass the same adapter conformance suite before being marked compatible.

## 11. Sequence diagrams

### 11.1 Workflow version validation and activation

```mermaid
sequenceDiagram
  participant K as Konam Control Plane
  participant A as Engine Adapter
  participant E as Workflow Engine
  K->>A: createVersion(workflowRef, version, definitionRef)
  A->>E: Create or update engine deployment artefact
  E-->>A: engineWorkflowRef
  A-->>K: Normalised workflow binding
  K->>A: validateVersion(workflowRef, version)
  A->>E: Validate deployment artefact
  E-->>A: Validation findings
  A-->>K: Normalised validation result
  K->>K: Apply policy and approval gates
  K->>A: publishVersion(workflowRef, version)
  A->>E: Publish validated version
  E-->>A: Published reference
  A-->>K: PUBLISHED
  K->>A: activateVersion(workflowRef, version)
  A->>E: Activate version
  E-->>A: Activation result
  A-->>K: ACTIVE
```

### 11.2 Asynchronous execution, status and retry

```mermaid
sequenceDiagram
  participant K as Konam Supervisor
  participant A as Engine Adapter
  participant E as Workflow Engine
  K->>K: Authorise tenant, workflow, scopes and approval
  K->>A: dispatchExecution(executionId, attempt, idempotencyKey)
  A->>E: Submit workflow with deduplication key
  E-->>A: Accepted + opaque engineExecutionRef
  A-->>K: ACCEPTED
  loop Until terminal state or deadline
    K->>A: getExecution(executionId)
    A->>E: Read execution status
    E-->>A: Engine-native status
    A-->>K: Normalised status + safe diagnostics
  end
  alt Retryable failure and policy permits
    K->>K: Check retry budget, idempotency and approval
    K->>A: retryExecution(new attempt, new idempotencyKey)
    A->>E: Submit next attempt
    E-->>A: Accepted
    A-->>K: RETRYING / ACCEPTED
  else Terminal outcome
    K->>K: Persist canonical state and audit event
  end
```

### 11.3 Cancellation

```mermaid
sequenceDiagram
  participant K as Konam API
  participant A as Engine Adapter
  participant E as Workflow Engine
  K->>A: cancelExecution(executionId)
  A->>E: Request cancellation
  E-->>A: Accepted / unsupported / already terminal
  A-->>K: CANCEL_REQUESTED or normalised result
  K->>A: getExecution(executionId)
  A->>E: Confirm state
  E-->>A: Terminal runtime state
  A-->>K: CANCELLED or competing terminal outcome
```

## 12. Known portability limits and unresolved decisions

- Trigger semantics and delivery guarantees differ between engines.
- Some engines cannot cancel running work or expose complete execution logs.
- Native retries may be hidden, nested or not idempotent.
- Tenant isolation may require separate engine instances or external policy enforcement.
- Workflow definitions may contain engine-specific expressions, connectors or state models.
- Secret injection and credential isolation differ by runtime.
- Validation, publish and activation may be one combined engine operation.
- Runtime limits, payload sizes, concurrency and rate limiting vary.

These limitations must be recorded in each adapter's capability report and evaluation evidence. No capability is assumed until tested.

Unresolved: selected engine, deployment topology, adapter language, transport, queue/event mechanism, secret broker, concrete timeout/retry defaults and production isolation model. Resolve only through existing validation issues and later approved implementation planning.

## 13. Acceptance mapping to P1-009

| P1-009 acceptance criterion | Evidence in this specification |
|---|---|
| Interface specification and sequence diagrams | Sections 3–5 and 11 |
| Engine-specific concepts do not leak into core APIs | Sections 2–4 and opaque reference rules |
| Asynchronous execution and correlation IDs defined | Sections 4–5 and 11.2 |
| Errors and retries normalised | Sections 5.5 and 8 |
| Adapter conformance tests specified | Companion [conformance test specification](ENGINE_ADAPTER_CONFORMANCE_TEST_SPECIFICATION.md) |
| Portability limitations explicit | Sections 6.2 and 12 |

## 14. Scope and approval boundary

This is a Phase 1 architecture deliverable only. It does not implement an adapter, choose or install an engine, create production API endpoints, provision infrastructure, authorise paid services, deploy workflows, migrate a database, process customer data or enable autonomous high-risk actions. Any implementation, engine adoption or production use remains subject to the relevant validation issues and explicit owner approvals.
