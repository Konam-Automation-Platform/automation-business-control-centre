# Konam Automation Platform — Infrastructure Feasibility Assessment

**Work item:** P1-008 (GitHub issue #8)  
**Review date:** 2026-11-25  
**Assessment status:** Documentary feasibility assessment; no resources provisioned  
**Decision status:** No cloud provider, paid tier, production topology or deployment region selected

## 1. Executive summary

Konam's approved hybrid model requires two infrastructure patterns:

1. **Managed-hosted:** Konam operates the control plane and execution services for customers.
2. **Customer-hosted:** The customer operates some or all execution components in its own environment, while Konam may provide product management, updates and limited control-plane coordination.

The platform must remain engine-neutral and must not make customer data, credentials or business workflows dependent on a single hosting provider.

**Main finding:** A free-first prototype is feasible using static hosting, serverless edge services and free database tiers. A continuously available production managed service is not realistically supported by the free tiers reviewed. Persistent workflow engines, databases with dependable backups, monitoring, secure secret management, recovery and support will create costs or require customer-provided infrastructure.

**Recommended direction:**
- Use Cloudflare Pages/Workers as a candidate for static delivery, lightweight API endpoints, webhook ingress and edge routing, subject to measured limits.
- Keep PostgreSQL as the relational data foundation. Supabase remains a candidate managed PostgreSQL platform for development and early validation, not an approved production database on its Free plan.
- Keep the execution engine on a separate persistent runtime. Activepieces documentation states a baseline of 2 vCPU and 4 GB RAM for its Docker Compose deployment; Kestra also documents a minimum of 2 vCPU and 4 GiB RAM. These requirements are incompatible with treating lightweight serverless/free web tiers as a drop-in production host.
- Keep the customer-hosted execution option deployable on a customer's own VM/server or supported container host, with a secure outbound connector where possible.
- Do not purchase or upgrade infrastructure during Phase 1. Obtain actual pricing, region and service commitments only when a bounded deployment decision is presented for owner approval.

This report does not authorise provisioning, paid services, production deployment or live customer data processing.

## 2. Requirements and design assumptions

### 2.1 Required capabilities
- Static customer/admin interfaces and a secure platform API.
- PostgreSQL-backed control-plane records.
- Durable execution state and queue/worker processing.
- Webhook ingress, schedules, event handling and outbound integrations.
- Tenant-scoped credentials and secrets.
- Audit logs, execution records, usage records and operational monitoring.
- Backups, tested restoration, upgrade/rollback and incident response.
- Managed and customer-hosted execution modes.
- Controlled deployment automation and environment separation.

### 2.2 Design constraints
- GitHub remains source control and development governance, not production workflow runtime.
- The control plane remains the authority for identity, tenants, entitlements, permissions, approvals and audit.
- The execution plane remains replaceable behind an adapter.
- PostgreSQL is the preferred relational foundation; Supabase is a candidate service, not a mandatory dependency.
- Prefer free/open-source options for evaluation, but do not represent a free tier as production-suitable where its limits contradict the service requirement.
- No paid service, upgrade, production resource or material expenditure is authorised by this assessment.

## 3. Reference topology — managed-hosted

The following is a logical reference topology, not a selected vendor stack.

```mermaid
flowchart TB
  C[Customer browser / mobile web] --> EDGE[CDN and static frontend]
  EDGE --> API[Platform API / identity boundary]
  API --> CP[Konam proprietary control plane]
  CP --> PG[(Managed PostgreSQL)]
  CP --> SEC[Secrets and credential mediation]
  CP --> AUD[Audit and usage records]
  CP --> Q[Durable dispatch / event queue]
  Q --> AD[Engine adapter]
  AD --> RUN[Persistent execution runtime]
  RUN --> INT[Customer and third-party integrations]
  RUN --> AI[Agent and model services]
  AI --> MOD[Model provider adapter]
  MOD --> LLM[Approved model provider]
  OPS[Monitoring, alerting, backups and restore] --> CP
  OPS --> PG
  OPS --> RUN
```

### 3.1 Responsibility boundaries
- **CDN/static frontend:** serves the user interface; contains no privileged secrets.
- **Platform API/control plane:** authenticates users and services, resolves tenant context, authorises every operation and owns business records.
- **PostgreSQL:** authoritative platform data store. Enforce tenant boundaries in application policy and database controls; do not rely only on UI filtering.
- **Queue/dispatch:** transports execution requests. It is not the authoritative record of business state.
- **Execution runtime:** performs workflow work in isolated runtime environments; receives scoped execution context, not unrestricted platform credentials.
- **Secrets layer:** stores encrypted credentials or references and mediates access. Secret values must not appear in source control, logs, prompts or ordinary workflow metadata.
- **Operations:** owns monitoring, backups, restore tests, patching, incident response and access reviews.

### 3.2 Recommended managed-hosting principles
- Separate development, staging and production accounts/projects and credentials.
- Use a durable database/outbox as the source of truth for queued work; treat queue delivery as potentially duplicated and design consumers for idempotency.
- Store workflow and execution references in Konam's database, not as assumptions tied to one engine's IDs.
- Use per-tenant authorisation and quotas at the control plane and adapter boundary.
- Do not assume a workflow engine's free/community edition provides customer isolation.
- Keep engine runtime network access restricted; outbound integration access should be controlled and logged.
- Keep database backups independent of the primary service and prove restoration before production.

## 4. Reference topology — customer-hosted

```mermaid
flowchart TB
  U[Customer users] --> UI[Konam product interface]
  UI --> CP[Konam control plane]
  CP --> META[(Konam tenant and product metadata)]
  CP --> REG[Customer installation registry]
  subgraph CUSTOMER[Customer-controlled environment]
    AGENT[Outbound connector / local agent]
    LOCAL[Local execution adapter]
    ENG[Customer-selected workflow engine]
    DB[(Customer database and execution state)]
    VAULT[Customer-controlled secrets]
    AGENT --> LOCAL
    LOCAL --> ENG
    ENG --> DB
    ENG --> VAULT
  end
  AGENT -->|Outbound authenticated TLS connection| CP
```

### 4.1 Recommended customer-hosted pattern
- Customer operates the workflow engine, its database/queue and customer credentials.
- A small Konam connector establishes an authenticated outbound connection to the Konam control plane or polls for authorised work. Avoid requiring inbound firewall openings where possible.
- The connector validates signed jobs, tenant/installation identity, expiry, replay protection and permitted action scope.
- Credentials remain in the customer's environment where the product and integration model allow.
- Konam receives only the minimum execution status and telemetry agreed with the customer.
- Customer is responsible for host availability, local backups, network access, OS/container patching and infrastructure security; Konam is responsible for product compatibility, signed releases, documented upgrades and support boundaries.
- The exact central-control-plane/customer-data split must be specified before implementation.

Customer-hosted does not mean customer receives Konam source code or unrestricted platform access. Packaging and licensing of the selected engine must be reviewed separately.

## 5. Infrastructure candidate assessment

### 5.1 Cloudflare Pages and Workers

**Potential role**
- Static frontend delivery and CDN.
- Lightweight API routes, authentication callbacks, webhook ingress and edge routing.
- Small event handlers and dispatch coordination.
- Secrets for Worker-level service credentials.

**Published free-tier constraints reviewed**
- Workers Free: 100,000 requests per day, 10 ms CPU time per HTTP request, 128 MB memory and 5 Cron Triggers per account.
- Pages Free: 500 builds per month, one concurrent build, 20-minute build timeout, up to 20,000 files per site and 25 MiB per individual asset.
- Queues Free: 10,000 standard operations per day; 24-hour message retention on Free. The documented queue limits include a maximum 15-minute consumer wall time, with CPU limits dependent on plan/configuration.

**Assessment**
- Good candidate for frontend delivery and lightweight stateless control-plane endpoints.
- Not a direct host for a conventional persistent Activepieces/Kestra app-worker-PostgreSQL-Redis stack.
- Free CPU limits may be restrictive for heavier authentication, server-side rendering, payload processing or agent tasks.
- Queue messages can expire after the Free retention period; business state and retry schedules must be persisted independently.
- Worker secrets are useful for service-level secrets but are not, by themselves, a complete tenant credential vault or a replacement for application-level authorisation.

**Conclusion:** Preferred candidate for edge/frontend functions, subject to implementation tests and current limits. Not the complete execution runtime.

Official sources:
- https://developers.cloudflare.com/workers/platform/limits/
- https://developers.cloudflare.com/workers/platform/pricing/
- https://developers.cloudflare.com/pages/platform/limits/
- https://developers.cloudflare.com/queues/platform/pricing/
- https://developers.cloudflare.com/queues/platform/limits/
- https://developers.cloudflare.com/workers/configuration/secrets/

### 5.2 Supabase managed PostgreSQL

**Potential role**
- PostgreSQL database for control-plane records.
- Authentication and database APIs, if their capabilities fit the platform's identity design.
- Storage for non-secret product assets where appropriate.

**Published Free-tier constraints reviewed**
- 500 MB database size per project.
- 5 GB egress and 1 GB file storage.
- Free projects can be paused after a week of low activity.
- Free plan has no automatic database backups; manual export/backup is the owner's responsibility.
- The current pricing page limits Free to two active projects.

**Assessment**
- Convenient for prototypes, schema experiments and non-production integration tests.
- Pausing, no automated backups and limited database capacity make Free unsuitable as the production system of record for paying customers.
- Manual backup processes are not equivalent to tested automated backup and recovery.
- Pro pricing and compute charges create a cost trigger; no upgrade is approved.
- Region availability and data-residency suitability must be checked for the actual customer markets and contractual obligations before any production selection.

**Conclusion:** Retain as a development/validation candidate only. Production suitability requires a separately approved plan, region, backup design, security review and cost assessment.

Official sources:
- https://supabase.com/pricing
- https://supabase.com/docs/guides/platform/free-project-pausing
- https://supabase.com/docs/guides/platform/backups
- https://supabase.com/kb/faqs/platform/free-plan-backups

### 5.3 Neon managed PostgreSQL

**Potential role**
- Alternative managed PostgreSQL for development, test branches and lightweight prototypes.
- Useful for evaluating schema migrations and isolated test databases.

**Published Free-tier constraints reviewed**
- 100 CU-hours per project per month.
- 1 GB storage per project, up to 20 GB across projects.
- 5 GB public network transfer per project.
- Compute scales to zero after 5 minutes of inactivity and cannot be disabled on Free.
- When compute/network quotas are exhausted, compute is suspended until the next monthly period or upgrade.

**Assessment**
- Attractive for branch-based development and ephemeral test environments.
- Scale-to-zero and quota suspension make Free a poor fit for a continuously available production control-plane database.
- It is a database service, not a replacement for the workflow engine, queue or application runtime.
- Production use requires a paid cost model and explicit backup/restore and region review.

**Conclusion:** Useful alternative for development/test; not a production recommendation on Free.

Official sources:
- https://neon.com/docs/introduction/pro-plan
- https://neon.com/docs/introduction/free-tier
- https://github.com/neondatabase/website/blob/main/content/faqs/free-plan-limits-and-quotas.md

### 5.4 Render free services

**Potential role**
- Preview deployments and temporary API experiments.
- Static hosting or short-lived demonstrations.

**Published free-tier constraints reviewed**
- Free web services spin down after 15 minutes without inbound traffic and take about one minute to spin up.
- Local filesystem changes are lost on restart, redeploy or spin-down.
- Free web services cannot use persistent disks or scale beyond one instance.
- Free Render Postgres expires 30 days after creation and does not include backups.
- Free web services receive 750 instance hours per workspace per month; outbound bandwidth limits can create charges or suspension.

**Assessment**
- Convenient for previewing applications, but sleeping services, ephemeral storage and expiring databases are unsuitable for production customer workflows or the platform's system of record.
- Do not use a local SQLite database or local file storage on a free web service for durable customer data.
- Do not rely on free Render Postgres for durable production records.

**Conclusion:** Preview/development only, not production infrastructure.

Official source:
- https://render.com/docs/free

### 5.5 Persistent VM/container host

**Potential role**
- Run the selected workflow engine and supporting persistent services.
- Run long-lived workers, queue consumers and customer-hosted connector services.
- Host a complete customer-controlled stack where needed.

**Evidence and constraints**
- Activepieces' official Docker Compose documentation describes a stack with application, worker, PostgreSQL and Redis and gives a minimum baseline of 2 vCPU and 4 GB RAM.
- Kestra's installation documentation gives a minimum baseline of 2 vCPU and 4 GiB RAM, and recommends Docker Compose with PostgreSQL for persistent local/server deployments.
- These are vendor minimums, not production capacity guarantees. Actual sizing depends on concurrency, integrations, execution history, file storage and workflow design.

**Assessment**
- A persistent VM or container host is the practical architecture for a conventional self-hosted workflow engine.
- A dependable managed production instance will generally require paid compute, persistent storage, backups, monitoring and network controls.
- Customer-hosted deployments can shift infrastructure cost to the customer, but introduce support, compatibility, patching and recovery responsibilities.
- No provider or instance size is selected in this report.

**Conclusion:** Required category of infrastructure for the execution plane unless a later engine test demonstrates an equally reliable alternative.

Official sources:
- https://www.activepieces.com/docs/install/options/docker-compose
- https://kestra.io/docs/installation
- https://kestra.io/docs/administrator-guide/requirements

## 6. Free-tier feasibility summary

| Component | Free-tier prototype feasible? | Free-tier production suitable? | Main reason |
|---|---|---|---|
| Static frontend/CDN | Yes | Potentially, depending on traffic, service terms and operational needs | Static content is low operational burden |
| Lightweight edge API | Yes | Conditional; workload and CPU limits must be tested | Request/CPU/cron limits |
| PostgreSQL on Supabase Free | Yes | No | Pause risk, 500 MB, no automatic backups |
| PostgreSQL on Neon Free | Yes | No | Scale-to-zero and compute/transfer quotas |
| Render free web service | Yes | No | Sleeps, ephemeral filesystem, no persistent disks |
| Render free PostgreSQL | Temporary testing only | No | 30-day expiry and no backups |
| Cloudflare Queues Free | Yes | Not as sole durable workflow state | 24-hour retention and daily operation quota |
| Activepieces/Kestra persistent engine | Local/temporary test may be possible | No, not on the free web tiers assessed | Persistent compute, worker, DB and queue requirements |
| Customer-hosted engine | Depends on customer hardware | Potentially, if customer provides and operates adequate infrastructure | Customer-owned capacity and support model |

**Conclusion:** Free tiers can reduce development cost and support early demonstrations. They do not collectively create a production-grade, zero-cost managed automation service.

## 7. Security, privacy and data-residency requirements

Before live customer data is accepted, the platform must:
1. Identify the legal entity, data controller/processor roles and applicable privacy obligations for each market.
2. Record the region of the control-plane database, backups, object storage, logs, model providers and execution workers.
3. Confirm whether customer contracts require PNG-local or other specific data residency. Do not assume a region is available or compliant without vendor confirmation.
4. Minimise central storage of customer business data in customer-hosted mode.
5. Encrypt data in transit and at rest; document key ownership, rotation, recovery and revocation.
6. Store tenant credentials in a controlled secret system or envelope-encrypted vault. Never store plaintext secrets in GitHub, database metadata, workflow definitions, prompts or logs.
7. Use separate service identities and least-privilege scopes for every tenant and execution.
8. Enforce tenant authorisation in API, database, queue, worker, object storage, audit and support tooling.
9. Redact personal data and secrets from telemetry; define retention and deletion rules.
10. Test backup restoration and incident recovery, not merely backup creation.

Cloudflare Worker secrets are encrypted secret bindings and should be preferred over plaintext environment variables for Worker-level secrets. They do not remove the need for tenant-level credential mediation and access controls.

## 8. Backup, recovery and operational ownership

### 8.1 Managed-hosted responsibilities

| Area | Konam responsibility |
|---|---|
| Application and runtime | Deploy, patch, monitor and roll back |
| Database | Access control, backup schedule, restore tests, migrations and capacity |
| Queue and workers | Durability, retry policy, idempotency, backlog monitoring and recovery |
| Secrets | Encryption, access mediation, rotation, backup/recovery of key material |
| Network | TLS, firewall policy, webhook validation, egress control and rate limits |
| Monitoring | Availability, error rates, latency, resource saturation and security alerts |
| Incident response | Triage, containment, communication, recovery and post-incident review |
| Customer support | Tenant-level status, data export/deletion and support access audit |

### 8.2 Customer-hosted responsibilities

| Area | Customer | Konam |
|---|---|---|
| Host/VM/network | Owns and operates | Provides documented requirements |
| Database and backups | Owns backup and restore execution | Provides supported schema, backup guidance and compatibility notes |
| Credentials | Owns customer integration credentials where agreed | Provides secure connector and permission model |
| Product/runtime releases | Approves and schedules installation updates | Publishes signed/versioned releases and upgrade guidance |
| Monitoring | Host and infrastructure monitoring | Product compatibility and connector telemetry, subject to agreement |
| Incident response | Local infrastructure and access incidents | Product defects and supported integration incidents |
| Data residency | Chooses local infrastructure subject to its obligations | Documents data flows and central metadata/telemetry sent to Konam |

### 8.3 Recovery objectives

No RPO or RTO is committed in Phase 1. P1-024 must propose realistic targets for each delivery model and tier. Targets must be tied to tested backup frequency, restore duration, retained copies and operational staffing.

## 9. Cost-trigger register

All cost triggers below are planning signals, not approval to spend.

| ID | Trigger | Likely cost category | Required response |
|---|---|---|---|
| CT-01 | Need always-on API or application without sleep | Paid application compute | Measure workload; compare provider and customer-hosted options |
| CT-02 | Need persistent execution workers and queue | VM/container compute and persistent storage | Benchmark at expected concurrency; include monitoring and backups |
| CT-03 | Database exceeds Free storage, compute, egress or uptime limits | Managed PostgreSQL plan/compute | Export usage and compare managed versus self-hosted total cost |
| CT-04 | Need automated backups, longer retention or point-in-time recovery | Database backup/PITR charges | Define RPO/RTO and compare independent backup costs |
| CT-05 | Queue exceeds free daily operations or retention window | Queue operations/retention | Reduce unnecessary messages; compare queue service and DB outbox |
| CT-06 | Need object storage, file retention or higher egress | Object storage and network transfer | Set per-tenant quotas and lifecycle policies |
| CT-07 | Need central secrets vault, KMS/HSM or key rotation controls | Secrets/key-management service | Threat-model and compare provider-native and self-managed options |
| CT-08 | Need production observability, log retention and alerting | Monitoring/log ingestion | Define signal and retention minimums; avoid logging sensitive payloads |
| CT-09 | Need multiple isolated customer runtimes | Additional compute, database and network resources | Compare per-customer instances against shared runtime with proven isolation |
| CT-10 | Need production SLA, support or compliance evidence | Support/compliance plan and operational staffing | Obtain vendor terms and customer demand before committing |
| CT-11 | Need PNG or customer-specific data residency | Region-specific hosting and data-transfer costs | Confirm available regions, data paths and legal requirements |
| CT-12 | Customer-hosted support becomes material | Release engineering, support and compatibility testing | Define supported versions and paid support boundaries only after owner review |

## 10. Recommended phased infrastructure approach

### Phase 1 — foundation and validation
- Keep current development services on free tiers where practical.
- Use synthetic data only.
- Build static/frontend and lightweight API experiments on free services.
- Use Supabase/Neon only for non-production schema and integration testing, with explicit backups of test data.
- Do not host a customer-facing production workflow engine on a sleeping free web service.
- Do not buy or upgrade infrastructure.

### Phase 2 — bounded prototype (requires separate approval)
- Select one managed control-plane environment and one persistent execution test environment.
- Use synthetic tenants and synthetic credentials.
- Pin versions and infrastructure configuration.
- Test queue loss, worker restart, duplicate delivery, backup restore, tenant isolation and upgrade rollback.
- Measure actual resource use and monthly cost.
- Keep the environment non-production and avoid live customer data.

### Phase 3 — controlled pilot (requires explicit owner approval)
- Only after licensing, security, product and market gates are passed.
- Use persistent infrastructure, automated backups and tested recovery.
- Define support hours, incident response, data retention, customer consent and service limits.
- Start with a small number of pilot customers and explicit data-processing agreements.
- Set spending limits and alerting before onboarding.

### Customer-hosted rollout
- Offer a documented installation package only after the selected engine's redistribution and licensing rights are confirmed.
- Publish supported OS/container/runtime versions, minimum hardware, network requirements, backup/restore and upgrade instructions.
- Provide an outbound connector with narrow permissions and revocable installation identity.
- Make customer responsibilities and support boundaries explicit.

## 11. Recommendations and unresolved decisions

**Recommended reference direction (not a final provider selection):**
1. Cloudflare Pages/Workers as the candidate frontend and lightweight edge/API layer.
2. PostgreSQL as the data foundation; Supabase remains a candidate managed service for development and later production evaluation.
3. Persistent, separately hosted execution runtime for managed service workloads.
4. Customer-hosted execution runtime for customers choosing to own infrastructure and credentials.
5. A Konam-owned outbound connector and engine adapter to preserve control and portability.
6. Independent backup and recovery processes, with tested restoration and documented RPO/RTO before production.

**Do not do the following:**
- Do not use Render Free PostgreSQL as a durable production database.
- Do not use sleeping/ephemeral free web services for production workers.
- Do not treat Supabase Free or Neon Free as production databases with guaranteed uptime/backups.
- Do not treat Cloudflare Queues Free as the only record of a workflow job or business transaction.
- Do not expose customer secrets to the browser, AI prompts, GitHub or general execution logs.
- Do not claim PNG data residency or compliance until provider regions and legal requirements are confirmed.
- Do not select a production provider or purchase a paid tier as part of this research task.

**Open decisions for later approval**
- Exact control-plane hosting provider and region.
- Managed PostgreSQL provider and backup arrangement.
- Execution engine and minimum production instance sizing.
- Queue choice and durable outbox/recovery strategy.
- Secret vault/KMS strategy.
- Customer-hosted connector protocol and support policy.
- RPO/RTO and service-level commitments.
- Data residency, privacy and regulatory obligations for target customer segments.

## 12. P1-008 completion status

This report provides:
- Reference topologies for managed-hosted and customer-hosted modes.
- Infrastructure component and responsibility boundaries.
- Current free-tier constraints and production suitability assessment.
- Security, privacy, backup and recovery requirements.
- Cost-trigger register and phased recommendations.

**P1-008 remains OPEN pending owner review and later validation.** No infrastructure was provisioned, no paid plan was enabled, no production deployment occurred, and no customer data was processed. Actual workload sizing, region suitability, vendor terms and cost estimates must be validated before any deployment decision.

## 13. Sources and review limitations

Official provider documentation reviewed on 2026-11-25 is linked throughout this report. Free-tier limits, pricing, feature availability and minimum requirements can change; re-check before implementation. Where exact costs are not fixed or workload-dependent, this report records a cost trigger rather than inventing an estimate.

This report is a documentary feasibility assessment. It is not a performance benchmark, security certification, legal opinion, provider commitment or production-readiness approval.


---

## 2026-12-02 independent free-tier and execution-capacity refresh

This addendum clarifies the implications of current official provider documentation reviewed on 2026-12-02.

### Render Free

Render explicitly says Free instances are intended for testing, hobby projects and previews, not production applications. Current documentation states that Free web services can restart at any time, cannot use persistent disks, cannot scale beyond one instance and do not support one-off jobs. Free Postgres is limited to 1 GB, expires 30 days after creation, and has no backups or managed connection pooling. Sources: https://render.com/docs/free

**Decision:** Retain Render Free for previews only. Do not use it as a durable workflow worker, persistent queue, or production system-of-record database.

### Supabase Free

Current official pricing lists a 500 MB database limit per project, 5 GB egress, no automatic backups and no point-in-time recovery on Free. Supabase's current pause FAQ says a Free project with too little database activity over a week can be paused. Sources: https://supabase.com/pricing and https://supabase.com/kb/faqs/platform/free-project-pausing

**Decision:** Suitable for prototypes and synthetic-data evaluation. Do not treat it as the sole production persistence/recovery layer for customer-critical automation.

### Execution-engine capacity

The Activepieces Docker Compose guide documents an application, worker, PostgreSQL and Redis topology and a 2 vCPU / 4 GB RAM quick-start baseline. This is a minimum starting point, not a production sizing guarantee. Source: https://www.activepieces.com/docs/install/options/docker-compose

**Decision:** A permanent Activepieces deployment does not fit the assumptions of a tiny, sleeping free web service. Use the ephemeral GitHub Actions smoke test for startup/health validation; any later persistent runtime prototype requires a separately approved environment and measured resource budget.

### Infrastructure gate

No provider, region, paid plan, production topology or customer data path is selected by this refresh. Before production, the owner must approve a costed design covering durable compute, database backups and restore, queue persistence, secrets/key custody, monitoring, tenant isolation, data residency, RPO/RTO and operational ownership.

**Status unchanged:** P1-008 remains OPEN. This is a documentary feasibility refresh, not a deployment, quote, security certification or production approval.
