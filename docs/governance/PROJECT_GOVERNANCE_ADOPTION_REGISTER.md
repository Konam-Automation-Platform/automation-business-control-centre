# KAP Project Governance Adoption Register

**Document ID:** KAP-GOV-003  
**Version:** 1.0  
**Status:** Initial adoption baseline  
**Last updated:** 2026-12-17

## 1. Purpose and scope

This register tracks governance adoption across the project repositories included in the current KAP rollout. It is not a complete inventory of every KONAM repository and does not grant execution authority. Parent policies remain authoritative in the [KONAM governance repository](https://github.com/Konam-Solutions/konam/tree/main/governance); KAP requirements are set out in [Inherited Policies](INHERITED_POLICIES.md) and [Structure Governance](STRUCTURE_GOVERNANCE.md).

## 2. Adoption register

| Project / repository | Adoption status | Project owner | Standing agent permission | Notes |
|---|---|---|---|---|
| [Konam Directory](https://github.com/Konam-Automation-Platform/konam-directory) | Merged — [PR #16](https://github.com/Konam-Automation-Platform/konam-directory/pull/16) | Unassigned | Unassigned | Directory, moderation and Browse/Search dependencies documented. |
| [Konam Browse](https://github.com/Konam-Automation-Platform/Konam-Browse) | Merged — [PR #2](https://github.com/Konam-Automation-Platform/Konam-Browse/pull/2) | Unassigned | Unassigned | Tor privacy protections; optional, user-controlled AI. |
| [Konam Search](https://github.com/Konam-Automation-Platform/konam-search) | Merged — [PR #4](https://github.com/Konam-Automation-Platform/konam-search/pull/4) | Unassigned | Unassigned | Search and crawling boundaries documented. |
| [PNG Alert](https://github.com/Konam-Automation-Platform/png-alert) | Merged — [PR #27](https://github.com/Konam-Automation-Platform/png-alert/pull/27) | Unassigned | Unassigned | Moderation, audit and release controls documented. |
| [CityHaus](https://github.com/Konam-Automation-Platform/CityHaus) | Merged — [PR #9](https://github.com/Konam-Automation-Platform/CityHaus/pull/9) | Unassigned | Unassigned | Phase 1 payment and provider-approval boundaries retained. |
| [Workflow Gateway](https://github.com/Konam-Automation-Platform/workflow-gateway) | Merged — [PR #61](https://github.com/Konam-Automation-Platform/workflow-gateway/pull/61) | Unassigned | Unassigned | Project governance and inherited policies adopted. |
| [Universal Software Customizer](https://github.com/Konam-Automation-Platform/universal-software-customizer) | Merged — [PR #138](https://github.com/Konam-Automation-Platform/universal-software-customizer/pull/138) | Unassigned | Unassigned | Project governance and inherited policies adopted. |
| [Konam RAG Engine](https://github.com/Konam-Automation-Platform/konam-rag-engine) | Merged — [PR #1](https://github.com/Konam-Automation-Platform/konam-rag-engine/pull/1) | Unassigned | Unassigned | Project governance and inherited policies adopted. |
| [KAP Portal](https://github.com/Konam-Automation-Platform/konam-automation-platform-portal) | Merged — [PR #1](https://github.com/Konam-Automation-Platform/konam-automation-platform-portal/pull/1) | Unassigned | Unassigned | Project governance and inherited policies adopted. |
| [PNG Materials Marketplace](https://github.com/Konam-Automation-Platform/png-materials-marketplace) | Merged — [PR #32](https://github.com/Konam-Automation-Platform/png-materials-marketplace/pull/32) | Unassigned | Unassigned | Project remains paused/on hold; governance adoption does not reactivate it. |
| [KonamCAD](https://github.com/Konam-Automation-Platform/konamcad) | Merged — [PR #14](https://github.com/Konam-Automation-Platform/konamcad/pull/14) | Unassigned | **BRANCH_AND_PR** | Specifically approved for KonamCAD only. No self-merge, release or deployment authority. |
| [PNG Public Services Assistant](https://github.com/Konam-Automation-Platform/png-public-services-assistant) | Pending — [PR #104](https://github.com/Konam-Automation-Platform/png-public-services-assistant/pull/104) | Unassigned | Unassigned | Populated project; governance PR is undergoing CI validation. Existing v1.1 delivery and approval boundaries preserved. |

## 3. Repository inventory notes

The KAP GitHub organization inventory also includes two currently empty repositories: [konamcad-foundation](https://github.com/Konam-Automation-Platform/konamcad-foundation) and [internal-governance](https://github.com/Konam-Automation-Platform/internal-governance). They are not counted as adopted project repositories because they contain no repository files or project governance baseline. Assess them when they are initialized and their purpose is confirmed. The KAP structure governance and adoption register remain maintained in the automation-business-control-centre repository.

## 4. Authority and permission rules

1. Merging governance documentation does not assign an owner or grant an agent permission level.
2. Unless explicitly recorded as approved, standing agent permission is **Unassigned**. Agents must not infer permission from repository access, CI configuration, previous actions or another project's permission.
3. **BRANCH_AND_PR** applies only to KonamCAD under its specific approval. It permits branch and pull-request work within scope; it does not permit merging, publishing releases or deploying.
4. Merging, production deployments, hosted migrations, destructive changes, spending commitments, legal/financial commitments and public releases remain subject to applicable task-specific approval.
5. Project owner, formal approver, financial threshold and review cadence remain **Unassigned** until confirmed by the appropriate authority.
6. Project controls may strengthen but may not weaken inherited KONAM/KAP policies. Exceptions require documented approval at the correct authority level.

## 4. Status definitions

- **Merged:** governance and inherited policy changes are on the repository's default branch.
- **Pending:** the change awaits required validation or adoption and is not yet on the default branch.
- **Not assessed:** no conclusion is recorded for repositories outside this rollout cohort.

## 6. Maintenance

Update this register when a governance PR is merged, an owner or permission is formally assigned, a project is added or retired, or an inherited policy changes materially. Record the source of each authority decision. Do not infer approval from a technical event.

This is an operational record. It does not amend the KONAM charter, create legal entities or independently confer authority.
