# Resource Lease Service — Static Validation Report

**Revision:** 0.3-review | **Date:** 2026-12-14 | **Scope:** Static checks only.

## Passed
- OpenAPI 3.1 document parsed as JSON; JSON is also a YAML 1.2-compatible representation.
- All local component references resolved against the complete document.
- 10 operation IDs are present and unique.
- Every state-changing POST includes the shared Idempotency-Key header.
- Renewal schema passed JSON Schema meta-validation and representative valid, missing-field and unexpected-property cases.
- SQL structural assertions confirmed 6/6 expected integrity/trigger patterns.
- All artifacts are committed only to the documentation branch; no workflows or infrastructure were run.

## Not performed
- PostgreSQL parser/execution, transaction-function validation or role/privilege tests.
- Dedicated OpenAPI 3.1 conformance validator or generated-client compilation.
- Concurrency, deadlock, failure-injection, provider-adapter or penetration tests.
- Workflow runs, deployment, infrastructure creation or production data changes.

## Additional design-document checks (revision 0.4)
- Transaction and privilege design exists and is linked from the service README.
- Static assertions passed for atomic transition/event/idempotency requirements, UNKNOWN-operation quarantine, monotonic fencing, no automatic takeover, runtime role separation, no direct runtime table DML, emergency-stop/approval enforcement, and explicit acceptance gates.
- Branch comparison confirmed the review branch has no commits behind `main`; PR #51 remains open and in draft review.
- These checks validate documentation content and repository linkage only; they do not prove SQL behaviour, PostgreSQL grants, runtime identity, or external provider safety.

## Required before implementation
1. Execute the migration against the supported PostgreSQL version in an isolated disposable database.
2. Review non-login ownership and least-privilege API/dispatcher/reconciler/provider/auditor roles.
3. Implement deferred consistency enforcement so every unresolved operation is represented by the guard dispatch pointer.
4. Run the full acceptance plan and complete independent security review.
5. Obtain separate owner approval for implementation, infrastructure and activation.


## Adversarial review checks (revision 0.5)
- Added `ADVERSARIAL_REVIEW.md`, linked from the service README.
- Static review identified 10 critical/high design blockers and 4 medium findings. These are design-level findings, not runtime test failures.
- Added 12 adversarial acceptance scenarios to the test plan; the test plan explicitly states that none of these scenarios has been executed.
- No SQL was parsed/executed by PostgreSQL, no workflow was triggered, and no infrastructure or credentials were created.



## Adversarial design correction checks (revision 0.6)

- Added normative DESIGN_CORRECTIONS.md covering AR-01 through AR-14.
- Updated specification, transaction/privilege design, README, review findings and test plan to point to the normative contract.
- Expanded adversarial plan through A-033. All A-series scenarios remain explicitly NOT RUN.
- Existing migration remains a structural sketch and is explicitly non-deployable; no executable SQL fix is claimed.
- No PostgreSQL parser/execution, concurrency, provider mock, role, identity, reconciliation, workflow or deployment test was performed.

These are documentation consistency checks only; they do not close the adversarial findings or establish runtime safety.


## Additional correction (revision 0.7)
- Added sender/egress barrier requirements for delayed requests and explicitly retained indefinite quarantine where sender termination, in-flight request drainage or provider outcome cannot be proven.
- Superseded legacy guard-first lock order with idempotency reservation → sorted guards → lease → operation/attempt → event/result.
- Added A-034 and A-035. Both remain NOT RUN.
