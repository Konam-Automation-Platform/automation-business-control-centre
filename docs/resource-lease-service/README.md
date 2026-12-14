# Resource Lease Service

**Status:** Proposed design; documentation-only branch/PR authorised. Not implementation-approved.

A control-plane coordination service for exclusive ownership of protected resources and safe coordination of concurrent workers in the exact `Konam-Automation-Platform` organisation.

- [Technical specification](RESOURCE_LEASE_SERVICE_SPEC.md)
- [Static review findings](REVIEW_FINDINGS.md)
- [Verification and acceptance plan](TEST_PLAN.md)
- [Static validation report](STATIC_VALIDATION_REPORT.md)
- [PostgreSQL provider evaluation](PROVIDER_EVALUATION.md)
- [Transaction and privilege design](TRANSACTION_AND_PRIVILEGE_DESIGN.md)
- [Adversarial security review](ADVERSARIAL_REVIEW.md)
- [OpenAPI 3.1 draft](../../schemas/resource-lease/v1/lease-api.openapi.yaml)
- [Proposed PostgreSQL schema](../../database/resource-lease/migrations/0001_initial_schema.sql)

PostgreSQL is the proposed transactional authority. Activepieces Tables are audit/visibility mirrors only. Provider credentials belong only to restricted adapters. Expiry never authorises automatic takeover; uncertain provider outcomes remain blocked until reconciled.

The global autonomous execution stop remains ACTIVE. Owner authorisation covers only this documentation/specification branch and PR. It does not authorise merging, workflow execution, database creation/migration, implementation, provider credentials, paid infrastructure, deployment or production use. SQL has not been executed by PostgreSQL; no runtime, concurrency, security or provider tests have been run.

- [Adversarial design corrections (revision 0.6)](DESIGN_CORRECTIONS.md)

**Readiness warning:** revision 0.6 specifies corrections to AR-01 through AR-14, but these are design contracts only. The current SQL migration is a non-deployable structural sketch and does not implement the controls. No general exactly-once provider side-effect guarantee is made. No database/runtime tests have been run; implementation, provisioning, merge and activation remain unauthorised. The global autonomous execution stop remains ACTIVE.
