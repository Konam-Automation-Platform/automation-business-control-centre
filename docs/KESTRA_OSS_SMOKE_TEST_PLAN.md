# Kestra OSS — reproducible runtime smoke-test plan

**Work item:** P1-007 (GitHub issue #7)  
**Prepared:** 2026-12-02  
**Status:** Manual-only workflow proposed; not executed

## Purpose

Add a comparable, low-risk startup/health/restart smoke test for Kestra OSS alongside the Activepieces CE harness. This is an initial technical gate only; it is not a feature benchmark or production approval.

## Harness

Workflow: [p1-007-kestra-smoke.yml](../.github/workflows/p1-007-kestra-smoke.yml)

- Manual-only `workflow_dispatch`; no pull-request trigger.
- Pins Kestra OSS to the immutable `v2.0.14-slim` release tag.
- Uses a disposable GitHub-hosted runner and a single local-mode container.
- Exposes application port 8080 and management port 8081 only on runner loopback.
- Checks application `/ping`, management `/health`, and version endpoint `/version`.
- Restarts the container and repeats the health checks.
- Captures bounded diagnostic logs and removes the container.
- Does not mount the Docker socket, create a flow, execute scripts, expose a public endpoint, use customer data, or require repository secrets.

Official endpoint guidance: https://kestra.io/docs/administrator-guide/monitoring and https://kestra.io/docs/architecture/server-components/webserver

## Known constraints

- Kestra's documented minimum standalone requirement is 2 vCPUs and 4 GiB RAM; it does not avoid the free-tier compute constraint. https://kestra.io/docs/administrator-guide/requirements
- Management port 8081 is unauthenticated by default and must not be exposed outside a trusted network. The workflow binds it to loopback on an ephemeral runner only. https://kestra.io/docs/security-hardening
- This harness checks only container startup, health endpoints, version pinning and restart recovery. It does not prove workflow creation/execution, webhook behaviour, retries, durable persistence, worker isolation, tenant isolation, backup/restore, upgrades, throughput or security.
- Kestra local mode is used only for a smoke test. A separate PostgreSQL-backed test is required before making any comparison of persistence or recovery.
- The version pin is the official v2.0.14 release published 30 November 2026. https://github.com/kestra-io/kestra/releases/tag/v2.0.14

## Acceptance evidence still required

1. Successful manual workflow run with logs and exact runner/image details.
2. Same synthetic flow contract implemented in Kestra and Activepieces.
3. API create/validate/trigger/status checks.
4. Webhook authentication, replay and idempotency tests.
5. Failure/retry behaviour before and after a simulated side effect.
6. Container/worker restart during queued and active executions.
7. Persistence, backup/restore and upgrade/rollback tests using PostgreSQL.
8. Resource measurements under identical load.
9. Security and cross-tenant negative tests; do not infer OSS multi-tenancy from the single-tenant local smoke test.

**Decision:** No engine selection. Keep the adapter engine-neutral. P1-007 remains OPEN.
