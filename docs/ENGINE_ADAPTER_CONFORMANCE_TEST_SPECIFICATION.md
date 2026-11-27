# Engine Adapter Conformance Test Specification

**Internal tracking:** P1-009  
**Status:** Proposed Phase 1 test specification  
**Version:** 0.1  
**Related contract:** [Engine-Neutral Automation Adapter Interface](ENGINE_ADAPTER_INTERFACE_SPECIFICATION.md)

## 1. Purpose

Define a repeatable conformance suite that every workflow-engine adapter must pass before Konam treats it as compatible with the common contract. This document specifies tests and evidence; it does not implement a test harness or approve a runtime.

## 2. Test principles

- Use synthetic workflows, synthetic tenants and synthetic credentials only.
- Run against a local or otherwise explicitly approved non-production runtime.
- Test observable behaviour at the adapter boundary, not engine-specific internals alone.
- Verify both positive and negative cases.
- Record engine version, adapter version, contract version, configuration, date, environment and evidence for every run.
- A missing capability is acceptable only when declared and use cases requiring it are blocked.
- Never mark a security or isolation capability as supported without a passing test and recorded evidence.

## 3. Test profiles and gates

| Profile | Purpose | Required before |
|---|---|---|
| Contract unit | Schema, mapping and error-normalisation tests | Adapter code review |
| Adapter integration | Exercise adapter against non-production engine | Compatibility claim |
| Security and isolation | Verify identity, tenant and secret boundaries | Any multi-tenant pilot consideration |
| Reliability | Timeouts, duplicates, retries, cancellation and recovery | Reliability claim |
| Upgrade regression | Re-run suite after adapter or engine upgrade | Compatibility with upgraded version |

A full conformance result is **PASS**, **PASS WITH DECLARED LIMITATIONS**, **FAIL** or **NOT RUN**. Security-critical failures cannot be waived by a capability declaration.

## 4. Required test cases

### 4.1 Contract and capability negotiation

| ID | Test | Expected result |
|---|---|---|
| CAP-001 | Query capabilities using supported contract version | Valid capability document returned |
| CAP-002 | Query unsupported major contract version | Explicit compatibility error; no operation executed |
| CAP-003 | Mark a feature unsupported | Feature is reported as UNSUPPORTED and dependent request rejected |
| CAP-004 | Mark a feature unverified | Konam treats it as unavailable for policy decisions |
| CAP-005 | Return malformed capability document | Adapter fails closed and raises compatibility error |

### 4.2 Workflow lifecycle

| ID | Test | Expected result |
|---|---|---|
| WFL-001 | Create workflow binding | Opaque Konam reference maps to opaque engine reference |
| WFL-002 | Create immutable version | Version identity and definition digest preserved |
| WFL-003 | Validate valid version | Normalised validation success |
| WFL-004 | Validate invalid version | Stable findings with severity and safe location |
| WFL-005 | Publish unvalidated version | Rejected |
| WFL-006 | Activate published version | Normalised ACTIVE result |
| WFL-007 | Activate unsupported or missing version | Explicit NOT_FOUND / UNSUPPORTED result |
| WFL-008 | Create changed definition | New version; prior version remains unchanged |
| WFL-009 | Deactivate version | New executions prevented according to declared semantics |

### 4.3 Trigger lifecycle

| ID | Test | Expected result |
|---|---|---|
| TRG-001 | Register supported trigger | Binding returned with opaque reference |
| TRG-002 | Register unsupported trigger kind | UNSUPPORTED_CAPABILITY; no silent substitution |
| TRG-003 | Update and remove trigger | State change confirmed and auditable |
| TRG-004 | Deliver duplicate trigger event | Deduplication prevents duplicate logical dispatch or declares limitation and blocks unsafe use |
| TRG-005 | Submit unauthenticated or wrong-tenant trigger | Rejected before workflow execution |

### 4.4 Asynchronous dispatch and state mapping

| ID | Test | Expected result |
|---|---|---|
| EXE-001 | Dispatch valid request | ACCEPTED acknowledgement with execution and correlation references |
| EXE-002 | Dispatch same idempotency key twice | Same logical attempt; no duplicate side effect |
| EXE-003 | Dispatch same key with different payload | CONFLICT |
| EXE-004 | Poll queued/running/succeeded execution | Correct normalised states and monotonic event history |
| EXE-005 | Return unknown engine-native state | Safe UNKNOWN diagnostic; never mapped to success |
| EXE-006 | Poll unknown execution reference | NOT_FOUND without leaking other tenant data |
| EXE-007 | Dispatch invalid input schema | VALIDATION_FAILED before execution |

### 4.5 Retry and failure handling

