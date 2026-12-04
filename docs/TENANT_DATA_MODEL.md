# Konam Tenant Data Model

**Work item:** P1-017 — Tenant Data Model  
**Status:** Phase 1 logical model; no database migration authorised  
**Version:** 0.1

## 1. Purpose and ownership

Define the logical data model for platform organisations, tenants, users, memberships, products, subscriptions/entitlements and installations across managed-hosted and customer-hosted delivery.

The model is a design artefact. It does not select a database vendor, define a production physical schema, authorise a migration, or import customer data.

**Tenant** is the primary security and data-isolation boundary. **Organisation** represents the legal/business customer that may own one or more tenants (for example, separate environments or divisions). A user can belong to multiple tenants through explicit memberships. Membership in one tenant grants no access to another.

The platform control plane owns these platform records. Independent products own their domain data and integrate through versioned APIs; they do not share this database by default.

## 2. Entity relationship model

```mermaid
erDiagram
  ORGANISATION ||--o{ TENANT : owns
  PLATFORM_USER ||--o{ EXTERNAL_IDENTITY : links
  PLATFORM_USER ||--o{ TENANT_MEMBERSHIP : has
  TENANT ||--o{ TENANT_MEMBERSHIP : grants
  PRODUCT ||--o{ PRODUCT_VERSION : versions
  TENANT ||--o{ TENANT_SUBSCRIPTION : subscribes
  PRODUCT ||--o{ TENANT_SUBSCRIPTION : supplies
  PRODUCT_VERSION ||--o{ INSTALLATION : deployed_as
  TENANT ||--o{ INSTALLATION : owns
  TENANT_SUBSCRIPTION ||--o{ ENTITLEMENT_GRANT : grants
  TENANT ||--o{ ENTITLEMENT_GRANT : scopes
  ORGANISATION ||--o{ BILLING_PROFILE : may_have
```

This is a logical ERD. It deliberately omits physical columns, indexes, database-specific types, row-level security syntax and migration ordering.

## 3. Entity catalogue and data dictionary

| Entity | Purpose | Key attributes (logical) | Ownership / constraints |
|---|---|---|---|
| Organisation | Legal/business customer identity | organisation_ref, legal_name, display_name, status, country_code, created_at | Platform-owned; legal name optional until verified; avoid collecting registration documents in this model |
| Tenant | Isolated workspace/environment | tenant_ref, organisation_ref, name, environment_type, status, created_at, closed_at | Belongs to one organisation; unique tenant_ref; security boundary |
| Platform user | Human platform principal | user_ref, status, created_at, last_seen_at | No password or provider token fields; authentication handled by P1-018 |
| External identity | Link to an external identity provider | identity_ref, user_ref, issuer, subject, linked_at, status | Unique (issuer, subject); subject treated as opaque; provider choice remains P1-018 |
| Tenant membership | User's membership in a tenant | membership_ref, tenant_ref, user_ref, role_ref, status, invited_at, joined_at, revoked_at | Unique (tenant_ref, user_ref); role semantics and permission grants owned by P1-018/P1-021 |
| Product | Platform product catalogue entry | product_ref, slug, name, status | Stable product identity; no customer-specific data |
| Product version | Immutable product release metadata | product_version_ref, product_ref, version, compatibility, release_state, released_at | Unique (product_ref, version); published versions immutable |
| Tenant subscription | Commercial subscription to a product | subscription_ref, tenant_ref, product_ref, status, starts_at, ends_at, billing_reference | One tenant/product subscription per active commercial arrangement; detailed lifecycle and pricing owned by P1-020 |
| Entitlement grant | Explicit capability/limit granted to a tenant | entitlement_ref, tenant_ref, subscription_ref, capability_key, limit_value, status, valid_from, valid_to | Tenant-scoped; policy engine validates current grant; detailed entitlement semantics owned by P1-020 |
| Installation | Product deployment/installation for a tenant | installation_ref, tenant_ref, product_version_ref, mode, status, region_ref, config_ref, created_at, updated_at | Mode is managed or customer-hosted; credentials are references only; no provider secret values |
| Billing profile | Commercial billing/contact reference | billing_profile_ref, organisation_ref, billing_country, currency_code, status | Minimal billing metadata only; payment instruments and financial data are out of scope |

### 3.1 Status and lifecycle vocabulary

