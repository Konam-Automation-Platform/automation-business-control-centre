# Gateway-to-Konam Internal API Contract (Draft 0.1)

> **Status: Draft 0.1; the owner approved this version for merge on 1 December 2026. The decisions remain provisional, and P1-033 stays open pending completion of its remaining review and disposition requirements.** Konam owns this contract. It was derived from the Gateway-side [consumer proposal](https://github.com/Konam-Automation-Platform/workflow-gateway/blob/main/docs/KONAM_API_CONSUMER_CONTRACT_PROPOSAL.md) and the [Cross-Repository Integration Specification](CROSS_REPOSITORY_INTEGRATION_SPECIFICATION.md). It is design and documentation only: it authorises no implementation, endpoint exposure, identity-provider configuration, paid infrastructure, live data or vendor selection. Machine-readable form: [gateway-api.openapi.yaml](../schemas/gateway-api/v1/gateway-api.openapi.yaml) (OpenAPI 3.1, validated).

## 1. Purpose and authority

This is the versioned boundary through which Workflow Gateway, and any other approved edge client, submits requests to Konam, retrieves authoritative state, polls events, cancels, forwards approval decisions, discovers permitted capabilities, checks compatibility and asks Konam to purge request context. Konam remains authoritative for identity, workspaces, membership, roles, entitlements, registries, routing, execution, approvals, usage and platform audit ([Technical Architecture](TECHNICAL_ARCHITECTURE.md)).

## 2. Rules (from the integration specification)

1. Konam derives the principal, workspace and scopes from validated identity and membership. A workspace reference in a header is a **selector only**; request bodies carry no principal, workspace, role or entitlement fields.
2. Long-running work is **asynchronous**: an acknowledgement means accepted, not succeeded.
3. Konam **owns state transitions**; edge clients display them and never set them.
4. Submission and every write are **idempotent**; errors use a stable envelope with a retryability flag and correlation ID.
5. Edge clients hold no engine, provider or workflow credentials and have no database access to Konam.
6. If Konam is unavailable, the client shows an explicit unavailable state and does not fall back to an ungoverned path.

## 3. Operations

| Operation | Route | Notes |
|---|---|---|
| Submit request | `POST /v1/requests` | 202 with request ID, correlation ID, state, status reference, creation time |
| Retrieve request | `GET /v1/requests/{requestId}` | Authoritative state, result only on `succeeded`, `poll_after_seconds` while active |
| Retrieve events | `GET /v1/requests/{requestId}/events` | Cursor polling, ordered by sequence within a request |
| Cancel request | `POST /v1/requests/{requestId}/cancel` | A request, not a guarantee; a terminal request returns its current state |
| Approval decision | `POST /v1/requests/{requestId}/approvals/{approvalId}/decision` | Client forwards the user's decision; Konam checks authority and that the approval is still pending |
| List capabilities | `GET /v1/capabilities` | Permission-filtered, display only |
| Compatibility | `GET /v1/compatibility` | Supported client version range, as the integration specification requires |
| Purge request context | `POST /v1/requests/{requestId}/purge-context` | **New in this draft.** Removes stored context and result content when a user deletes a conversation |

## 4. Conventions

- **References** are opaque text, at most 128 characters, letters, digits and `. _ : -`, compared by exact match and never parsed.
- **Headers:** `Authorization: Bearer` (delegated user access token), `X-Workspace-Ref`, `Idempotency-Key` (required on writes), optional `X-Correlation-Id`, `Gateway-Client-Version`; response `Konam-API-Version`.
- **States:** `accepted`, `queued`, `running`, `awaiting_approval`, `succeeded`, `failed`, `cancel_requested`, `cancelled`, `timed_out`.
- **Versioning:** `/v1` path, additive changes inside a major version, a documented window for breaking changes.
- **Errors:** `validation_error`, `authentication_error`, `authorization_error`, `not_found`, `quota_exceeded`, `conflict`, `idempotency_conflict`, `timeout`, `capability_unavailable`, `approval_required`, `service_unavailable`, `internal_error`, `payload_too_large`.
- **HTTP mapping (proposed):** 400 validation, 401 authentication, 403 authorisation, 404 not found (also used for another workspace's resource so existence is not disclosed), 409 conflict, idempotency conflict and approval required, 413 payload too large, 422 capability unavailable, 429 quota and rate limits, 500 internal, 503 unavailable with `Retry-After`, 504 timeout.

## 5. Decisions in this draft

These answer the nine questions raised in the Gateway proposal. All were made by Claude under the owner's standing delegation of technical decisions, are **provisional**, and are open to the owner to overrule.

| # | Question | Draft answer |
|---|---|---|
| 1 | Adopt, amend or replace the proposal | Adopted as the Konam-owned draft, kept in this repository |
| 2 | Identity | Provider-neutral OpenID Connect. The user's short-lived, audience-restricted access token is validated or introspected by Konam on every call, with **no dependence on token exchange** (a beta feature in the leading candidate). The calling client is identified by a token claim; the Gateway service identity is separate and distinguishable in audit. The provider choice stays with P1-018 |
| 3 | Workspace selection | `X-Workspace-Ref` selector header; Konam verifies membership; unauthorised workspaces return 404 |
| 4 | Reference formats | Opaque, at most 128 characters; `correlation_id` may be supplied or generated |
| 5 | Event semantics | Authenticated polling only; ordered by sequence per request; default page 50, maximum 200; server-directed `poll_after_seconds` instead of fixed client intervals; events kept as long as result content (suggested up to 7 days) and then metadata only. SSE only if measured evidence shows polling is inadequate; webhooks deferred |
| 6 | Size limits | Goal at most 16,000 characters; up to 50 context items of at most 16,000 characters each; whole request body at most 256 KiB; result at most 64,000 characters, with a `truncated` flag when shortened; larger requests receive `payload_too_large` |
| 7 | Files | **Reserved, not used in v1.** The first Gateway release is text-only, so no storage vendor or scanning is needed yet |
| 8 | Deletion and export | Konam keeps full result content only briefly (suggested up to 7 days), then metadata and hashes. A user deletion triggers `purge-context`. Workspace closure is not automated in the pilot and needs a closure signal designed later. **Legal review is required before any real customer pilot** |
| 9 | Timeouts and retries | Provisional targets only: submit acknowledged within 5 seconds and retrieval within 3 seconds at the 95th percentile, with client timeouts roughly double. Real objectives are set before any pilot |

## 6. Contract-test approach

- The OpenAPI file is validated in continuous integration once a workflow is approved.
- Konam verifies the provider against the schema; Gateway runs consumer tests against a stub that implements this file.
- Mandatory negative tests: cross-workspace access returns 404; a forged workspace header is rejected; the same idempotency key with different content conflicts; a replayed submission creates no second request; a stale state never overwrites a terminal one; oversized requests return 413.
- Test tooling is chosen in an implementation decision record, not here.

## 7. Relationship to other work

- **P1-002** (closed) defines the architecture this contract follows.
- **P1-018** (open) receives the identity requirements above and still selects the provider and token flow.
- **P1-032** (Phase 1 readiness review): P1-033 is a mandatory prerequisite to passing the exit gate. The contract must be sufficiently complete, versioned, internally consistent and independently reviewed, with required owner decisions resolved or explicitly dispositioned. This is a specification/review gate; no production implementation or deployment is required.
- Gateway-side records: the [Gateway-owned database specification](https://github.com/Konam-Automation-Platform/workflow-gateway/blob/main/docs/GATEWAY_DATABASE_SPECIFICATION.md) uses opaque references, a request-link cache and the decisions OD-5 to OD-8, which this draft answers consistently.

## 8. P1-033 acceptance status

- [x] OpenAPI 3.1 contract exists in this repository and validates
- [x] Every operation named in the integration specification is covered, including the compatibility declaration, plus the purge operation
- [x] Request bodies carry no principal, workspace, role or entitlement authority fields
- [x] State vocabulary, error envelope and HTTP mapping are documented
- [x] Event semantics and size limits are decided (provisionally)
- [x] Reference formats agree with the Gateway-owned database specification
- [x] Gateway decisions OD-5 to OD-8 are answered
- [x] The contract-test approach is described
- [x] **Owner review recorded:** the owner approved draft 0.1 for merge on 1 December 2026. The contract remains a draft with provisional decisions, and P1-033 stays open until the owner closes it

## 9. Non-authorisation

This draft does not authorise application code, an exposed endpoint, an identity-provider account, paid infrastructure, live customer data, production deployment or any change to the approved Phase 1 backlog beyond P1-033.
