# Konam Automation Platform — Alternative Automation Engines Evaluation

**Work item:** P1-007 (GitHub issue #7)  
**Review date:** 2026-11-25  
**Assessment status:** Documentary comparison; no comparative runtime benchmark completed  
**Decision status:** No engine selected; Activepieces remains a conditional candidate only

## 1. Executive summary

This report compares the five approaches named in P1-007: Activepieces, n8n, Node-RED, Kestra and custom orchestration.

The correct decision is not to select the tool with the most integrations or the most attractive editor. Konam needs an execution plane that can support a proprietary control plane, managed-hosted and customer-hosted delivery, tenant isolation, secure credential handling, reliable retries, observability, portability and a commercially viable licence.

**Preliminary conclusion:**
- Keep Activepieces CE in the candidate set, but do not assume its free edition includes Projects or native multi-tenancy. Current Activepieces documentation identifies those as paid features.
- Add Kestra as the strongest alternative for more demanding orchestration and worker architecture. Its Apache 2.0 open-source core is attractive, but its multi-tenancy and governance capabilities are Enterprise features.
- Keep n8n as a strong integration and workflow candidate, but its Sustainable Use License creates important boundaries for a customer-facing commercial platform. Some agency-style managed use is allowed; customer workflow configuration through Konam's UI/API/MCP/AI agents requires a commercial agreement under current vendor guidance.
- Keep Node-RED as a lightweight, permissively licensed option for event-driven integrations and embedded/custom runtimes, not as a turnkey multi-tenant commercial automation platform.
- Treat custom orchestration as a strategic complement and long-term option, not an immediate replacement for a mature workflow engine.

No candidate is approved for production or commercial adoption by this report. Runtime tests and exact use-case licensing confirmation remain necessary.

## 2. Evaluation criteria

| Criterion | What Konam needs |
|---|---|
| Workflow capability | Webhooks, schedules, event triggers, branching, reusable templates, long-running tasks, human approvals and safe retries |
| Integration coverage | Useful built-in connectors, HTTP/API support, maintainable extension model and predictable third-party terms |
| API and automation control | Stable APIs for creating, publishing, dispatching, cancelling and inspecting runs without exposing a vendor editor |
| Extensibility | Custom connectors, code tasks, SDKs and engine-neutral adapter support |
| Deployment | Practical self-hosting, customer-hosted operation, container support and controlled upgrades |
| Reliability | Durable queues, worker recovery, concurrency controls, idempotency support and observable failures |
| Security | Least privilege, secrets protection, auditability, secure webhook handling and isolation controls |
| Multi-tenancy | Ability to isolate customer workflows, credentials, execution records, logs, storage and resource limits |
| Commercial licence | Permission for paid managed services, customer-hosted delivery, redistribution and any embedding or white-labelling |
| Operational burden | Resource needs, database/queue complexity, upgrades, monitoring, backups and support effort |
| Portability | Ability to move workflow definitions and business logic between engines without rewriting the whole product |

The assessment below is documentary. No numerical score is assigned because a score would imply comparative hands-on testing that has not occurred.

## 3. Candidate comparison

### 3.1 Activepieces Community Edition

**Strengths**
- MIT-licensed core outside the separately licensed Enterprise directories.
- Visual workflow model and integration catalogue suited to common business automations.
- Webhooks, schedule/event triggers, REST API and custom TypeScript pieces.
- Self-hosted deployment documented with application, worker, PostgreSQL and Redis components.
- Plausible fit as a hidden execution service behind Konam-owned interfaces.

**Limitations and risks**
- Current official documentation identifies Projects and multi-tenancy as paid-plan features; they must not be assumed available in free CE.
- Worker groups and several governance/security controls are paid or Enterprise features.
- Managed multi-customer use as a hidden CE backend still requires written vendor clarification.
- Redis-backed queue durability, encryption-key custody, retry side effects, backup/restore and exact-version behaviour require runtime testing.
- Customer-hosted redistribution needs third-party licence and notice checks.

**Preliminary fit:** Promising for a controlled prototype; conditional for commercial managed hosting; no production approval.

Sources:
- https://www.activepieces.com/docs/about/license
- https://github.com/activepieces/activepieces/blob/main/LICENSE
- https://www.activepieces.com/pricing
- https://www.activepieces.com/docs/admin-guide/guides/structure-projects
- https://www.activepieces.com/docs/install/configure-operate/enterprise-license
- https://www.activepieces.com/docs/install/options/docker-compose
- https://www.activepieces.com/docs/flows/managing-queues

### 3.2 n8n Community Edition

**Strengths**
- Mature workflow automation product with a broad integration catalogue, API-centric workflows and custom nodes.
- Supports self-hosting and scaling patterns including queue mode.
- Strong workflow editing and execution inspection experience.
- Current licence FAQ explicitly permits some agency-style arrangements: the provider builds and operates workflows on its own instance for clients, clients may connect their own accounts, and clients receive outputs without editor access or workflow-logic control.

**Limitations and risks**
- Community edition uses the Sustainable Use License (SUL), not an OSI-approved permissive licence.
- Current official guidance says a commercial licence is required if customers can build or configure workflows through the n8n editor, Konam-owned UI, API, MCP or an AI agent acting for them.
- Hosting n8n as a service or white-labelling it also requires a commercial licence.
- Customer-hosted installation/management is treated differently from Konam hosting the service for customers; the customer chooses its own plan/licence.
- Enterprise features such as source-control environments and external binary storage may be plan-gated.
- The exact Konam model must be submitted to n8n for written confirmation, especially where customers connect their own accounts or configure product behaviour through Konam interfaces.

**Preliminary fit:** Strong technical alternative for Konam-operated workflows that Konam alone builds and controls. Commercial fit becomes more difficult if customers configure their own automations or if Konam exposes workflow configuration capabilities.

Sources:
- https://support.n8n.io/article/can-i-use-your-license-for-my-use-case
- https://docs.n8n.io/
- https://docs.n8n.io/hosting/securing/security-audit/
- https://docs.n8n.io/workflows/executions/all-executions/
- https://docs.n8n.io/source-control-environments/create-environments/
- https://github.com/n8n-io/n8n-docs/blob/main/docs/n8n-community-license/README.md

### 3.3 Node-RED

**Strengths**
- Core is licensed under Apache License 2.0, which generally permits commercial use, modification and redistribution subject to its terms.
- Lightweight, event-driven runtime with JavaScript Function nodes and a large community ecosystem.
- Supports HTTP endpoints, runtime administration APIs, pluggable storage and custom middleware.
- Can be embedded into existing Node.js applications.
- Useful for device, messaging, IoT, webhook and bespoke integration scenarios.
- Can disable the editor while retaining selected runtime/admin API capabilities.

**Limitations and risks**
- Node-RED is a low-code event-driven runtime rather than a complete multi-tenant commercial automation control plane.
- Tenant separation, per-customer quotas, credential vaulting, workflow catalogue, approval governance, execution history and product-level audit views would largely be Konam responsibilities or require additional components.
- Admin API access is powerful and must be tightly protected; runtime configuration and middleware require careful security engineering.
- Additional palette nodes have their own licences and maintenance/security risks.
- The Projects feature is for Git-backed flow files and does not constitute multi-tenant customer isolation. Node-RED runs one project at a time in the documented model.

**Preliminary fit:** Good permissively licensed building block for custom integration runtimes; weaker as a turnkey business workflow engine.

Sources:
- https://nodered.org/about/license/
- https://github.com/node-red/node-red/blob/main/LICENSE
- https://nodered.org/docs/api/
- https://nodered.org/docs/api/admin/methods/
- https://nodered.org/docs/user-guide/runtime/configuration
- https://nodered.org/docs/user-guide/runtime/securing-node-red
- https://nodered.org/docs/user-guide/projects/

### 3.4 Kestra Open Source Edition

**Strengths**
- Core project is Apache 2.0 licensed according to Kestra's official FAQ.
- Strong orchestration model using declarative YAML flows, code/no-code editing, plugins, schedules, event triggers and webhooks.
- Supports API-triggered execution and a broad plugin ecosystem.
- Architecture separates control-plane services from workers and uses a queue/repository abstraction.
- PostgreSQL or MySQL can be used for the queue/repository in the documented open-source configuration.
- Appears well suited to complex, long-running, data-oriented and infrastructure workflows.

**Limitations and risks**
- Multi-tenancy, SSO/RBAC, audit logs, secrets governance, worker isolation/groups and other enterprise controls are Enterprise features.
- Open-source core does not by itself provide the full commercial customer-isolation and governance model Konam requires.
- More infrastructure and operational concepts may be required than a simple business-automation product needs.
- Plugin-by-plugin maintenance, dependencies and licences still need review.
- Managed service and customer-hosted commercial packaging must be assessed against the exact licence and vendor terms, not inferred solely from the Apache 2.0 core statement.

**Preliminary fit:** Strongest alternative for advanced orchestration and worker architecture; commercial tenant governance may require Enterprise or a substantial Konam-owned control layer.

Sources:
- https://kestra.io/faq
- https://github.com/kestra-io/kestra
- https://kestra.io/pricing
- https://kestra.io/docs/architecture
- https://kestra.io/docs/architecture/server-components
- https://kestra.io/docs/workflow-components/triggers
- https://kestra.io/docs/enterprise/overview/enterprise-edition

### 3.5 Custom orchestration

**Strengths**
- Maximum control over tenant isolation, workflow contracts, execution state, credential mediation, approvals, audit, quotas and product integration.
- No dependency on an external engine's editor or commercial embedding model.
- Can be designed around Konam's engine-neutral adapter contract and product requirements.
- Can use open standards and replaceable infrastructure components.

**Limitations and risks**
- Highest engineering, testing, maintenance and support burden.
- Konam would need to implement durable execution, scheduling, event handling, retries, idempotency, concurrency, cancellation, dead-letter handling, logs, replay, workflow versioning, secrets, approvals and operational tooling.
- Reliability and security defects become Konam's direct responsibility.
- A premature custom engine would slow product validation and increase delivery risk.
- All dependencies and libraries still require licence and security review.

**Preliminary fit:** Strategic long-term control-plane capability; not recommended as the first full execution engine. Build only the proprietary pieces that create differentiated value, while delegating general workflow execution to a replaceable engine.

## 4. Cross-candidate decision matrix

| Candidate | Core licence posture | Managed service fit | Customer-hosted fit | Native tenant isolation | Overall role |
|---|---|---|---|---|---|
| Activepieces CE | MIT core; separate commercial features | Plausible but vendor clarification required for Konam multi-customer model | Plausible for MIT-only distribution with notices and dependency checks | Projects/multi-tenancy are currently paid features | Prototype candidate |
| n8n CE | Sustainable Use License; commercial licence for specified customer-facing/configuration use | Some agency-style service use allowed; customer workflow configuration requires commercial agreement | Customer can install/manage its own instance and select its licence | Do not assume CE provides the required commercial multi-tenant model | Strong conditional alternative |
| Node-RED | Apache 2.0 core; third-party nodes vary | Legally flexible core; Konam must build service controls | Permissive core redistribution subject to notices and dependencies | Not a turnkey tenant-isolation platform | Lightweight integration runtime |
| Kestra OSS | Apache 2.0 core; Enterprise feature layer | Core use appears permissive; enterprise tenant controls and exact service terms need validation | Core redistribution subject to Apache and dependency terms | Multi-tenancy is Enterprise | Advanced orchestration alternative |
| Custom | Konam-owned code plus dependency licences | Full design control | Full design control | Can be designed natively | Long-term strategic option |

**Important:** This table is a screening comparison, not a legal opinion. The exact build, distribution method, user journey, source-code paths, plan and vendor terms determine the final licence analysis.

## 5. Preliminary ranking by Konam use case

These are qualitative fit judgements, not benchmark scores:

1. **Activepieces CE — first prototype candidate:** already evaluated and potentially fast to test, but the paid Projects/multi-tenancy boundary and vendor confirmation are material blockers.
2. **Kestra OSS — first serious orchestration alternative:** strong architecture and Apache 2.0 core; validate whether its operational model is proportionate and whether Enterprise isolation costs are avoidable.
3. **n8n CE — integration-rich alternative:** very capable, but SUL boundaries must be mapped carefully to Konam's customer experience and credential-connection model.
4. **Node-RED — specialist runtime:** best suited to lightweight/event-driven or bespoke integration workloads rather than the entire commercial workflow platform.
5. **Custom orchestration — strategic option:** implement only where control, portability or differentiated requirements justify the cost.

This ranking does not override the P1-005 Activepieces evaluation or pre-select Kestra. Hands-on tests may change the order.

## 6. Recommended architecture direction

Keep the current architecture baseline:

- Konam owns the customer experience, identity, tenant model, product catalogue, entitlements, credential references, approval policy, audit records and usage accounting.
- A stable execution adapter mediates between Konam and any selected engine.
- Engine-specific IDs, APIs and workflow payloads remain behind the adapter.
- Do not rely on an engine's paid project/tenant feature as the only tenant security boundary.
- Do not expose a third-party workflow editor to customers unless the licence and product strategy explicitly support it.
- Keep customer credentials tenant-scoped and mediated; never place platform-wide engine credentials in customer clients or AI prompts.
- Maintain an engine-neutral workflow template format where practical, while acknowledging that advanced engine-specific features may not be portable.
- Keep the option to use different engines for different workload classes if justified by evidence.

## 7. Comparative proof-of-concept plan

After P1-008 infrastructure feasibility, run a bounded and repeatable test on at least the two leading candidates. No paid trials or production deployment without owner approval.

Use the same test workflows and test data:

1. Health and deployment: install a pinned release using a reproducible self-hosted method; record CPU, memory, storage and dependencies.
2. Trigger coverage: schedule, authenticated webhook, polling/event trigger and API-triggered execution.
3. Business workflow: receive a synthetic enquiry, validate it, classify it, route it and produce a response draft.
4. Integration: call one HTTP API and one representative external integration using synthetic credentials.
5. Credential isolation: verify one synthetic tenant cannot access another tenant's credentials or connections.
6. Execution isolation: attempt cross-tenant access to flows, execution IDs, logs, files and status endpoints.
7. Failure handling: test timeout, transient API failure, worker restart and retry after an external side effect.
8. Idempotency: verify duplicate webhook deliveries and replay do not cause duplicate business actions.
9. Observability: inspect run status, correlation IDs, structured logs and error detail available without paid-only features.
10. Backup/restore: restore database, queue/state, files and encryption configuration; verify credentials remain usable.
11. Upgrade/rollback: test a controlled version upgrade and rollback strategy.
12. Resource profile: measure idle and concurrent-run CPU, RAM, queue latency and throughput.
13. Adapter portability: implement the same minimal workflow through the engine-neutral adapter for each candidate.
14. Licensing checkpoint: map the exact user journey, API endpoints, source paths, dependencies and distribution model to the vendor's written terms.

Record exact release tags/commit SHAs, configuration, test data, test results, failures and limitations. Do not infer production readiness from a successful demo.

## 8. Open questions and decision gates

Before a final engine recommendation:
- Does Activepieces confirm in writing that the proposed hidden CE runtime and managed multi-customer arrangement are permitted?
- Can Konam achieve safe isolation without paid engine Projects, or would separate instances be operationally and economically necessary?
- Does Kestra's open-source feature set meet the minimum execution requirements without Enterprise multi-tenancy?
- Can n8n's permitted agency-style model support the planned products without customers configuring workflows or exposing their credentials through restricted paths?
- Does Node-RED's lightweight runtime reduce infrastructure cost enough to offset the custom control-plane work?
- What is the real resource and maintenance cost of each candidate under the same synthetic workload?
- Which engine offers the best balance of licence certainty, operational burden, reliability and portability for both delivery models?

## 9. Recommendation and status

**Recommendation:** Do not select a final engine yet. Retain Activepieces CE as a conditional prototype candidate and add Kestra OSS as the leading technical alternative for comparative testing. Keep n8n in the shortlist, but treat its SUL as a significant product-model constraint. Retain Node-RED as a specialist runtime and custom orchestration as a longer-term strategic option.

P1-007 should remain open until:
- the comparison is reviewed against P1-005 and P1-006 evidence;
- the infrastructure constraints in P1-008 are understood;
- a reproducible proof-of-concept plan is agreed; and
- the final recommendation identifies unresolved licensing, isolation and operational risks.

No purchase, paid subscription, production deployment, migration or final engine commitment is authorised by this report.

## 10. Sources and review limitations

Official vendor sources reviewed on 2026-11-25 are linked in the candidate sections above. Licence pages, pricing and feature matrices can change; re-check them against the exact release and deployment model before implementation.

This report is documentary research. It is not a source-code audit, security assessment, performance benchmark, legal opinion or production approval.


---

## 2026-12-02 independent evidence refresh

This addendum refreshes selected licence and product claims against current official sources. It does not replace the full comparison above.

### Confirmed licence and product boundaries

- **n8n:** Its official licence FAQ was updated 6 October 2026. It states that an agency may build and operate workflows for clients on its own instance under the stated conditions, provided clients cannot access the editor or change workflow logic. Hosting n8n as a service, white-labelling it, or allowing customers to build/configure workflows (including through a product UI, API, MCP or AI agent) requires a commercial licence. Treat the exact Konam customer journey as a vendor-confirmation item. Source: https://support.n8n.io/article/can-i-use-your-license-for-my-use-case
- **Node-RED:** Core is Apache 2.0, but its official security guidance states that the Admin API is accessible to anyone with network access if authentication is not configured. This is a material deployment-hardening requirement; licence permissiveness must not be mistaken for secure multi-tenant readiness. Sources: https://nodered.org/about/license/ and https://nodered.org/docs/security
- **Kestra:** Its official overview states that the engine is Apache 2.0 and documents a control-plane/worker architecture, PostgreSQL or MySQL options for the open-source edition, event/schedule triggers and execution observability. Its Enterprise documentation lists advanced tenant isolation, SSO/RBAC, worker isolation/groups and audit features as Enterprise capabilities. Sources: https://kestra.io/overview and https://kestra.io/docs/enterprise/overview/enterprise-edition
- **Activepieces:** The core/Enterprise licence split remains as documented in the existing P1-006 assessment. No written vendor clarification has been received in this review, so managed multi-customer CE use remains unresolved. Source: https://www.activepieces.com/docs/about/license

### Updated recommendation

Keep the execution plane engine-neutral. Continue the Activepieces CE smoke test only as an ephemeral, synthetic-data evaluation. Add Kestra OSS as the leading alternative for a comparative runtime proof of concept. Keep n8n conditional on the exact SUL use case and keep Node-RED as a specialist lightweight/event-driven option. Do not build a complete custom execution engine at this stage.

The first comparative proof of concept should measure the same synthetic workflow against Activepieces and Kestra: API create/trigger/status, webhook authentication and replay, retry after side effects, worker restart, concurrency/resource use, credential isolation, cross-tenant negative tests, backup/restore and upgrade/rollback. No live customer data or paid trials.

**Status unchanged:** P1-007 remains OPEN. This is documentary evidence, not a runtime benchmark, legal opinion or engine selection.
