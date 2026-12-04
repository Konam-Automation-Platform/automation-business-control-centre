# Activepieces Community Edition — Technical Evaluation

**Project:** Konam Automation Platform  
**Work item:** P1-005 (GitHub issue #5)  
**Review date:** 2026-11-25  
**Assessment status:** Preliminary documentary evaluation; runtime verification outstanding  
**Decision status:** Conditional candidate only — not an approved production engine

## 1. Executive assessment

Activepieces Community Edition (CE) is a credible candidate for the replaceable workflow-execution layer. Its documented capabilities cover event and schedule triggers, webhooks, integration actions, REST API access, custom TypeScript pieces, queued worker execution, and self-hosting with PostgreSQL and Redis.

The strongest fit is using Activepieces as a **hidden execution service behind Konam's own proprietary control plane and customer interfaces**. We should not expose the Activepieces flow builder to customers or make Activepieces Projects/RBAC the sole tenant-security boundary.

The documentary review does not establish production readiness. Runtime tests, isolation tests, backup/restore tests, load tests, and exact-version pinning remain mandatory.

## 2. Requirement-to-capability matrix

| Requirement | Documented capability | Assessment | Evidence / remaining work |
|---|---|---|---|
| Event triggers | Webhook and app-event triggers; webhook piece accepts HTTP methods including GET, POST, PUT and DELETE | Suitable | Verify webhook authentication, signature validation, replay protection and idempotency in our adapter |
| Scheduled triggers | Schedule and polling triggers | Suitable with caveat | Polling may introduce interval delay; document per-piece behaviour |
| Actions/integrations | Official catalogue lists 770+ integrations/pieces; HTTP and code steps and custom pieces are available | Strong coverage, not guaranteed complete | Confirm exact required apps/actions and inspect individual piece maintenance/licences |
| API control | REST API includes flow creation; API keys are documented | Promising | Test create/update/publish/enable/disable/run/status/log operations and permission scope |
| Extensibility | TypeScript piece framework; custom pieces can be packaged | Suitable | Build and verify one custom piece in a controlled environment |
| Worker execution | App, worker, PostgreSQL and Redis architecture | Suitable | Test worker restart, worker scaling, concurrency and graceful shutdown |
| Queueing | Redis-backed queue; worker concurrency and project rate-limiter settings | Suitable with operational risks | Redis persistence is important; rate limiting is off by default on self-hosted installs |
| Retry/recovery | Documented durable execution checkpoints and retry/replay behaviour | Promising | Test failures before/after side effects; prevent duplicate external actions with idempotency |
| Monitoring | Run history, worker health and queue health documentation | Partial | Determine which metrics and operational APIs are available in CE; do not assume paid audit logs |
| Secrets | Credentials encrypted with 256-bit keys; credentials are not exposed through a user-facing read API; sensitive values are masked in logs | Useful baseline | Verify encryption-key custody, rotation, tenant separation and redaction in our deployment |
| Multi-tenancy and Projects | Current official documentation identifies Projects and multi-tenancy as paid-plan features; do not assume they are available in free CE | Critical CE limitation | Konam must not rely on native Projects as its CE tenant boundary. Assess a Konam-owned isolation layer and/or separate customer instances; validate exact plan and release before any design commitment |
| Managed hosting | Self-hosting documented using Docker Compose, PostgreSQL and Redis | Technically feasible | Our team would own patching, availability, backups, monitoring, security and support |
| Customer-hosted delivery | Self-hosted installation is documented | Technically feasible | Need a supported packaging, upgrade, backup and customer responsibility model |
| Export/backup | Flows are versioned/exportable through documented mechanisms; database and environment secrets are stored separately | Partial | Test full restore including PostgreSQL, Redis queue state, files/object storage and encryption keys |

## 3. Deployment and operational prerequisites

Official self-hosting guidance currently specifies:
- Docker Compose v2.
- At least 2 vCPU and 4 GB RAM for the documented quick-start baseline.
- Application, worker, PostgreSQL and Redis services.
- Persistent PostgreSQL data and a persistent Redis queue.
- A secure, backed-up `AP_ENCRYPTION_KEY`; without it, stored connections cannot be decrypted even from a database backup.
- A public, correctly configured URL for external webhooks and app triggers.

This is a minimum documented starting point, not a production sizing recommendation. Actual resource needs depend on concurrent runs, payload size, integrations, retention and workload.

## 4. Important technical risks

1. **Tenant isolation:** Current official documentation lists Projects and multi-tenancy as paid-plan features, and worker groups as self-hosted Enterprise functionality. Do not assume free CE provides native Projects or a customer-isolation boundary. Even where paid Projects are available, they must not be treated as a complete substitute for Konam's own security architecture without testing. Self-hosted per-project rate limiting is disabled by default in the documented configuration.
2. **Queue durability:** Redis persistence matters. A Redis data loss can leave queued work stranded.
3. **Duplicate side effects:** Retry/replay can rerun a step whose external side effect completed just before a crash. Our own workflows must use idempotency keys, deduplication and safe retry policies.
4. **Secrets and backups:** Backups must include the encryption key in a separate, tightly controlled recovery process. Losing it makes stored connections unusable.
5. **Operational burden:** Self-hosting transfers upgrades, monitoring, backup, incident response and availability responsibilities to Konam or the customer.
6. **Piece quality and licensing:** The official catalogue is broad, but each integration must be checked for maintenance, API scopes, dependency and licence suitability.
7. **Version drift:** Pin an exact upstream release and commit before runtime testing; do not evaluate a moving `main` branch as if it were a reproducible release.

## 5. Recommended architecture use

Use Activepieces CE only as an execution adapter behind Konam's control plane:

- Customers interact with Konam-owned interfaces and APIs.
- Konam authenticates users and resolves tenant context before dispatch.
- The adapter maps engine identifiers and payloads to engine-neutral Konam identifiers.
- Customer-facing code does not receive platform-wide Activepieces API keys.
- Do not expose the Activepieces editor or allow customers to edit shared runtime flows.
- Do not make paid Activepieces Projects or multi-tenancy a prerequisite for the CE architecture. Design the adapter to enforce tenant ownership and authorisation independently; evaluate separate runtime instances where the risk assessment requires stronger isolation.
- Keep tenant, entitlement, credential-reference, approval and audit policies in Konam's control plane.
- Before any live customer workload, demonstrate tenant isolation and decide whether managed tenants require separate instances/runtimes.

## 6. Test plan — not yet executed

The following tests require a controlled Docker-capable environment and an exact pinned release. They are not claimed as completed.

1. Install CE using the official Docker Compose procedure; record release tag and commit SHA.
2. Confirm health endpoint, app, worker, PostgreSQL and Redis health.
3. Create a test project and a simple schedule-triggered flow.
4. Create a webhook-triggered flow; test authentication, invalid requests, payload limits and replay.
5. Execute a flow using at least two integrations and one HTTP action.
6. Exercise the REST API using a least-privilege test API key.
7. Cause a controlled step failure; inspect run history and retry behaviour.
8. Restart a worker during a long-running test; verify replay and duplicate-side-effect protection.
9. Load-test concurrent runs and observe queue depth, latency, memory and CPU.
10. Back up and restore PostgreSQL, Redis, files/object storage and encryption configuration; confirm credentials remain decryptable.
11. Create two synthetic tenants in the proposed Konam control-plane/adapter design; attempt cross-tenant access through every API, flow, log, connection and storage path. Do not assume CE Projects are available for this test; record whether isolation is enforced by Konam or by separate runtime instances.
12. Test upgrade and rollback from one pinned release to the next.

## 6.1 Reproducible GitHub Actions smoke harness

A manual-only, ephemeral GitHub Actions smoke harness is proposed in [P1-005 workflow](../.github/workflows/p1-005-activepieces-smoke.yml).

- It pins Activepieces CE 0.94.0 to the published linux/amd64 image digest.
- It creates random test-only API, encryption, JWT and PostgreSQL credentials at runtime; no secrets are committed or stored as repository secrets.
- It starts one app, one worker, PostgreSQL and Redis on an ephemeral GitHub-hosted runner.
- It checks the documented health endpoint, PostgreSQL readiness, Redis readiness, worker process state and worker restart recovery.
- It disables telemetry and tool-search, uses no customer data, does not create a flow or execute user-supplied code, and destroys all containers and volumes after the run. The app is reachable only on the ephemeral runner's loopback interface.
- It is triggered manually only; it does not run on pull requests and does not expose a public endpoint.

The upstream self-hosting guide specifies Docker Compose v2 and a minimum 2 vCPU / 4 GB RAM baseline, and documents the four-container app/worker/PostgreSQL/Redis topology and `/api/v1/health` check. The official 0.94.0 release and container package were published in late November 2026. Sources:
- https://www.activepieces.com/docs/install/options/docker-compose
- https://github.com/activepieces/activepieces/releases/tag/0.94.0
- https://github.com/activepieces/activepieces/pkgs/container/activepieces

**Status:** Workflow prepared for owner review; not yet executed. It is only a startup/health/restart smoke test. It does not replace the full runtime, API, webhook, retry/side-effect, load, backup/restore, upgrade or tenant-isolation test plan in section 6. P1-005 remains open until the workflow is run and the remaining tests have reproducible evidence.

## 7. Preliminary recommendation

**Conditional GO for a non-production technical prototype; NO-GO for production or commercial engine commitment at this stage.**

Activepieces CE is sufficiently capable to justify a prototype. The main unresolved technical concern is tenant isolation for Konam's managed-hosted model, followed by operational reliability and safe retry semantics.

P1-005 cannot be closed until runtime tests are executed and their results are recorded. Compare the results against alternatives under P1-007 before final engine selection.

## 8. Official evidence reviewed

- Licence: https://www.activepieces.com/docs/about/license
- Repository licence: https://github.com/activepieces/activepieces/blob/main/LICENSE
- Self-hosting: https://www.activepieces.com/docs/install/options/docker-compose
- Queue management: https://www.activepieces.com/docs/flows/managing-queues
- Durable execution: https://www.activepieces.com/docs/install/architecture/durable-execution
- Architecture overview: https://www.activepieces.com/docs/install/architecture/overview
- Security practices: https://www.activepieces.com/docs/admin-guide/security/practices
- Flow API: https://www.activepieces.com/docs/endpoints/flows/create
- Webhook piece: https://www.activepieces.com/pieces/webhook
- Custom pieces: https://www.activepieces.com/docs/build-pieces/building-pieces/overview
- Limits: https://www.activepieces.com/docs/install/reference/limits
- Pricing/features: https://www.activepieces.com/pricing
- Projects (explicitly identified as a paid feature): https://www.activepieces.com/docs/admin-guide/guides/structure-projects
- Enterprise license activation and paid-feature list: https://www.activepieces.com/docs/install/configure-operate/enterprise-license

**Limitations:** This is technical product research, not a penetration test, code audit, legal opinion, or production deployment approval.
