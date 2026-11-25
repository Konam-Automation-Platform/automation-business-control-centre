# Activepieces — Commercial Licensing Assessment

**Project:** Konam Automation Platform  
**Work item:** P1-006 (GitHub issue #6)  
**Review date:** 2026-11-25  
**Assessment status:** Preliminary source-based assessment; written vendor clarification and legal review outstanding  
**Decision status:** Conditional — no commercial engine approval

## 1. Executive conclusion

The current official materials distinguish the Activepieces MIT-licensed core from enterprise features and embedding capabilities governed by commercial terms.

The MIT licence is permissive and expressly allows use, modification, distribution, sublicensing and sale of copies, subject to preserving the copyright and permission notices. The repository also states that third-party components retain their own original licences.

This provides a plausible legal basis for commercially using and distributing the MIT-licensed CE core, including customer-hosted installations, provided Konam complies with notices and all applicable third-party licences.

However, **we must not assume that the MIT licence alone authorises embedding or white-labelling the Activepieces builder inside our customer-facing product**. Activepieces advertises a separate Embed offering, currently listed from USD 36,000/year. The vendor's public materials therefore require written clarification before any embedded-builder or similar product experience is designed.

This is not a legal opinion. Obtain qualified legal advice before commercial distribution or launch.

## 2. Licence layers

### 2.1 Core Community Edition

Official sources:
- https://github.com/activepieces/activepieces/blob/main/LICENSE
- https://www.activepieces.com/docs/about/license

The repository's top-level licence identifies code outside the stated enterprise directories as MIT-licensed. The MIT text permits use, copying, modification, publication, distribution, sublicensing and sale, subject to including the copyright and permission notice in copies or substantial portions.

Implications for Konam:
- Commercial internal use of the MIT core appears permitted.
- Using the core as an internal execution component in a commercial automation service appears supportable under the MIT text, subject to the precise product design and any other applicable terms.
- Customer-hosted distribution of MIT-licensed core code appears permitted if required notices are preserved.
- MIT does not require Konam to publish its own separate proprietary platform source code merely because it uses the MIT component.
- The licence does not grant Activepieces trademarks or rights in third-party components beyond their own licences.

### 2.2 Enterprise Edition code and features

The repository identifies `packages/ee/` and `packages/server/api/src/app/ee` as separately licensed.

The published Enterprise licence says production use requires agreement to the applicable Activepieces subscription terms or another governing agreement, and a valid Enterprise licence for the correct number of user seats. It also restricts copying, merging, publishing, distribution, sublicensing and sale of that Enterprise-licensed software absent the required licence.

Current official feature documentation (reviewed 2026-11-25) explicitly lists Projects and multi-tenancy among paid-plan features. The Projects documentation separately states that Projects are a paid feature. Worker groups are self-hosted Enterprise-only; the current paid-feature list also includes SSO, roles, SCIM, audit logs, secret managers, piece management, releases/Git Sync, global connections, embedding, custom branding/domains and template management. This is a feature/plan distinction: do not assume that every paid feature is necessarily implemented only in the `ee/` directories, and verify the exact release and plan before relying on any feature.

Implications:
- Do not copy Enterprise code into Konam products.
- Do not enable or depend on Enterprise-only features in a production deployment without a valid agreement.
- Treat Projects and multi-tenancy as paid features under the current published plan documentation; do not build a CE-only commercial architecture around their availability.
- Check the exact release's directory boundaries and licence files before each upgrade.
- Do not infer that a feature is MIT merely because it is present in the public repository.
- Do not assume CE includes Projects or native multi-tenancy; current official feature documentation lists both as paid-plan features.

### 2.3 Embedding and white-labelling

Official pricing currently advertises an Embed offering from USD 36,000/year for putting a flow builder, AI agents and integrations inside another product under the customer's brand.

Official overview and embedding documentation describe an embedded builder, provisioning, preset connections and customisation. This is distinct from using a hidden MIT CE runtime behind Konam-owned APIs and interfaces.

Implications:
- Do not plan to embed, white-label or expose the Activepieces builder in our own product under the assumption that CE's MIT licence settles the matter.
- Do not budget for or purchase Embed at this stage.
- Ask Activepieces in writing whether our proposed hidden-runtime architecture requires a commercial agreement.

## 3. Assessment against Konam's two delivery models

| Proposed use | Preliminary assessment | Conditions / unresolved points |
|---|---|---|
| Internal development and evaluation of CE | Likely permitted under MIT core | Preserve notices; avoid Enterprise-only code |
| Konam-operated managed service using CE as a hidden backend | Plausible under MIT core, but obtain vendor confirmation | No customer builder/editor; confirm multi-tenant/service-provider use, user counting, API usage and terms |
| Customers access a Konam-owned UI; Konam dispatches workflows through CE API | Plausible if only MIT functionality is used | Confirm that this is not treated as embedding or resale of the Activepieces platform |
| Customer-hosted CE installation supplied as part of a Konam solution | Plausible under MIT distribution rights | Preserve licence notices; include third-party notices; no Enterprise code; confirm trademarks and redistribution packaging |
| Customer directly accesses Activepieces builder/editor | Do not assume permitted as a CE commercial offering | Vendor written clarification; Embed/commercial terms may apply |
| White-label Activepieces builder under Konam brand | Treat as commercial/Enterprise use | Separate Embed offering is advertised |
| Use of Enterprise-only governance, RBAC, worker groups, audit or secret-manager features | Not approved under CE-only assumption | Requires feature-by-feature licence check and likely commercial licence |
| Distribution of modified Enterprise code | Not permitted without applicable licence | Do not proceed |

## 4. Third-party components and integration pieces

The root repository licence expressly says third-party components are licensed under their original licences.

Before redistribution:
- Generate and retain a software bill of materials (SBOM) for the exact release.
- Review direct and transitive dependency licences.
- Preserve required notices and attribution.
- Review each integration piece and any bundled SDK or client library used in the shipped product.
- Check whether any piece requires separate credentials, paid API access, or provider approval.
- Maintain an allowlist of approved pieces and versions.

The fact that a piece appears in the Activepieces catalogue does not by itself prove that every external service API may be commercially resold or used without separate provider terms.

## 5. Questions requiring written Activepieces clarification

Send these questions to Activepieces before committing to managed commercial use:

1. May Konam operate the MIT Community Edition as a hidden backend execution engine for a paid managed automation service, where customers use only Konam's proprietary UI and never access the Activepieces builder/editor?
2. Does that use require an Enterprise, Embed, OEM, reseller or other commercial agreement?
3. Does the answer change if one self-hosted CE instance serves multiple Konam customers, with tenant isolation enforced by Konam's control plane?
4. May Konam provide a customer-hosted CE installation as part of a paid implementation service, preserving all MIT notices and excluding Enterprise code?
5. What user, seat, project, execution-volume or service-provider restrictions apply to CE in those scenarios?
6. Which features in the current release are Enterprise-only, particularly projects, multi-tenancy controls, worker groups, audit logs, secret managers, custom roles, branding and embedding?
7. Are there trademark, branding or attribution rules beyond the MIT notice?
8. Can Activepieces provide a written feature/licensing schedule and confirm the correct licence treatment for the exact release we intend to evaluate?

Retain the written response in the project repository and have counsel review it.

## 6. Compliance controls if CE is retained

- Pin an exact release tag and commit SHA.
- Keep the upstream MIT licence and required notices with any redistributed copies.
- Maintain an SBOM and third-party notice bundle.
- Keep Enterprise directories and features out of CE builds unless separately licensed.
- Do not use Activepieces trademarks or imply endorsement.
- Do not embed or white-label the builder without a signed commercial agreement.
- Record every included piece and its licence/version.
- Re-check licences on every upstream upgrade.
- Keep Konam proprietary code and Activepieces source boundaries clear.
- Maintain an auditable vendor clarification and legal review record.

## 7. Preliminary recommendation

**Conditional GO for a non-production CE prototype and internal technical evaluation.**

**NO-GO for production adoption, customer-facing builder embedding, white-labelling, or Enterprise feature use until written vendor clarification and legal review are complete.**

For the initial product strategy, prefer a Konam-owned interface and control plane with Activepieces used only as a replaceable, hidden execution component. This reduces coupling to the builder but does not eliminate the need for vendor confirmation on managed multi-customer use.

P1-006 remains open until:
- Activepieces provides written clarification on the proposed managed and customer-hosted models;
- exact-version and third-party licence checks are completed;
- legal review is obtained where appropriate; and
- the owner approves the commercial engine decision.

## 8. Official evidence reviewed

- Main repository licence: https://github.com/activepieces/activepieces/blob/main/LICENSE
- Enterprise licence: https://github.com/activepieces/activepieces/blob/main/packages/ee/LICENSE
- Official licence explanation: https://www.activepieces.com/docs/about/license
- Current pricing and Embed offer: https://www.activepieces.com/pricing
- Embedding overview: https://www.activepieces.com/docs/overview/welcome
- Embedding documentation: https://www.activepieces.com/docs/admin-guide/guides/embedding
- Self-hosting documentation: https://www.activepieces.com/docs/install/options/docker-compose
- Third-party components statement: https://github.com/activepieces/activepieces/blob/main/LICENSE

**Limitations:** This is a preliminary, source-linked commercial licensing assessment, not legal advice or a binding interpretation from Activepieces.
