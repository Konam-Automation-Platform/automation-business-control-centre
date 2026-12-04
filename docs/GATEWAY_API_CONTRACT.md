# Gateway-to-Konam Internal API Contract (Draft 0.3)

> **Status: draft, revised 3 December 2026 after two independent reviews (Workflow Gateway issue #54). On 3 December 2026 the owner waived a further independent review, so draft 0.3 was self-checked by its author and has not been independently re-reviewed.** Konam owns this contract. It authorises no implementation, endpoint exposure, identity-provider configuration, paid infrastructure, live data or vendor selection. The machine-readable form is [gateway-api.openapi.yaml](../schemas/gateway-api/v1/gateway-api.openapi.yaml) (OpenAPI 3.1); the prose and the schema are revised together and must always agree. **P1-033 stays open** until the corrections below are reviewed and the remaining provisional decisions are resolved.

## Review follow-up index (second independent review, 2 December 2026)

| Finding | Where it is resolved |
|---|---|
| B-01 service credential security scheme | OpenAPI `gatewayServiceCredential` is an API key in the `Konam-Service-Authorization` header; section 4 |
| B-02 compatibility policy | Explicit service-credential-only exception; sections 3 and 4 |
| B-03 missing 404 responses | Added to submit, capabilities and purge creation; every workspace-scoped operation checked; section 4 |
| B-04 `status_path` traversal | Identifier pattern rejects `.` and `..`; negative tests for `/v1/requests/..` and `/v1/requests/.`; section 4 |
| B-05 approval fields | `parameters`, `data_scope` and `external_system` are now required, with an explicit `not_applicable` value; section 9 |
| B-06 completed purge proof | Conditional schema requires completion time, evidence and terminal per-request outcomes; `not_found` is a successful no-op; section 8 |
| B-07 idempotency retention | Never expires while non-terminal; at least 72 hours after terminal; reuse after expiry is a new operation; section 6 |
| B-08 cancellation semantics | Linearisation point, `cancel_outcome` and an aligned transition table; section 6 |
| B-09 user-token audience | Preferred resource-specific token, documented fallback with compensating controls; section 5.8 |
| B-10 test evidence | 77 cases in three classes, with CI, runtime and concurrency gaps stated; section 12 and the evidence file |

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
| Compatibility | `GET /v1/compatibility` | Supported client version range and comparison rule. **Service credential only** (an explicit exception, section 4) |
| Create purge | `POST /v1/purge-requests` | Asynchronous deletion of stored context for up to 100 requests |
| Get purge | `GET /v1/purge-requests/{purgeId}` | Progress and completion evidence |

## 4. Conventions

- **References** are opaque text, at most 128 characters, letters, digits and `. _ : -`, compared by exact match and never parsed. The complete values `.` and `..` are not valid identifiers.
- **Headers on every call:** `Authorization: Bearer <user access token>`, `Konam-Service-Authorization: Bearer <service token>`, `X-Workspace-Ref`, `Gateway-Client-Version` (required), optional `X-Correlation-Id`; `Idempotency-Key` on every write.
- **Credential policy (explicit):** every operation requires **both** credentials, with one exception. `GET /v1/compatibility` is a service-level operation with no user or workspace context, so it requires only the service credential and `Gateway-Client-Version`. It returns 200 with the supported range even to an unsupported client, so that client can report the problem; every other operation returns 426. In OpenAPI the service credential is an API key in the custom `Konam-Service-Authorization` header whose value is `Bearer <service token>`; HTTP bearer would use the standard `Authorization` header, which carries the user token.
- **Headers on every response, including errors:** `Konam-API-Version` and `X-Correlation-Id`; `Retry-After` on 429 and 503; `Idempotent-Replayed: true` on replays; `Deprecation` and `Sunset` (RFC 8594) when a version is being retired.
- **States:** `accepted`, `queued`, `running`, `awaiting_approval`, `succeeded`, `failed`, `cancel_requested`, `cancelled`, `timed_out`.
- **Errors:** one envelope with `code`, a safe `message`, `retryable` and `correlation_id`. Codes: `validation_error`, `authentication_error`, `authorization_error`, `not_found`, `quota_exceeded`, `conflict`, `idempotency_conflict`, `timeout`, `capability_unavailable`, `approval_required`, `payload_too_large`, `client_version_unsupported`, `service_unavailable`, `internal_error`.
- **HTTP mapping, applied identically in the OpenAPI file:** 400 validation, 401 authentication, 403 authorisation, 404 not found, 409 conflict, idempotency conflict and approval conflicts, 413 payload too large, 422 capability unavailable, 426 unsupported client version, 429 quota and rate limits, 500 internal, 503 unavailable, 504 timeout.
- **404 versus 403:** a resource in a workspace the caller cannot access, and a resource that does not exist, both return **404** and are indistinguishable. **403** is used only when the caller is an authenticated member who may already know the resource exists but lacks permission for that operation. This rule applies to every operation except compatibility, including submit, capability listing and purge creation, where an unknown or inaccessible workspace returns 404. Inside an accessible workspace, an unknown request ID in a purge is a per-request `not_found` result, not a 404.
- **Status reference:** responses return a relative `status_path` only. Clients resolve it against their configured Konam origin and must never follow an absolute URL or send credentials to another host. The path pattern rejects `.` and `..` as complete identifiers, so `/v1/requests/..` is invalid.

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
2. The provider issues a short-lived **user access token**: `sub` is the user, `azp` or `client_id` identifies the Gateway web client, with limited scopes. **Preferred:** the browser-held token is for the Gateway edge API only, and Gateway obtains a separate resource-specific token whose audience is the Konam API only through delegated (on-behalf-of) exchange, if the chosen provider supports it. **Fallback, assumed by this draft because exchange is beta and unverified in the leading candidate:** `aud` includes both the Gateway edge API and the Konam API, with the compensating controls in section 5.8. A token issued only for Gateway's audience is **never** accepted by Konam.
3. The browser calls the Gateway backend with that token. Gateway validates signature, issuer allow-list, audience, expiry, scopes and that `azp` is the registered web client. Gateway derives no authority from it.
4. The Gateway backend separately obtains a **service access token** for its own service client, by client credentials with private-key client authentication (or an mTLS-bound token). It is cached until near expiry and never sent to browsers.
5. Gateway calls Konam with **both** tokens: the user token in `Authorization` and the service token in `Konam-Service-Authorization`, plus the workspace selector, idempotency key, client version and correlation ID.
6. Konam validates **both tokens independently**, requires the user token's `azp` to be a registered Gateway client and the service token to identify the registered Gateway service client, and requires that the pairing is allow-listed. It then resolves membership for (user, selected workspace) from its **own records on every call**. An unknown workspace or a non-member returns 404; role, entitlement and policy are then checked.
7. Konam writes an authoritative audit record containing the **subject** (user), the **actor** (service client), the calling client (`azp`), the workspace reference, the operation, the correlation ID, the outcome and a hash of the token ID, never a token.

### 5.3 Validation rules and required claims

| Claim or rule | User token | Service token |
|---|---|---|
| `iss` | allow-listed issuer | allow-listed issuer |
| `aud` | the Konam API only (preferred) or the Konam API plus the Gateway edge API (fallback, section 5.8) | the Konam API |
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
- **Service credential lifecycle (provisional, separate from the user token):** service access tokens last at most 15 minutes and are cached by Gateway until near expiry; the private key used for client authentication is rotated at least every 90 days with two keys active during the overlap and immediately on suspected compromise; Konam's allow-list of registered service clients limits the blast radius and a revoked client is refused on the next call.

### 5.6 Deliberately excluded
Token exchange (a beta feature in the leading candidate), shared secrets in headers, and cookie-based sessions. If a server-side session pattern is later chosen, cross-site request forgery protection becomes mandatory and the Gateway session decision (OD-3) must be reopened with owner approval.

### 5.7 Still to verify before any provider is chosen
Audience control, client identification claims, refresh-token behaviour, revocation and introspection behaviour, service-credential options and usage limits. These remain **unverified**; the ZITADEL spike stopped after one of eight checks.

### 5.8 Audience and resource boundary (B-09)

A browser holds the user token, so any audience that includes Konam makes that token a candidate for direct use against Konam. The design therefore limits what such a token can do:

- **Preferred:** resource-specific tokens. The browser token names Gateway only, and Gateway obtains a Konam-only token by delegated exchange, if the selected provider supports it. This is not assumed, because exchange is a beta feature in the leading candidate.
- **Fallback compensating controls (assumed by this draft):**
  1. **Konam requires both credentials on every call.** The service credential never reaches a browser, so a stolen user token alone is rejected with 401 and logged as a possible theft.
  2. **The Konam API is not reachable from browsers or the public internet.** Ingress accepts only Gateway's backend and other approved service networks (an exposure assumption to verify at deployment).
  3. **Strict scopes.** The user token carries only the scopes needed to submit, read, cancel and decide; no administrative or purge-all scope.
  4. **Short lifetime** (section 5.5) and **introspection** for sensitive operations.
  5. **Sender-constrained tokens** (proof of possession) are a future hardening where the provider supports them.
- **Residual risk:** if both a user token and the service credential were stolen together, the attacker could act as that user. Monitoring, rapid service-key rotation and the allow-listed pairing limit the exposure.
- The identity-provider choice stays open; none of these controls depends on a particular product.

## 6. Idempotency, concurrency and state (B-05)

- **Atomic reservation.** Konam reserves the idempotency key in one atomic step before accepting any consequential work.
- **Scope.** The key is scoped to authenticated principal, workspace, operation and target resource, so two users with the same key never collide or see each other's responses.
- **Replay.** Same key and same canonical request digest: the stored original response is returned with `Idempotent-Replayed: true`.
- **Conflict.** Same key with different content: 409 `idempotency_conflict`.
- **Concurrent duplicates.** A second call while the first is still processing receives 409 `conflict` with `Retry-After`; it never starts a second operation.
- **Retention (provisional).** A reservation **never expires while its operation is non-terminal**, and is kept for at least **72 hours after the operation reaches a terminal state**. The Gateway retry window (its own records last 48 hours) is contained inside that period.
- **Reuse after expiry.** Once a reservation has expired, the same key is treated as new and starts a new operation. Clients therefore generate a fresh key per user action and never reuse keys.
- **Allowed transitions.** accepted to queued, running, cancel_requested, failed or timed_out; queued to running, cancel_requested, cancelled, failed or timed_out; running to awaiting_approval, succeeded, failed, cancel_requested or timed_out; awaiting_approval to running, cancel_requested, failed, cancelled or timed_out; cancel_requested to cancelled, succeeded, failed or timed_out. `succeeded`, `failed`, `cancelled` and `timed_out` are terminal and immutable; `cancel_requested` is intermediate.
- **Linearisation point.** There is one total order of state changes per request, defined by the atomic commit that increments `state_version`. A cancel is a state change like any other.
- **Cancellation races and external side effects.** If completion commits first, the request is terminal and a later cancel returns **200** with the state and version unchanged and `cancel_outcome: too_late`. If the cancel commits first (`cancel_requested`), the engine may still report that the external action already completed; the request then ends `succeeded` or `failed` with `cancel_outcome: too_late`, because side effects that completed cannot be undone and must never be reported as cancelled. If the engine acknowledges the cancel instead, the request ends `cancelled` with `cancel_outcome: honoured`. `cancel_outcome` values are `not_requested`, `requested`, `honoured` and `too_late`.
- **Versioning.** Every state change increments `state_version`; clients reject anything not higher than their stored version, so stale or reordered updates cannot regress state.

## 7. Size limits (B-04.1)

Goal at most 16,000 characters; at most 20 context items of at most 16,000 characters each; **all text fields combined (goal, constraints and context content) at most 64,000 characters**; the whole body at most 256 KiB in UTF-8. Both caps are enforced by Konam, which returns 413 `payload_too_large`. The per-item limits alone do not bound the request; the cumulative caps do. Results are limited to 64,000 characters, with `truncated: true` when shortened. Files are reserved and not used in v1 (text-only first release).

## 8. Purge semantics (I-06)

- **What is purged:** for each listed request, stored context (goal, constraints, context items), result content, event payload text, derived summaries and caches under Konam's control. Provider-side deletion is not promised.
- **What remains:** minimal audit metadata only: request and correlation IDs, workspace and user references, timestamps, state history, a content digest and the purge record.
- **Asynchrony:** `POST /v1/purge-requests` returns **202 accepted**, never "purged". A replay of an already completed purge returns 200.
- **Failure and retries:** Konam retries failed items with backoff. Items that still fail keep the purge `in_progress` and are escalated to Konam operators; the status never reports completion while any item is outstanding.
- **Successful no-ops:** `not_found` for a request that does not exist in the caller's workspace, was already purged, or is masked is a successful no-op and counts as terminal success for completion. Only `completed` and `not_found` results are allowed in a completed purge, and the schema enforces completion time and evidence.
- **Proof of completion:** Gateway treats a deletion as complete only when `GET /v1/purge-requests/{purgeId}` returns `completed` with a `completed` result for every request, together with the evidence lists of what was cleared and what was retained.
- **Conversations:** Gateway sends one purge request per conversation, listing all linked requests (up to 100; larger conversations use several purge requests).

## 9. Approval presentation and binding (I-08)

A pending approval carries the action and target, the key parameters (an empty list means none), the data scope, the external system (the literal `not_applicable` when none is involved or the scope genuinely does not apply), stated consequences, risk level, policy version, expiry and a **binding digest**; the schema requires all of them, so a user can never be asked to approve with display information silently missing. It carries of the immutable action, target, parameters and policy version. Gateway shows these fields and forwards the user's decision with the digest. Konam rejects (409) any decision whose digest does not match what is currently pending, or whose approval has expired or been resolved. Gateway never approves, rejects or alters an approval itself.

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

## 12. Contract-test approach and evidence (M-04, B-10)

**Approach.** The OpenAPI file is validated in continuous integration once the owner approves a Konam workflow. Konam verifies the provider against the schema; Gateway runs consumer tests against a stub. Tooling is chosen in an implementation decision record.

**Evidence is recorded in four separate classes. Classes 1 and 2 now run automatically in CI; classes 3 (beyond those checks) and 4 do not exist.**

| Class | What it shows | Status on 3 December 2026 |
|---|---|---|
| 1. Schema and structure tests (manual) | The OpenAPI validates; 58 cases accept or reject examples as documented; structural checks on security, 404/403, headers, idempotency and compatibility | **58 of 58 as expected, manually on 3 December and automatically in CI on 4 December** |
| 2. Reference-model tests of the documented rules (manual) | Size limits including the cumulative cap, transition and cancellation races, and idempotency, run against a small reference model written from this document. This tests that the rules are precise and consistent, **not that any implementation obeys them** | **19 of 19 as expected, manually on 3 December and automatically in CI on 4 December** |
| 3. Automated checks in continuous integration | The class 1 and 2 checks, repeatable on every change | **Exists since 4 December 2026.** The workflow *Gateway API contract checks* was added in PR #45 (owner-approved). Its first run [passed all 77 cases](https://github.com/Konam-Automation-Platform/automation-business-control-centre/actions/runs/47313474520). Before that run, neither repository defined a workflow and the earlier PR heads had zero check runs. The workflow does not test implementations, providers or runtime behaviour |
| 4. Runtime integration tests | Authentication against a real provider, cross-workspace masking, concurrency of reservations, deletion behaviour | **None.** No implementation exists |

The full list of 77 cases is in the [test evidence record](GATEWAY_API_CONTRACT_TEST_EVIDENCE_2026-12-03.md). The manual runs of 3 December used an ad hoc copy of the same logic. The cases are now committed as `schemas/gateway-api/v1/tests/run_contract_checks.py`, an owner-approved addition beyond P1-033's documentation-only wording, and run in CI with pinned dependencies and read-only permissions (workflow added in PR #45 on 4 December 2026).

**Coverage added after the second review:** aggregate text over 64,000 characters, body over 256 KiB, `status_path` of `/v1/requests/..`, approval with missing display fields, a completed purge without evidence or completion time, 404 documented on every workspace-scoped operation, and the compatibility endpoint's credential and version-header policy.

**Not tested and not claimed:** runtime authentication, real token validation, concurrent idempotency reservation in a live system, deletion across real stores, and the behaviour of any generated client.

## 13. Open items and ownership (P1-033 stays open)

- Identity provider selection and verification (P1-018); the service-credential lifecycle values and the user-token lifetime target are provisional.
- The exposure assumption that the Konam API is unreachable from browsers must be verified at deployment.
- Break-glass procedure design (section 10).
- Provisional values (72-hour post-terminal idempotency retention, 90-day version overlap, 15-minute user and service token lifetimes, 90-day service key rotation, response-time targets): adopted as working defaults under the owner's standing delegation of technical decisions on 3 December 2026. They remain unverified against any provider or implementation and are open to change.
- CI validation workflow: **added** (PR #45, owner-approved). Whether to make that check **required** on `main` is a separate owner decision.
- Third independent review of draft 0.3: **waived by the owner on 3 December 2026; not performed.** An independent review is still advisable before any implementation relies on this contract.
- Legal review of retention and deletion before any customer pilot.

## 14. Non-authorisation

This draft does not authorise application code, an exposed endpoint, an identity-provider account, paid infrastructure, live customer data, production deployment or any change to the Phase 1 backlog beyond P1-033.
