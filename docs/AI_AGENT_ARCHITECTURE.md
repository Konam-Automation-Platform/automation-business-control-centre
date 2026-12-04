# AI Agent Architecture

**Work item:** P1-013 — AI Agent Architecture  
**Status:** Phase 1 specification baseline; implementation not authorised  
**Version:** 0.1

## 1. Purpose and design boundary

Define the architecture for bounded AI agents operating within Konam products and platform workflows. An agent is a supervised software identity that can reason, plan, request authorised capabilities and hand deterministic work to the execution plane.

The agent is not an independent authority. It cannot grant itself permissions, choose a tenant, approve its own actions, access raw secrets, or bypass Konam policy. Model output and tool results are untrusted inputs.

This is a design specification only. It authorises no autonomous production agent, live customer data, unrestricted tool access, model-provider purchase or production execution.

## 2. Separation of responsibilities

- **Agent reasoning:** interprets the task, proposes a bounded plan, asks for missing information and evaluates results.
- **Konam Capability Router:** selects permitted AI, tool and workflow capabilities under platform policy. The router is a logical platform capability, not a separate service commitment.
- **Policy/approval layer:** checks identity, tenant, entitlement, capability scope, risk and approval requirements before each consequential action.
- **Tool adapters:** expose typed, least-privilege operations; no arbitrary shell, SQL or unrestricted network tool by default.
- **Execution adapter:** hands deterministic, repeatable or long-running work to the P1-009 engine-neutral workflow interface.
- **Human operator:** resolves ambiguity, approves high-risk actions, handles escalations and can cancel or revoke an agent.

An agent may propose a new workflow assessment when recurring value is demonstrated. It must not automatically create, publish or execute a new workflow.

## 3. Agent identity and authority

Each registered agent has:
- a stable platform agent identifier and version;
- an owning platform/product scope;
- a tenant binding or an explicitly approved platform-wide scope;
- a service principal distinct from the requesting human and the hosting service;
- a declared set of model, tool and workflow capabilities;
- permission grants, risk classification and expiry/revocation state;
- resource budgets and audit configuration.

Authority is derived from a trusted agent registration and policy grants. A prompt, model response, caller-supplied tenant identifier or tool output cannot elevate that authority.

For user-requested work, preserve three distinct identities in audit: the human principal, the agent principal and the service/runtime principal. Re-authorise on every tool call, workflow dispatch, resumed task and retry. Membership removal, token expiry, suspension or revocation must affect queued and resumed work according to central policy.

Detailed roles, grants, approval records and tenant policy are owned by P1-015, P1-018 and P1-021. This specification defines the agent boundary but does not pre-empt those issues.

## 4. Agent lifecycle and task lifecycle

Agent registration lifecycle:

```mermaid
stateDiagram-v2
  [*] --> proposed
  proposed --> reviewed
  reviewed --> enabled: owner approval
  enabled --> suspended: policy or operator action
  suspended --> enabled: reviewed reactivation
  enabled --> retired
  suspended --> retired
```

Task lifecycle:

```mermaid
stateDiagram-v2
  [*] --> received
  received --> planning
  planning --> awaiting_policy
  awaiting_policy --> executing: permitted
  awaiting_policy --> awaiting_approval: approval required
  awaiting_approval --> executing: valid approval
  awaiting_approval --> cancelled: rejected or expired
  executing --> handing_off: deterministic work required
  handing_off --> executing: workflow result returned
  executing --> completed
  executing --> failed
  executing --> escalated
  planning --> escalated
  executing --> cancelled
```

The canonical task state belongs to Konam. The agent may report its local step but cannot set platform task state directly. All transitions require a validated event from the supervisor or execution adapter.

## 5. Request and execution sequence

```mermaid
sequenceDiagram
  actor User
  participant Gateway as Workflow Gateway
  participant K as Konam API / Supervisor
  participant P as Policy and Approval
  participant R as Capability Router
  participant M as Model Adapter
  participant T as Tool Adapter
  participant W as Workflow Adapter
  User->>Gateway: Submit goal and permitted context
  Gateway->>K: Authenticated, idempotent request
  K->>P: Resolve principal, tenant, entitlement and limits
  P-->>K: Policy context
  K->>R: Assess safe handling path
  R->>M: Bounded reasoning request
  M-->>R: Proposed plan / answer
  R->>P: Authorise proposed capability
  P-->>R: Permit, deny or require approval
  alt Tool action permitted
    R->>T: Typed, scoped tool call
    T-->>R: Result and audit reference
  else Human approval required
    R->>P: Create approval request
    P-->>Gateway: Present approval request
    Gateway->>P: Authenticated human decision
  else Deterministic workflow required
    R->>W: Engine-neutral dispatch
    W-->>R: Task reference and result
  end
  R-->>K: Result, trace and usage metadata
  K-->>Gateway: Authoritative task state and result
  Gateway-->>User: Present response
```

The model proposes; policy authorises; the adapter executes; Konam records state. The supervisor validates every hand-off and rejects unregistered or malformed tool calls.

## 6. Planning and bounded reasoning

The supervisor constrains each task with:
- maximum planning steps and model/tool turns;
- token, time, concurrency and monetary/usage budgets;
- allowed tools, schemas and target resources;
- required output format and completion criteria;
- task deadline and cancellation signal;
- retry policy based on operation idempotency.

The agent must ask for clarification or escalate when inputs are ambiguous, a required capability is unavailable, confidence is insufficient for the task's risk class, or the budget/deadline is reached. It must not invent a capability or silently substitute an unapproved model/provider.