| Entity | Suggested states | Notes |
|---|---|---|
| Organisation | pending, active, suspended, closing, closed | Activation may require owner/admin verification |
| Tenant | provisioning, active, suspended, closing, closed | Closing blocks new work; deletion/retention handled by explicit lifecycle policy |
| Platform user | pending, active, suspended, disabled | Identity provider remains authoritative for authentication status |
| External identity | active, unlinked, revoked | Issuer/subject are opaque; never parse or infer attributes from subject |
| Membership | invited, active, suspended, revoked | Revocation blocks new and resumed access under central policy |
| Product | draft, active, deprecated, retired | Product identity is stable |
| Product version | draft, review, published, deprecated, retired | Published version is immutable |
| Subscription | pending, trialing, active, past_due, suspended, cancelled, expired | P1-020 defines exact transitions and payment behaviour |
| Entitlement grant | pending, active, suspended, expired, revoked | Re-evaluate at use time; do not trust cached client state |
| Installation | planned, provisioning, active, degraded, suspended, decommissioning, decommissioned | Customer-hosted health may be reported asynchronously |

These are proposed logical states for review, not final implementation enums.

## 4. Relationships and integrity rules

1. Every tenant belongs to exactly one organisation.
2. A user may join multiple tenants only through a unique tenant membership.
3. An external identity is unique by issuer and subject; one external identity cannot silently map to multiple platform users.
4. Tenant-owned records carry a tenant reference. Where a record references another tenant-owned record, enforce a composite relationship including tenant reference so a foreign identifier cannot cross tenant boundaries.
5. A tenant cannot receive an entitlement from another tenant's subscription.
6. An installation must reference a product version that exists and is permitted by the tenant's current entitlement.
7. Product versions are immutable after publication. A new release creates a new version reference.
8. Deleting a user or tenant must follow retention, audit and legal-hold policy; do not cascade-delete audit evidence or financial records by default.
9. External identifiers and references are opaque, bounded values. Do not infer tenant, role or privilege from their format.
10. All state changes that affect membership, entitlement, installation or tenant status are audited through the platform audit model.

## 5. Tenant isolation and authorisation boundary

- Resolve tenant context from a validated principal and active membership; a caller-supplied tenant/workspace reference is only a selector.
- Enforce authorisation in API handlers and background workers, not only in UI or database row-level security.
- Use composite tenant-aware foreign keys and database policies as defence in depth.
- Every queue message, object reference, cache key, execution record and export must carry trusted tenant context.
- Platform operators have separate privileged roles and audited access; tenant administrators cannot access another tenant.
- Agent and service identities are not human memberships. Their grants are separately defined and bounded by P1-013/P1-015.
- A customer-hosted installation has a distinct installation identity and revocable credentials; it does not become a platform-wide service principal.

Detailed controls and negative tests are owned by P1-018, P1-021 and P1-022.

## 6. Data minimisation and ownership

The platform control plane stores the minimum records needed for identity references, tenant administration, product entitlement and installation governance.

Do not store in this model:
- customer conversation history or messages (Workflow Gateway owns its canonical conversation data);
- marketplace, school, public-service or other product-domain records;
- raw passwords, OAuth refresh tokens, API keys, private keys or plaintext integration credentials;
- full workflow payloads, files or model prompts by default;
- payment card/bank credentials or detailed financial transaction records.

Store references and bounded operational metadata where required. Retention, export, deletion and audit rules are specified by P1-023/P1-024 and relevant product contracts.

## 7. Managed and customer-hosted deployment modes

| Concern | Managed-hosted | Customer-hosted |
|---|---|---|
| Tenant record | Central Konam control plane | Central registration or supported customer-local control plane, decision pending |
| Identity/membership | Konam validates platform identity and membership | Konam validates installation identity and any delegated user context under approved model |
| Product data | Remains in the owning product/service | Remains in the customer's installation where agreed |
| Installation metadata | Region, version, health, configuration reference | Customer installation ID, version, connector health and support metadata |
| Secrets | Mediated central secret references | Customer-controlled secret references where agreed |
| Updates | Konam release and rollback policy | Customer approves and applies signed/versioned releases |

The exact central/local split is an architecture decision for later ADR review. Do not duplicate canonical user or tenant state without an explicit synchronisation contract.

## 8. Migration implications (design only)

Before any physical schema is created:
- P1-018 must decide authentication, identity linking, roles and revocation behaviour.
- P1-020 must define subscription and entitlement lifecycle and pricing boundaries.
- P1-021 must define tenant isolation controls and threat-model tests.
- P1-022 must define secret-reference and credential mediation boundaries.
- P1-023/P1-024 must define audit retention and recovery requirements.
- Product repositories must define API contracts and data ownership for any shared capability.

No hosted migration, production schema change, seed of real customer data or destructive data operation is authorised.

## 9. Acceptance evidence for P1-017

| Acceptance criterion | Evidence |
|---|---|
| ERD and data dictionary | Sections 2 and 3 |
| Tenant ownership and cross-tenant relationships explicit | Sections 1 and 4 |
| Constraints and lifecycle transitions documented | Sections 3.1 and 4 |
| PII minimised | Section 6 |
| Hybrid delivery supported | Sections 1 and 7 |
| Migration implications noted | Section 8 |

This is a logical data model for Phase 1 review. It is not a physical schema or migration plan.
