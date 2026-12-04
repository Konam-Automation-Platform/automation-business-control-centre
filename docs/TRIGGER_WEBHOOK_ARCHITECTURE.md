# Trigger and Webhook Architecture

**Work item:** P1-011 — Trigger and Webhook Architecture  
**Status:** Phase 1 specification baseline; implementation not authorised  
**Version:** 0.1

## 1. Purpose and boundary

Define how Konam receives, schedules, validates, deduplicates, routes and delivers events across managed-hosted and customer-hosted execution modes.

Konam owns trigger registration, tenant binding, authorisation policy, deduplication, delivery state and audit. A selected execution engine may perform approved work behind the P1-009 engine-neutral adapter. Workflow Gateway and external products call documented Konam interfaces; they do not create an ungoverned trigger or bypass Konam policy.

This specification authorises no public endpoint, live webhook, customer integration, production scheduler or event processing.

## 2. Trigger classes

| Trigger | Source | Required controls |
|---|---|---|
| Inbound webhook | External service or approved client | Endpoint registration, authentication/signature, timestamp, replay window, payload limits, idempotency and tenant binding |
| Scheduled | Konam scheduler or approved engine trigger | Explicit timezone, schedule validation, misfire policy, concurrency control and tenant quotas |
| Polling | Konam-managed connector polls an approved source | Scoped credentials, cursor/checkpoint, backoff, rate limits and duplicate suppression |
| Internal platform event | Authoritative Konam state transition | Signed/controlled producer identity, schema version, tenant context and idempotent consumer |
| Manual/API request | Authenticated user or service | Authentication, entitlement, policy and request idempotency |

A trigger definition is a configuration record, not an execution. Every event must be checked against the tenant, capability, entitlement and current trigger state before dispatch.

## 3. Logical request path

```mermaid
flowchart TD
  S[Event source] --> G[Ingress or scheduler]
  G --> A[Authenticate source]
  A --> V[Validate schema, size and timestamp]
  V --> T[Resolve registered trigger and tenant binding]
  T --> D[Deduplicate and persist event receipt]
  D --> P[Evaluate tenant policy and capability]
  P --> Q[Durable queue / outbox]
  Q --> W[Execution supervisor]
  W --> X[P1-009 engine-neutral adapter]
  X --> R[Normalised result and audit]
  R --> C[Retry, terminal state or dead-letter review]
```

The durable event receipt and dispatch intent must be committed before acknowledging successful acceptance. Acknowledgement means accepted for processing, not completed. The exact storage/queue technology is a later decision; a queue alone is not the canonical business record.

## 4. Inbound webhook security

### 4.1 Registration and tenant binding

- A webhook endpoint is registered by an authorised tenant administrator or approved service.
- The registration binds an opaque endpoint reference to one tenant, one trigger definition, one allowed source identity and a constrained capability.
- The tenant is resolved from the server-side registration and authenticated source, never from a caller-supplied tenant/workspace field in the body.
- Unknown, disabled, expired or cross-tenant endpoint references are rejected without disclosing another tenant's existence.
- Endpoint creation, rotation, disablement and deletion are audited.

### 4.2 Authentication and signature verification

Preferred source authentication is a provider-supported signed request. Where a shared-secret HMAC scheme is used:
- use HMAC-SHA-256 over a canonical request representation;
- include a timestamp and unique event/delivery identifier in the signed material;
- enforce a short configurable clock-skew window;
- compare signatures in constant time;
- support overlapping current/next keys during rotation;
- store only a mediated secret reference in trigger configuration;
- reject unsigned requests unless the trigger explicitly uses another approved authentication method.

A static secret in a query string is prohibited. TLS is required. Secrets and full signed payloads must not be written to logs.

### 4.3 Replay and idempotency

The receiver stores a durable receipt keyed by tenant, trigger and source event ID (or a derived idempotency key). It also stores a payload digest.

- Same key and same digest: treat as a duplicate; return the original acceptance/result reference without creating a second execution.
- Same key and different digest: reject with a conflict and create a security/audit event.
- Missing stable event ID: derive a bounded idempotency key from the authenticated source and canonical payload digest, subject to the source's documented delivery semantics.
- Receipt retention must exceed the source retry window and be aligned with the platform retention policy.
- Replay protection and idempotency are separate: a valid signature does not make a replay safe.

### 4.4 Validation and abuse controls

Enforce content type, request size, schema, allowed methods, per-source and per-tenant rate limits, concurrency limits and timeout budgets. Reject unexpected fields where the contract is strict. Treat all payload values as untrusted data; they cannot set permissions, tenant identity, approval state or secret references.

Outbound fetches triggered by payloads must use an allowlisted destination policy and SSRF protections. Do not accept arbitrary callback URLs or internal network destinations.

## 5. Scheduling and polling

### 5.1 Scheduling