| ID | Test | Expected result |
|---|---|---|
| RET-001 | Transient failure with retry permitted | Retry classification and bounded retry-after returned |
| RET-002 | Permanent validation or authorisation failure | retryable=false |
| RET-003 | Timeout after uncertain dispatch | Reconciliation by idempotency/reference before replacement attempt |
| RET-004 | Retry without Konam authorisation | Rejected |
| RET-005 | Retry after terminal non-retryable outcome | Rejected |
| RET-006 | Retry same attempt number/key | Deduplicated; no new attempt |
| RET-007 | Engine performs internal retry | Attempt count and retry visibility exposed; policy limits respected |
| RET-008 | Retry budget exhausted | No further attempt dispatched |

### 4.6 Cancellation and logs

| ID | Test | Expected result |
|---|---|---|
| CAN-001 | Cancel running execution | CANCEL_REQUESTED until confirmed terminal state |
| CAN-002 | Cancel completed execution | Already-terminal response; no false CANCELLED state |
| CAN-003 | Runtime lacks cancellation | Capability declared unsupported; dependent workflow blocked |
| LOG-001 | Retrieve bounded logs | Pagination and limits enforced |
| LOG-002 | Include synthetic secret in runtime error/log | Secret redacted before ordinary platform exposure |
| LOG-003 | Request logs across tenant boundary | Denied; no data disclosed |

### 4.7 Identity, tenant isolation and secrets

| ID | Test | Expected result |
|---|---|---|
| SEC-001 | Call adapter with invalid service identity | AUTHENTICATION_FAILED |
| SEC-002 | Call operation without required scope | AUTHORIZATION_DENIED |
| SEC-003 | Alter tenant reference in request | Rejected or replaced only from trusted platform context |
| SEC-004 | Attempt cross-tenant workflow lookup | NOT_FOUND or DENIED with no existence disclosure |
| SEC-005 | Attempt cross-tenant execution/log lookup | Denied; zero data leakage |
| SEC-006 | Pass raw secret in workflow metadata | Rejected by validation |
| SEC-007 | Use expired or wrong-tenant secret reference | Denied; no secret returned |
| SEC-008 | Inspect adapter logs and error payloads | No credentials or reusable tokens present |

### 4.8 Reliability and operational limits

| ID | Test | Expected result |
|---|---|---|
| REL-001 | Engine unavailable during dispatch | TRANSIENT_UNAVAILABLE; no false acknowledgement |
| REL-002 | Engine unavailable after acknowledgement | Existing execution reconciled when service recovers |
| REL-003 | Adapter timeout | TIMEOUT with outcome-known flag correctly set |
| REL-004 | Engine rate limit | RATE_LIMITED with bounded retry guidance |
| REL-005 | Payload exceeds declared limit | Rejected before dispatch |
| REL-006 | Concurrency limit exceeded | Explicit backpressure; no unbounded queue growth |
| REL-007 | Adapter restarts with accepted executions | Durable references and status reconciliation retained |
| REL-008 | Engine/adapter version upgrade | Full regression suite passes or compatibility is withdrawn |

## 5. Cross-cutting assertions

Every test must also verify as applicable:

- request, correlation, tenant, workflow, version, execution and attempt references remain consistent;
- engine-native IDs and error strings do not leak into public platform contracts;
- all state changes have timestamps and safe diagnostic references;
- platform-owned retry and approval decisions cannot be bypassed by the adapter;
- duplicate delivery does not create duplicate logical executions;
- unsupported capabilities fail explicitly;
- no secret, prompt or customer payload is unnecessarily logged;
- tenant context is derived from trusted platform identity, not untrusted workflow input.

## 6. Evidence record

Each conformance run should produce a machine-readable or tabular evidence record containing:

- adapter name and version;
- engine name and exact version;
- contract version;
- test profile and test IDs;
- environment and isolation configuration;
- execution date/time (UTC);
- PASS/FAIL/NOT RUN per test;
- redacted logs or evidence references;
- known limitations and unverified capabilities;
- reviewer and review date.

Do not attach production credentials, customer data or sensitive payloads to the evidence record.

## 7. Exit criteria

An adapter may be described as **contract-conformant** only when:

1. all mandatory contract and dispatch tests pass;
2. all security-critical tests pass;
3. every optional capability is declared accurately;
4. no hidden retries, silent feature degradation or duplicate side effects remain;
5. known limitations are documented and use cases depending on unsupported features are blocked;
6. evidence is reviewed and linked to the relevant engine evaluation issue.

Conformance is not production approval. Production use still requires the separate technology/licensing, security, infrastructure, reliability and owner approval gates.

## 8. P1-009 scope boundary

This document specifies tests only. It does not create an adapter implementation, executable test suite, runtime deployment, engine selection, paid-service commitment or production authorisation.
