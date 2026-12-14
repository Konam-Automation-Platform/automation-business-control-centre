# Resource Lease Service — PostgreSQL Provider Evaluation

**Revision:** 0.1  
**Status:** Research recommendation only; no provider selected or resource authorised.  
**Evaluation date:** 2026-12-14  
**Scope:** Isolated prototype backend for the exact `Konam-Automation-Platform` organisation.

## Executive recommendation

**Preferred candidate for a separately authorised prototype: Neon.**

Neon best matches the current constraints because it is already connected to the organisation, no project currently exists there, it has a usable free tier for bounded experiments, and its metered Launch plan avoids a fixed monthly minimum. This is a recommendation to evaluate—not an approval to create a project, store data, or enable any workflow.

Do not use a free database as the production authority for concurrent autonomous work. Before any live use, require a paid/production-appropriate service configuration, tested backups and restore, scoped access, private connectivity or an equivalent network boundary, monitoring, and explicit owner approval.

## Provider comparison

| Provider | Current entry-level economics | Relevant capabilities and limits | Assessment |
|---|---|---|---|
| **Neon** | Free: $0; 100 CU-hours/project/month, 1 GB/project, 5 GB egress/project. Launch: $0.106/CU-hour and $0.35/GB-month storage, with no monthly minimum. | Free compute scales to zero after 5 minutes and is capped at 2 CU. Launch can disable scale-to-zero. Scale adds stronger production-oriented controls including IP allow rules, metrics/log export and SLA options. | **Best prototype candidate.** Good cost control and independent project capacity. Free-tier pause/quotas make it unsuitable as a continuously available production control plane. |
| **Render Postgres** | Free: $0, 256 MB RAM, 100 connections, 1 GB storage; expires after 30 days. Paid entry: $6/month for less than 1 CPU and 256 MB RAM; storage may add cost. | Same-region Render services can use private networking. Paid databases have point-in-time recovery; Hobby workspace recovery window is 3 days. HA requires at least 1 CPU and adds a billed standby. | Good alternative if the API/worker is hosted on Render and private networking is decisive. Avoid its expiring free database for a durable lease authority. |
| **Supabase** | Free: 2 active projects, 500 MB database per project; projects pause after one week of inactivity. Pro starts at $25/month; extra projects start at $10/month. | Existing Konam Supabase capacity is already allocated to Konam Directory and CityHaus. Pro includes daily backups with 7-day retention. | Not the immediate choice. Do not pause or repurpose either active project to make room for this control plane. |

Prices and limits are provider-published figures observed on the evaluation date; verify them again before any purchase or provisioning. They exclude taxes, currency conversion and any optional add-ons.

## Illustrative Neon Launch cost

A continuously active 0.25-CU compute for a 730-hour month uses approximately 182.5 CU-hours:

- Compute: 182.5 × $0.106 = **$19.35/month**
- 1 GB storage: approximately **$0.35/month**
- Illustrative subtotal: **about $19.70/month**

This is a planning example, not a quote. Actual compute use depends on the selected size and runtime. A free-tier prototype would be constrained by 100 CU-hours per month and mandatory scale-to-zero.

## Security and architecture implications

Provider selection does not make the lease design safe by itself. The following remain mandatory regardless of provider:

1. PostgreSQL transactions and row-level locking for acquisition and state transitions.
2. Monotonic fencing tokens and checks at the controlled mutation gateway.
3. No automatic takeover on expiry; ambiguous provider outcomes remain blocked pending reconciliation.
4. Least-privilege service identities, separate runtime roles, restricted secrets and no provider-write credentials for ordinary workers.
5. TLS, backups, tested restoration, monitoring, retention and incident procedures.
6. The global autonomous execution stop, repository allowlist, task permissions and owner approval gates must be enforced by the application on every mutation path.
7. Activepieces Tables remain audit/visibility mirrors only, never the lock authority.

Neon publishes TLS 1.2+ in transit and AES-256 at rest. Render provides same-region private networking for services in its workspace. These provider controls are useful but do not replace application-level authorization, credential isolation or independent security review.

## Decision gates

| Gate | Required evidence | Current status |
|---|---|---|
| Prototype provider | Owner approves provider, account/project scope, region, budget ceiling and isolated synthetic-data purpose. | **Pending owner decision** |
| Prototype readiness | PostgreSQL migration parses and applies in disposable isolation; roles/functions are reviewed; concurrency, stale-token, idempotency, crash and recovery tests pass. | Not started |
| Production provider | Availability, private networking, backup/restore, monitoring, access controls, support and cost reviewed against expected workload. | Not evaluated for final selection |
| Activation | Platform-wide readiness and explicit owner authorisation to lift the global stop. | **Not authorised; global stop remains ACTIVE** |

## Recommendation

Keep Neon as the preferred prototype candidate, subject to a separate owner decision. Do not create a Neon project yet. If the owner later prefers keeping the entire control plane within Render, evaluate a paid Render Postgres configuration as the alternative. Do not use Supabase capacity by displacing Konam Directory or CityHaus.

This evaluation authorises no account changes, database creation, migration, credentials, paid plan, workflow execution, deployment, production use or autonomous activation.

## Provider references

- Neon plans and limits: https://neon.com/docs/introduction/plans
- Neon free-tier limits: https://neon.com/docs/introduction/free-tier
- Neon security: https://neon.com/security
- Render pricing: https://render.com/pricing
- Render free services and Postgres limits: https://render.com/docs/free
- Render private network: https://render.com/docs/private-network
- Render Postgres backups: https://render.com/docs/postgresql-backups
- Render Postgres high availability: https://render.com/docs/postgresql-high-availability
- Supabase pricing: https://supabase.com/pricing
- Supabase database-only project cost: https://supabase.com/kb/faqs/platform/database-only-cost