A schedule declares:
- cron or interval expression and explicit IANA timezone;
- start/end validity and enabled state;
- misfire policy (skip, run once, or bounded catch-up);
- maximum concurrent runs and overlap policy;
- tenant quota and execution budget.

Store the schedule in a canonical timezone-aware form. Daylight-saving transitions, missed runs, clock drift and duplicate scheduler delivery must be handled explicitly. The default misfire policy is skip missed occurrences and emit an auditable event; catch-up requires explicit configuration and a bounded limit.

### 5.2 Polling connectors

Polling connectors must use source cursors/checkpoints where supported, respect provider rate limits, and persist checkpoint progress only after the corresponding event is durably recorded. Use exponential backoff with jitter for transient failures and a circuit-breaker/disable policy for repeated authentication or schema failures. Do not advance a checkpoint past unprocessed events.

## 6. Outbound webhooks and event delivery

- Outbound destinations are registered and verified by an authorised tenant administrator; arbitrary per-run URLs are not accepted.
- Each delivery has a stable event ID, tenant-scoped delivery ID, schema version and correlation ID.
- Sign payloads with a per-destination secret reference and include a timestamp and event ID.
- Use bounded exponential retries with jitter for retryable failures; do not retry permanent 4xx responses except explicitly documented cases.
- Consumers must tolerate at-least-once delivery. Exactly-once external side effects are not promised.
- After the retry ceiling, move the delivery to a reviewable dead-letter state. Replay is an authorised, audited action and reuses a stable idempotency identity where appropriate.
- Apply destination allowlists, DNS/IP validation, private-network blocking, redirect limits and egress controls to reduce SSRF risk.

## 7. Delivery guarantees and lifecycle

The platform provides durable acceptance and at-least-once delivery where the selected infrastructure supports the required durability. It does not promise exactly-once execution across external systems.

Suggested trigger lifecycle:

```mermaid
stateDiagram-v2
  [*] --> draft
  draft --> active: validated and approved
  active --> paused: owner or policy action
  paused --> active: revalidated and approved
  active --> disabled: revoked or expired
  paused --> disabled: revoked or expired
  disabled --> retired
```

Suggested delivery states: received, validated, accepted, queued, running, succeeded, retry_scheduled, dead_lettered, rejected, cancelled. State transitions are owned by Konam and mapped to P1-009 engine-neutral states at the adapter boundary.

## 8. Managed and customer-hosted modes

| Concern | Managed-hosted | Customer-hosted |
|---|---|---|
| Public ingress | Konam-managed endpoint and edge controls | Customer-operated ingress or outbound connector, depending on network policy |
| Tenant binding | Konam registration and authenticated source | Local installation registration plus tenant-scoped installation identity |
| Secret custody | Konam-mediated secret store | Customer-controlled secret store where agreed |
| Scheduling | Konam scheduler/approved engine | Customer runtime scheduler under a supported connector contract |
| Queue/durability | Konam-operated persistent queue/outbox | Customer-operated durable queue/outbox with compatibility contract |
| Updates | Konam versioned release process | Customer-approved signed/versioned update |
| Operations | Konam monitors and responds | Responsibility split documented per installation |

A customer-hosted connector uses outbound connections by default; inbound firewall openings are not assumed. Revocation, upgrade compatibility, clock synchronisation and offline buffering must be defined before customer-hosted implementation.

## 9. Failure handling and observability

- Retry only transient, retry-safe operations; cap attempts and total elapsed time.
- Authentication, authorisation and schema failures are not blindly retried.
- Preserve event receipt and correlation across retries.
- Use a dead-letter queue/state for exhausted deliveries and an auditable manual replay process.
- Expose metrics for accepted/rejected events, duplicate rate, signature failures, queue depth/age, delivery latency, retry count, dead-letter count and per-tenant quota use.
- Logs record identifiers, outcomes and redacted metadata, not secrets or full customer payloads by default.
- Alert on signature failures, abnormal replay, tenant mismatch, queue growth and repeated provider errors.

## 10. Dependencies and acceptance evidence for P1-011

- P1-002 and P1-009 define the architecture and engine-neutral execution boundary.
- P1-010 defines reusable workflow templates that may declare trigger requirements.
- P1-012 owns execution monitoring and recovery detail.
- P1-015 and P1-021 own detailed agent permission/approval and tenant security controls.
- P1-005/P1-007 engine evaluation must confirm which trigger features are actually supported by a selected runtime.

| Acceptance criterion | Evidence |
|---|---|
| Trigger types and lifecycle documented | Sections 2 and 7 |
| Tenant-safe routing and authentication specified | Sections 3 and 4 |
| Idempotency, replay and rate limits included | Section 4 |
| Failure and retry semantics explicit | Sections 5, 6 and 9 |
| Managed/customer-hosted differences addressed | Section 8 |

No public endpoint, live event processing or customer integration is authorised by this specification.
