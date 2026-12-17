# KAP Inherited Policies

**Document ID:** KAP-GOV-001  
**Version:** 1.0  
**Status:** Initial implementation baseline  
**Applies to:** Konam Automation Platform (KAP), its programmes, products, services, projects, repositories, agents and operational workflows  
**Parent authority:** KONAM group governance

## 1. Purpose

This document records the KONAM group policies inherited by KAP and explains how KAP implements them. It does not reproduce the parent policies. The parent repository remains the single source of truth for group-level requirements.

## 2. Authoritative inherited policies

KAP inherits the following policies and frameworks, including later effective versions:

| Parent policy ID | Authoritative document | KAP application |
|---|---|---|
| KONAM-CHARTER-001 | [KONAM Group Charter](https://github.com/Konam-Solutions/konam/blob/main/governance/GROUP_CHARTER.md) | KAP operates as a distinct structure within the KONAM group and respects the group's purpose, structure and reserved authority. |
| KONAM-POL-001 | [KONAM Global Principles](https://github.com/Konam-Solutions/konam/blob/main/governance/GLOBAL_PRINCIPLES.md) | Integrity, accountability, privacy, security, responsible AI, legal compliance, IP respect, transparency and continuous improvement apply to all KAP work. |
| KONAM-GOV-002 | [Policy Inheritance Model](https://github.com/Konam-Solutions/konam/blob/main/governance/POLICY_INHERITANCE_MODEL.md) | KAP inherits group requirements, adds local controls and cannot weaken or contradict parent policy. |
| KONAM-POL-002 | [Group Governance Policy](https://github.com/Konam-Solutions/konam/blob/main/governance/GROUP_GOVERNANCE_POLICY.md) | KAP maintains clear accountability, decision records, escalation, incident handling and assurance. |
| KONAM-GOV-003 | [Delegation and Authority](https://github.com/Konam-Solutions/konam/blob/main/governance/DELEGATION_AND_AUTHORITY.md) | KAP and its agents operate within delegated authority; reserved matters and approval gates remain with the designated authority. |
| KONAM-STRAT-001 | [Opportunity Creation Framework](https://github.com/Konam-Solutions/konam/blob/main/docs/OPPORTUNITY-CREATION-FRAMEWORK.md) | KAP's automation and AI capabilities support the group's opportunity-creation strategy without overriding structure-specific mandates. |

## 3. Machine-readable policy catalog

The [KAP policy catalog](POLICY_CATALOG.json) exposes the current KAP governance document IDs, versions, statuses and authoritative paths for automated inheritance checks. It complements this human-readable register and must be updated together with authoritative governance documents.

## 4. KAP implementation requirements

KAP must implement the inherited policies through its own operating procedures and technical controls, including:

1. **Human accountability:** Every consequential workflow has an accountable human owner. AI agents may perform delegated work but do not acquire legal authority or become substitutes for accountable decision-makers.
2. **Least privilege:** Agents, integrations, service accounts and users receive only the permissions needed for their assigned scope.
3. **Approval gates:** Explicit approval is required before actions designated as reserved or approval-controlled by parent policy or a project authority. This includes production-impacting, destructive, financially binding, legal, security-sensitive and externally committing actions unless an approved delegation expressly covers them.
4. **Traceability:** Material agent actions, decisions, approvals, exceptions, deployments and failures are recorded with sufficient context to reconstruct what happened.
5. **Security and privacy:** Secrets are not committed to repositories or exposed in logs. Personal, customer, learner, employee and business data are accessed and retained only for an authorized purpose and protected appropriately.
6. **Responsible automation:** Workflows use bounded tasks, validation, retries with limits, safe failure handling and escalation for uncertainty or unexpected high-impact outcomes.
7. **Verification:** Agents must not report a task as complete until the relevant result has been checked. Critical outputs receive proportionate independent verification.
8. **Change control:** Automation that changes code, infrastructure, permissions, data or production state follows the approval and release boundaries established for the affected project.
9. **Commercial integrity:** KAP must not make unauthorized commitments, incur unapproved expenditure, promise outcomes it cannot substantiate or misrepresent system capabilities.
10. **Open and reversible design:** Prefer documented interfaces, portable configurations and reversible changes where practical; record material dependencies and lock-in risks.

## 5. Local extensions and precedence

KAP may adopt stricter controls suited to automation platforms, AI agents, software delivery, infrastructure and connected services. A KAP extension applies locally and does not amend the parent policy.

If a local procedure conflicts with a parent requirement, the parent requirement prevails unless a formally authorized exception is recorded. Applicable law, binding legal instruments and contractual obligations take precedence over internal policy to the extent required.

## 6. Exceptions

An exception must record:
- the parent or local requirement affected;
- the business and technical reason;
- the scope, systems and people affected;
- risk assessment and compensating controls;
- accountable owner and approving authority;
- start date, expiry or review date; and
- rollback or remediation plan.

No agent may approve an exception to its own authority boundary. Exceptions to group-level policy require the authority identified by the parent governance framework.

## 7. Change and compliance review

The KAP governance owner maintains this register. On a material parent policy change, KAP identifies impacted programmes and repositories, assesses the effect, updates local controls and records completion. Reviews should also occur after significant incidents, material architecture changes or changes to legal or contractual obligations.

A repository commit records a change but is not, by itself, evidence of approval where a separate approval is required.

## 8. Related documents

- [KAP Structure Governance](STRUCTURE_GOVERNANCE.md)
- [KONAM Policy Register](https://github.com/Konam-Solutions/konam/blob/main/governance/POLICY_REGISTER.md)
- [KONAM Policy Inheritance Model](https://github.com/Konam-Solutions/konam/blob/main/governance/POLICY_INHERITANCE_MODEL.md)

## 9. Open governance items

- Assign and record the named KAP governance owner and policy approver.
- Map each active KAP programme and repository to an accountable owner and applicable controls.
- Define project-level risk tiers and approval thresholds without inventing group financial limits.
- Establish a standard decision and exception record.
- Verify technical enforcement of permissions, approvals, audit logs, secret handling and deployment controls.