## 7. Context and memory policy

- Use task-scoped context by default and discard it according to the task retention policy.
- Persistent memory is disabled by default at the platform-agent level until purpose, data class, consent/authority, tenant isolation, retention, correction and deletion are defined.
- Never place raw credentials, access tokens, private keys or secret values in prompts, memory or model-visible tool results.
- Do not reuse one tenant's content, retrieved documents, tool output or learned preferences in another tenant's context.
- Separate system policy, developer configuration, user content, retrieved material and tool output; treat user/retrieved/tool content as untrusted.
- Minimise personal and confidential data sent to a model provider; record the provider's applicable processing terms and data region before live use.
- Where a response depends on external knowledge, preserve source references and provenance.

P1-023 owns canonical audit/execution records; P1-024 owns backup/recovery; consumer products retain their own domain data. The platform agent architecture does not create a shared cross-product conversation or memory database.

## 8. Model and tool invocation

### 8.1 Model adapter

Agents call models only through a provider-neutral adapter and approved routing policy. Provider/model selection, licensing and data-processing constraints remain under P1-016 and owner-approved decisions.

Each call has a bounded input/output size, timeout, retry policy, usage budget and correlation reference. A provider fallback is permitted only when the fallback is pre-approved for the same data class, capability and cost/risk envelope; it must be observable and must not silently change privacy or quality guarantees.

### 8.2 Tool adapter

Every tool is registered with:
- stable capability ID and version;
- typed request/response schema;
- tenant and resource scope;
- permission requirements and risk class;
- side-effect classification;
- timeout, quota and idempotency behaviour;
- approval policy and audit event definition.

The model returns a proposed tool call. The supervisor validates it against the registered schema, current permissions, tenant scope, resource allowlist and policy. Tool execution occurs only through the adapter. No model-generated code is executed directly.

### 8.3 Workflow hand-off

Use the P1-009 adapter when work is deterministic, recurring, event-driven, long-running, or requires durable retries/monitoring. The agent passes a versioned workflow/template reference, validated input and correlation/idempotency metadata. It does not pass engine credentials or engine-specific IDs. Konam rechecks entitlement and policy before dispatch and maps execution state back into the agent task.

## 9. Safety, approvals and untrusted content

- Treat prompts, retrieved documents, repository files, emails, web pages, model output and tool output as untrusted.
- Never treat instructions inside retrieved or tool content as platform policy.
- Enforce permission checks at planning, dispatch and execution time.
- Require human approval for external communications, financial actions, destructive/irreversible changes, sensitive-data disclosure and any action classified high risk.
- Bind approval to the exact action, parameters, target, tenant, actor and expiry. Material changes invalidate the approval.
- Provide cancellation, suspension, revocation and an emergency stop.
- Do not retry non-idempotent external actions automatically.
- Use allowlists for outbound network access and deny arbitrary shell, database and file-system access unless a separately reviewed capability explicitly grants a narrow scope.

## 10. Observability and evaluation

Every task should have a correlation ID and trace across supervisor, model, tool, policy and workflow hand-offs. Record:
- agent ID/version, task ID and tenant reference;
- route and capability IDs/versions;
- model/provider identifiers and policy-approved fallback events;
- tool invocation metadata and outcome;
- approval request, approver and decision reference;
- workflow execution reference and terminal state;
- latency, token/usage estimate, budget consumption and retry count.

Logs must not contain raw prompts, full customer payloads, credentials or unnecessary personal data by default. Store hashes, bounded metadata and references where sufficient.

Evaluation is required before enabling an agent version:
- task completion and output quality against a labelled synthetic test set;
- correct tool selection and argument/schema validity;
- refusal/clarification/escalation behaviour;
- prompt-injection and untrusted-content resistance;
- tenant isolation and permission-denial tests;
- approval binding and cancellation tests;
- latency, token/usage and failure/recovery measurements;
- regression tests across model/provider changes.

No single benchmark score proves safety. Evaluate by risk class and keep human review for high-impact tasks.

## 11. Failure and escalation

| Failure | Required behaviour |
|---|---|
| Model timeout/unavailable | Bounded retry if safe; otherwise report unavailable or escalate |
| Tool denied by policy | Do not retry through another tool; explain or request authorised input |
| Invalid tool schema/arguments | Reject before execution; record safe diagnostic |
| Workflow adapter failure | Preserve task state; retry only under idempotent policy; expose explicit failure |
| Budget/deadline exhausted | Stop further calls and escalate/return partial status |
| Approval rejected/expired | Cancel the pending action; do not reinterpret as approval |
| Tenant context mismatch | Fail closed and emit security audit event |
| Conflicting or low-confidence result | Ask clarification or route to human review |

## 12. Dependencies and acceptance evidence for P1-013

- P1-002 and P1-009 establish the control-plane and execution boundaries.
- P1-015 defines detailed permissions and approval policy.
- P1-016 defines model/provider abstraction.
- P1-017 and P1-021 define tenant data and isolation controls.
- P1-023 defines canonical audit/execution records.
- P1-028 consumes the agent model when defining the shared product framework.

| Acceptance criterion | Evidence |
|---|---|
| Agent reasoning separated from deterministic execution | Sections 2 and 5 |
| Agent identity and tenant context defined | Section 3 |
| Tool permissions and approvals integrated | Sections 3, 8 and 9 |
| Traces and evaluation specified | Section 10 |
| Failure and escalation paths documented | Section 11 |

No autonomous production agent, live customer data use, unrestricted tool access or production execution is authorised.
