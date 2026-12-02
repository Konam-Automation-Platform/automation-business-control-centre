# Gateway-to-Konam Internal API Contract (Draft 0.2)

> **Status: draft for owner review, revised 2 December 2026 after independent review (Workflow Gateway issue #54).** Konam owns this contract. It authorises no implementation, endpoint exposure, identity-provider configuration, paid infrastructure, live data or vendor selection. The machine-readable form is [gateway-api.openapi.yaml](../schemas/gateway-api/v1/gateway-api.openapi.yaml) (OpenAPI 3.1); the prose and the schema are revised together and must always agree. **P1-033 stays open** until the corrections below are reviewed and the remaining provisional decisions are resolved.

## 1. Purpose and authority

The versioned boundary through which Workflow Gateway, and any other approved edge client, submits requests to Konam, retrieves authoritative state, polls events, cancels, forwards approval decisions, discovers permitted capabilities, checks compatibility and asks Konam to purge stored context. Konam remains authoritative for identity, workspaces, membership, roles, entitlements, registries, routing, execution, approvals, usage and platform audit ([Technical Architecture](TECHNICAL_ARCHITECTURE.md); [Cross-Repository Integration Specification](CROSS_REPOSITORY_INTEGRATION_SPECIFICATION.md)).

## 2. Rules

1. Konam derives the principal, workspace and permissions from validated identity and its own membership records. `X-Workspace-Ref` is a **selector**, never proof of authority; request bodies carry no principal, workspace, role or entitlement fields.
2. Work is **asynchronous**: an acknowledgement means accepted, not succeeded.
3. Konam **owns state transitions**; edge clients display them and never set them.
4. Every write is **idempotent** (section 6). Errors use one stable envelope.
5. Edge clients hold no engine, provider or workflow credentials and have no database access to Konam.
6. If Konam is unavailable, the client shows an explicit unavailable state and never falls back to an ungoverned path.

## 3. Operations

| Operation | Route | Notes |
|---|---|---|
| Submit request | `POST /v1/requests` | 202 with request ID, correlation ID, state, `state_version`, relative `status_path` |
| Retrieve request | `GET /v1/requests/{requestId}` | Authoritative state; `state_version`; `last_event_sequence`; result only on `succeeded`; structured approval when `awaiting_approval` |
| Retrieve events | `GET /v1/requests/{requestId}/events` | Typed events, ordered by per-request sequence |
| Cancel request | `POST /v1/requests/{requestId}/cancel` | 202 when newly accepted, **200 when already terminal** (state unchanged) |
| Approval decision | `POST /v1/requests/{requestId}/approvals/{approvalId}/decision` | Carries `binding_digest`; 409 if the approval changed, expired or is no longer pending |
| List capabilities | `GET /v1/capabilities` | Permission-filtered, display only |
| Compatibility | `GET /v1/compatibility` | Supported client version range and comparison rule |
| Create purge | `POST /v1/purge-requests` | Asynchronous deletion of stored context for up to 100 requests |
| Get purge | `GET /v1/purge-requests/{purgeId}` | Progress and completion evidence |

## 4. Conventions

- **References** are opaque text, at most 128 characters, letters, digits and `. _ : -`, compared by exact match and never parsed.
- **Headers on every call:** `Authorization: Bearer <user access token>`, `Konam-Service-Authorization: Bearer <service token>`, `X-Workspace-Ref`, `Gateway-Client-Version` (required), optional `X-Correlation-Id`; `Idempotency-Key` on every write.
- **Headers on every response, including errors:** `Konam-API-Version` and `X-Correlation-Id`; `Retry-After` on 429 and 503; `Idempotent-Replayed: true` on replays; `Deprecation` and `Sunset` (RFC 8594) when a version is being retired.
- **States:** `accepted`, `queued`, `running`, `awaiting_approval`, `succeeded`, `failed`, `cancel_requested`, `cancelled`, `timed_out`.
- **Errors:** one envelope with `code`, a safe `message`, `retryable` and `correlation_id`. Codes: `validation_error`, `authentication_error`, `authorization_error`, `not_found`, `quota_exceeded`, `conflict`, `idempotency_conflict`, `timeout`, `capability_unavailable`, `approval_required`, `payload_too_large`, `client_version_unsupported`, `service_unavailable`, `internal_error`.
- **HTTP mapping, applied identically in the OpenAPI file:** 400 validation, 401 authentication, 403 authorisation, 404 not found, 409 conflict, idempotency conflict and approval conflicts, 413 payload too large, 422 capability unavailable, 426 unsupported client version, 429 quota and rate limits, 500 internal, 503 unavailable, 504 timeout.
- **404 versus 403:** a resource in a workspace the caller cannot access, and a resource that does not exist, both return **404** and are indistinguishable. **403** is used only when the caller is an authenticated member who may already know the resource exists but lacks permission for that operation. This rule applies to every operation.
- **Status reference:** responses return a relative `status_path` only. Clients resolve it against their configured Konam origin and must never follow an absolute URL or send credentials to another host.

### Versioning and compatibility (M-03)

- The path carries the major version (`/v1`). Within a major version changes are additive only.
- `Gateway-Client-Version` is a Semantic Versioning string. `GET /v1/compatibility` returns `min_supported_gateway_client` and `max_supported_gateway_client`, **both inclusive**, with `comparison: semver` (precedence per SemVer; pre-release versions sort below their release).
- A client outside the range receives **426** with code `client_version_unsupported`. Clients check compatibility at start-up and stop sending requests when unsupported.
- A breaking change needs a new major path (`/v2`). The old major stays available for a documented overlap window (provisional: at least 90 days) announced with `Deprecation` and `Sunset` headers.

### Events, sequence and recovery (M-01)

- `sequence` orders events within one request, starting at 1, without reuse. `state_version` is a separate monotonic counter for the request's state.
- A status response carries `state_version` and `last_event_sequence`. The events `after` cursor is opaque and encodes the last sequence the client has seen.
- Clients apply events in sequence order, ignore any sequence already applied, and apply a status only if its `state_version` is higher than the one held.
- **Gap recovery:** if a sequence is missing or a page repeats, re-read the status and resume the event stream after its `last_event_sequence`.
- Event payloads are typed (state change, approval requested, approval resolved, progress note) and carry no engine or provider identifiers.

## 5. Authentication sequence and trust model (B-01)

**Provider-neutral.** No identity provider is selected; ZITADEL remains a candidate only and is not production-ready. This section defines what any provider must satisfy.

### 5.1 Principals
End user (subject); Gateway web client (an OpenID Connect client); Gateway backend (a separate **service client**); Konam's identity provider (undecided); Konam API (resource server).

### 5.2 Sequence
1. The user signs in through the Gateway web client using the authorisation code flow with PKCE. The request names the Konam API as an audience using the provider's mechanism (a resource indicator or an audience scope; the exact mechanism is provider-specific and must be verified).
2. The provider issues a short-lived **user access token**: `sub` is the user, `aud` includes **both the Gateway edge API and the Konam API**, `azp` or `client_id` identifies the Gateway web client, with limited scopes. A token issued only for Gateway's audience is **never** accepted by Konam.
3. The browser calls the Gateway backend with that token. Gateway validates signature, issuer allow-list, audience, expiry, scopes and that `azp` is the registered web client. Gateway derives no authority from it.
4. The Gateway backend separately obtains a **service access token** for its own service client, by client credentials with private-key client authentication (or an mTLS-bound token). It is cached until near expiry and never sent to browsers.
5. Gateway calls Konam with **both** tokens: the user token in `Authorization` and the service token in `Konam-Service-Authorization`, plus the workspace selector, idempotency key, client version and correlation ID.
6. Konam validates **both tokens independently**, requires the user token's `azp` to be a registered Gateway client and the service token to identify the registered Gateway service client, and requires that the pairing is allow-listed. It then resolves membership for (user, selected workspace) from its **own records on every call**. An unknown workspace or a non-member returns 404; role, entitlement and policy are then checked.
7. Konam writes an authoritative audit record containing the **subject** (user), the **actor** (service client), the calling client (`azp`), the workspace reference, the operation, the correlation ID, the outcome and a hash of the token ID, never a token.

### 5.3 Validation rules and required claims

| Claim or rule | User token | Service token |
|---|---|---|
| `iss` | allow-listed issuer | allow-listed issuer |
| `aud` | includes the Konam API (and the Gateway edge API) | the Konam API |
| `sub` | the end user | the Gateway service client |
| `azp` or `client_id` | registered Gateway web client | registered Gateway service client |
| `exp`, `iat`, `nbf` | present; clock skew at most 60 seconds | same |
| `jti` | present; hash recorded in audit | same |
| `scope` | operation-level scopes, least privilege | service-level scope only |
| signature and algorithm | verified against the provider's keys; algorithm allow-list; `none` rejected | same, or mTLS binding via `cnf` |

### 5.4 Why a header is not authentication
A client identifier, client version or workspace reference in an ordinary header can be forged by anyone who obtains a user token. Service identity is proven only by the cryptographic service credential. `X-Workspace-Ref` and `Gateway-Client-Version` are a selector and metadata respectively.

### 5.5 Expiry, refresh, revocation and membership
- User access tokens are short-lived (provisional target at most 15 minutes, set with the provider). The browser client refreshes directly with the provider; refresh-token rotation and reuse detection must be verified in the chosen provider.
- Membership removal and permission changes take effect on the **next call**, because Konam checks its own records each time, regardless of token validity.
- Account disablement and token revocation: approval decisions, purge requests and cancellation require **introspection** (or an equivalent live check) within the call. Other operations accept a validated token until expiry. This bounds the revocation window to the token lifetime for low-risk reads.
- Service credentials rotate on a schedule and can be revoked at the provider; Konam's allow-list limits blast radius.

### 5.6 Deliberately excluded
Token exchange (a beta feature in the leading candidate), shared secrets in headers, and cookie-based sessions. If a server-side session pattern is later chosen, cross-site request forgery protection becomes mandatory and the Gateway session decision (OD-3) must be reopened with owner approval.

### 5.7 Still to verify before any provider is chosen
Audience control, client identification claims, refresh-token behaviour, revocation and introspection behaviour, service-credential options and usage limits. These remain **unverified**; the ZITADEL spike stopped after one of eight checks.

## 6. Idempotency, concurrency and state (B-05)

- **Atomic reservation.** Konam reserves the idempotency key in one atomic step before accepting any consequential work.
- **Scope.** The key is scoped to authenticated principal, workspace, operation and target resource, so two users with the same key never collide or see each other's responses.
- **Replay.** Same key and same canonical request digest: the stored original response is returned with `Idempotent-Replayed: true`.
- **Conflict.** Same key with different content: 409 `idempotency_conflict`.
- **Concurrent duplicates.** A second call while the first is still processing receives 409 `conflict` with `Retry-After`; it never starts a second operation.
- **Retention.** Konam keeps reservations for at least **72 hours** (provisional), which must exceed the longest client retry window (Gateway keeps its own records for 48 hours). Reservations expire afterwards.
- **Allowed transitions.** accepted to queued, running, cancel_requested, failed or timed_out; queued to running, cancel_requested, cancelled, failed or timed_out; running to awaiting_approval, succeeded, failed, cancel_requested or timed_out; awaiting_approval to running, cancel_requested, failed, cancelled or timed_out; cancel_requested to cancelled, succeeded, failed or timed_out. `succeeded`, `failed`, `cancelled` and `timed_out` are terminal and immutable.
- **Cancellation races.** If completion and cancellation race, whichever Konam commits first wins and the other is discarded. A cancel on a terminal request returns 200 with the unchanged state.
- **Versioning.** Every state change increments `state_version`; clients reject anything not higher than their stored version, so stale or reordered updates cannot regress state.

## 7. Size limits (B-04.1)

Goal at most 16,000 characters; at most 20 context items of at most 16,000 characters each; **all text fields combined (goal, constraints and context content) at most 64,000 characters**; the whole body at most 256 KiB in UTF-8. Both caps are enforced by Konam, which returns 413 `payload_too_large`. The per-item limits alone do not bound the request; the cumulative caps do. Results are limited to 64,000 characters, with `truncated: true` when shortened. Files are reserved and not used in v1 (text-only first release).

## 8. Purge semantics (I-06)

- **What is purged:** for each listed request, stored context (goal, constraints, context items), result content, event payload text, derived summaries and caches under Konam's control. Provider-side deletion is not promised.
- **What remains:** minimal audit metadata only: request and correlation IDs, workspace and user references, timestamps, state history, a content digest and the purge record.
- **Asynchrony:** `POST /v1/purge-requests` returns **202 accepted**, never "purged". A replay of an already completed purge returns 200.
- **Failure and retries:** Konam retries failed items with backoff. Items that still fail keep the purge `in_progress` and are escalated to Konam operators; the status never reports completion while any item is outstanding.
- **Proof of completion:** Gateway treats a deletion as complete only when `GET /v1/purge-requests/{purgeId}` returns `completed` with a `completed` result for every request, together with the evidence lists of what was cleared and what was retained.
- **Conversations:** Gateway sends one purge request per conversation, listing all linked requests (up to 100; larger conversations use several purge requests).

## 9. Approval presentation and binding (I-08)

A pending approval carries the action and target, key parameters, data scope, external system, stated consequences, risk level, policy version, expiry and a **binding digest** of the immutable action, target, parameters and policy version. Gateway shows these fields and forwards the user's decision with the digest. Konam rejects (409) any decision whose digest does not match what is currently pending, or whose approval has expired or been resolved. Gateway never approves, rejects or alters an approval itself.

## 10. Support and legal-hold access (I-03)

Conversations are private to their creator and this contract exposes **no administrator-read operation**. Konam owns the exceptional-access procedure, to be designed under P1-018 or its successor: no routine administrator access; break-glass only with a stated reason, an authorised approver who is not the requester, a narrow scope, a time limit, complete audit and user notification where legally and operationally appropriate. Legal holds follow an approved legal process. Any such capability needs a new contract version and owner approval.

## 11. Decisions in this draft

All provisional, made by Claude under the owner's standing delegation of technical decisions unless stated, and open to the owner to overrule.

| Topic | Draft answer |
|---|---|
| Adoption | Konam-owned draft kept here |
| Identity | Provider-neutral sequence in section 5; no token exchange; provider unselected |
| Workspace selection | Selector header; 404 masking |
| References | Opaque, at most 128 characters |
| Events | Polling only; typed events; per-request sequence plus `state_version`; server-directed `poll_after_seconds`; webhooks deferred, SSE only on measured evidence |
| Limits | Section 7 |
| Files | Reserved; v1 text-only |
| Deletion | Section 8 |
| Idempotency retention | Konam at least 72 hours (provisional) |
| Timeouts | Targets only: acknowledge within 5 seconds and retrieve within 3 seconds at the 95th percentile; real objectives set before any pilot |

## 12. Contract-test approach and evidence (M-04)

**Approach.** The OpenAPI file is validated in continuous integration once the owner approves a workflow. Konam verifies the provider against the schema; Gateway runs consumer tests against a stub. Mandatory behaviours: cross-workspace access returns 404; a forged workspace header is rejected; the same idempotency key with different content conflicts; a replay creates no second request; stale versions never overwrite newer state; oversized requests return 413; a state version lower than the held version is ignored. Tooling is chosen in an implementation decision record.

**Evidence recorded on 2 December 2026 (manual, not yet automated).** The file was validated as OpenAPI 3.1 with an OpenAPI validator, and 27 schema cases were run with a JSON Schema validator. Structural checks confirmed that every operation documents authentication, unsupported-version, rate-limit, 500 and 503 responses, that every response declares the `Konam-API-Version` header, and that every write takes an idempotency key. The runs were performed in an ad hoc environment and the script is **not committed**, because P1-033 authorises documentation only; a repeatable check belongs in CI after owner approval.

| # | Result | Expectation | Case |
|---|---|---|---|
| 1 | PASS | accepted | valid submission |
| 2 | PASS | accepted | valid running status |
| 3 | PASS | accepted | valid succeeded status with result |
| 4 | PASS | accepted | structured approval presentation |
| 5 | PASS | accepted | decision with binding digest |
| 6 | PASS | accepted | state_changed event |
| 7 | PASS | accepted | approval_requested event |
| 8 | PASS | accepted | approval_resolved event |
| 9 | PASS | accepted | progress_note event |
| 10 | PASS | accepted | acknowledgement with relative status_path |
| 11 | PASS | accepted | purge request |
| 12 | PASS | accepted | completed purge with evidence |
| 13 | PASS | accepted | compatibility declaration |
| 14 | PASS | rejected | authority: workspace field in the body is rejected |
| 15 | PASS | rejected | B-04.1: more than 20 context items rejected |
| 16 | PASS | rejected | B-04.1: goal over 16,000 characters rejected |
| 17 | PASS | rejected | B-04.3: absolute URL status path rejected |
| 18 | PASS | rejected | B-04.3: path traversal in status path rejected |
| 19 | PASS | rejected | B-04.2: unknown payload field (engine identifier) rejected |
| 20 | PASS | rejected | B-04.2: payload of the wrong type for the event rejected |
| 21 | PASS | rejected | I-08: decision without binding digest rejected |
| 22 | PASS | rejected | B-05: status without state_version rejected |
| 23 | PASS | rejected | B-05: unknown state rejected |
| 24 | PASS | rejected | I-06: purge of more than 100 requests rejected |
| 25 | PASS | rejected | I-06: empty purge rejected |
| 26 | PASS | rejected | I-06: ambiguous status 'purged' rejected |
| 27 | PASS | rejected | M-03: missing comparison rule rejected |

Not yet tested: runtime behaviour (there is no implementation), the identity sequence against any real provider, and concurrency of idempotency reservation.

## 13. Open items and ownership (P1-033 stays open)

- Identity provider selection and verification (P1-018).
- Break-glass procedure design (section 10).
- Owner decisions on the provisional values: 72-hour reservation retention, response-time targets, token lifetime target, 90-day overlap window.
- A fresh independent review of draft 0.2.
- CI validation workflow, subject to owner approval.
- Legal review of retention and deletion before any customer pilot.

## 14. Non-authorisation

This draft does not authorise application code, an exposed endpoint, an identity-provider account, paid infrastructure, live customer data, production deployment or any change to the Phase 1 backlog beyond P1-033.
