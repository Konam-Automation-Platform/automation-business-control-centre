# ChatGPT and External Integration Registry

**Status:** Initial inventory and operating policy  
**Owner:** Konam Automation Platform  
**Control repository:** `Konam-Automation-Platform/automation-business-control-centre`  
**Review cadence:** At each material platform change, and before adding or removing an integration.

## 1. Purpose

This register controls which ChatGPT connections and external services are used across Konam and the user's other software projects. It exists to conserve the practical integration capacity available on the ChatGPT Free plan, reduce overlapping tools, and prevent unnecessary subscriptions or permissions.

This is an operational inventory, not proof that every provider account is currently authenticated or that every feature is available on every plan, device or region. Confirm connection status and required permissions in ChatGPT before relying on an app.

## 2. Operating rules

1. **Reuse before adding.** Check existing ChatGPT connections, GitHub Actions, and Activepieces before proposing another integration.
2. **One primary automation engine.** Activepieces is the primary cross-app automation candidate. GitHub Actions remains the repository CI/CD and scheduled repository-work layer. ChatGPT Automations are for assistant-side reminders and scheduled checks, not a replacement for application workflows.
3. **Prefer multi-project value.** Prioritise tools that support several active projects or provide a capability that cannot be met reasonably by the current stack.
4. **Connect only at point of need.** A directory listing or suggestion is not a reason to connect an app early.
5. **No silent removals.** Never disconnect or replace an integration until its dependencies have been checked and the owner explicitly approves the change.
6. **No unapproved costs.** No paid plans, subscriptions, API usage, upgrades, or billable resources without explicit owner approval. Check free-tier limits and usage charges first.
7. **Least privilege.** Grant only the permissions needed. Use read-only access where possible; require approval for writes, external messages, deployments, financial actions, and destructive changes.
8. **Keep a fallback.** Record the workflow affected and a practical fallback before replacing a critical integration.
9. **Respect project-specific restrictions.** TinyFish is not to be used in the PNG AI Voices workflow; use the direct GitHub connector for repository work and consider Composio only when GitHub cannot provide the required integration.
10. **Do not treat a connected app as blanket authority.** Project scope and owner approval gates continue to apply.

## 3. Current connected integration inventory

The following integrations were visible in the connected tool environment during the initial audit. Their presence does not imply every account scope or feature is authorised for every project.

| Integration | Primary role | Registry disposition |
|---|---|---|
| GitHub | Source of truth, repositories, issues, pull requests, CI coordination | **Core — retain** |
| Activepieces | Cross-app automation and integration orchestration | **Core — retain; primary automation layer** |
| ChatGPT Automations | Assistant reminders, recurring summaries and checks | **Core — retain; complementary only** |
| Supabase | PostgreSQL, Auth, storage and application backend | **Core — retain where project-approved** |
| Render | Application/API hosting and deployment | **Core — retain where project-approved** |
| Cloudflare | DNS, edge, security and related infrastructure | **Core — retain where project-approved** |
| Canva | Visual assets, documents and marketing materials | **Retain — use when needed** |
| Figma | Product/UI design and collaboration | **Retain — use when needed** |
| Notion | Knowledge capture and working documentation | **Retain — secondary; GitHub remains project source of truth** |
| Gmail | Email lookup and email workflows | **Retain — use when needed** |
| Neon | Alternative PostgreSQL infrastructure | **Retain only for projects already using it; avoid duplicate database adoption** |
| Massive | Financial/market data | **Specialist — use only for relevant research** |
| Replit | Rapid hosted prototyping | **Specialist — avoid duplicating established GitHub/Render delivery** |
| ParallelSandbox | Isolated cloud development/testing | **Specialist — use when a task requires it** |
| TinyFish | Browser automation/research | **Restricted by project policy; do not use for PNG AI Voices** |

## 4. Candidate integrations — not connected by this registry

These are candidates surfaced during plugin discovery. A suggestion does not install or connect them.

| Candidate | Potential value | Decision |
|---|---|---|
| PostHog | Product analytics, feature flags and user-behaviour insights across deployed apps | **Priority candidate, but defer connection until an active project has analytics instrumentation ready and ChatGPT capacity is confirmed** |
| Firecrawl | Website crawling and structured extraction for research/RAG pipelines | **Priority candidate, but defer until a specific crawler/RAG task requires it; compare with existing fetch and research methods first** |
| Sentry | Application error monitoring | **Evaluate later; not confirmed as an available ChatGPT app in the initial directory search** |
| Google Calendar | Calendar visibility and scheduling | **Optional; connect only when a real scheduling workflow is approved** |
| HubSpot | CRM and customer pipeline | **Defer until customer acquisition/CRM operations are active** |
| Airtable | Lightweight tables and operational tracking | **Do not add now; overlaps with the existing Supabase data direction** |
| Linear / Atlassian | Issue and project management | **Do not add now; GitHub Issues is the established backlog** |
| n8n / Make / Zapier | Alternative automation platforms | **Do not add now; would duplicate Activepieces without a demonstrated gap** |

Other apps may exist in the ChatGPT directory or become available later. Search the directory when a concrete project requirement appears rather than expanding this list speculatively.

## 5. Project capability routing

| Need | First choice | Fallback / condition |
|---|---|---|
| Repository changes, reviews, issues and PRs | GitHub connector | GitHub web interface if connector capability is missing |
| CI, tests, repository schedules and release workflows | GitHub Actions | Activepieces only for cross-app orchestration |
| Cross-app business workflows | Activepieces | A focused adapter or provider only when Activepieces cannot meet the requirement |
| Assistant reminders and recurring personal checks | ChatGPT Automations | Activepieces for workflows involving external apps or business systems |
| Database, authentication and application data | Existing project-approved Supabase or Neon instance | Do not move data or create another project without approval |
| Hosting and deployment | Existing project-approved Render / Cloudflare setup | No production change without explicit approval |
| Product analytics | PostHog, when approved and connected | Lightweight privacy-conscious server-side metrics until then |
| Website crawling and extraction | Existing project fetch/RAG pipeline first | Firecrawl when the required crawl/extraction capability justifies it |
| UI and visual design | Figma / Canva | Use only when the deliverable benefits from those tools |

## 6. Add, replace and remove decision gate

Before connecting a new app, record:
- the project and specific workflow requiring it;
- why current tools cannot reasonably do the job;
- whether the app works on the user's plan, region and Android workflow;
- free-tier limits, API quotas, credit-card requirements and likely cost triggers;
- requested OAuth scopes and whether read-only access is sufficient;
- the expected cross-project reuse;
- the fallback if the service becomes unavailable.

Before replacing or disconnecting an app, identify active workflows, credentials, scheduled jobs, repositories and project dependencies. Prepare a migration/fallback plan. Obtain explicit owner approval before disconnecting.

## 7. Initial decisions and next review

- Keep the existing core connections; do not add another general-purpose automation platform.
- Do not disconnect any current integration based only on this inventory.
- PostHog and Firecrawl remain deferred candidates; the earlier suggestions require the owner to complete connection in ChatGPT if and when selected.
- Revisit PostHog when a live project is ready for event instrumentation.
- Revisit Firecrawl when a defined RAG or research pipeline needs reliable multi-page crawling and extraction.
- Review the registry before any new plugin connection, replacement or removal.

## 8. Audit limitations

The initial audit used the integrations visible in the connected tool environment and plugin-directory search results. It did not inspect every provider account, billing plan, OAuth scope, scheduled automation, repository secret, or external service dashboard. Those require a separate targeted audit before any operational change.
