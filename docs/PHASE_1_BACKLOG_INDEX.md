# Phase 1 Backlog Index

The 32 approved Phase 1 work items, plus P1-033 (a scope addition approved by the owner on 28 November 2026), are tracked in GitHub Issues. Internal identifiers (P1-xxx) are stable references; GitHub issue numbers are operational references.

## Epic 1 — Business Governance and Development Control
- [P1-001 — Business Master Register](../issues/1)
- [P1-002 — Technical Architecture Specification](../issues/2)
- [P1-003 — Development Governance](../issues/3)
- [P1-004 — Risk and Decision Register](../issues/4)

## Epic 2 — Technology and Licensing Validation
- [P1-005 — Activepieces Community Edition Evaluation](../issues/5)
- [P1-006 — Commercial Licensing Review](../issues/6)
- [P1-007 — Alternative Automation Engines Evaluation](../issues/7)
- [P1-008 — Infrastructure Feasibility](../issues/8)
- [P1-033 — Gateway-to-Konam Internal API Contract](../issues/36) — added 28 November 2026 by owner approval

## Epic 3 — Automation Engine Foundation
- [P1-009 — Engine-Neutral Automation Interface](../issues/9)
- [P1-010 — Workflow Template Standards](../issues/10)
- [P1-011 — Trigger and Webhook Architecture](../issues/11)
- [P1-012 — Execution Monitoring and Recovery](../issues/12)

## Epic 4 — AI Agent Framework
- [P1-013 — AI Agent Architecture](../issues/13)
- [P1-014 — Tool and MCP Integration Framework](../issues/14)
- [P1-015 — Agent Permissions and Human Approval](../issues/15)
- [P1-016 — AI Model Provider Abstraction](../issues/16)

## Epic 5 — Customer and Commercial Platform
- [P1-017 — Tenant Data Model](../issues/17)
- [P1-018 — Authentication and Authorisation](../issues/18)
- [P1-019 — Product Catalogue](../issues/19)
- [P1-020 — Subscription and Entitlement Model](../issues/20)

## Epic 6 — Security and Reliability
- [P1-021 — Tenant Isolation and Data Security](../issues/21)
- [P1-022 — Secrets and Credential Management](../issues/22)
- [P1-023 — Audit and Execution Records](../issues/23)
- [P1-024 — Backup and Recovery Strategy](../issues/24)

## Epic 7 — Initial Product Specifications
- [P1-028 — Shared Product Framework](../issues/25)
- [P1-025 — AI Business Enquiry Manager Specification](../issues/26)
- [P1-026 — AI Business Administration Assistant Specification](../issues/27)
- [P1-027 — AI Sales and Follow-up Assistant Specification](../issues/28)

## Epic 8 — Market Validation and Phase 2 Readiness
- [P1-029 — PNG Market Validation Plan](../issues/29)
- [P1-030 — International Market Validation Plan](../issues/30)
- [P1-031 — Commercial Pricing Experiments](../issues/31)
- [P1-032 — Phase 1 Readiness Review](../issues/32)

## Dependency and execution notes
- P1-017 depends on P1-002 only.
- P1-021 depends on P1-002 and P1-017.
- P1-015 depends on P1-013 and P1-021.
- P1-022 depends on P1-015 and P1-021.
- Execute P1-028 before P1-025, P1-026 and P1-027.
- P1-033 depends on P1-002 and P1-018.
- P1-032 is the mandatory Phase 1 exit gate and formally depends on P1-001–P1-031 plus P1-033. P1-033 must pass its specification/review gate before P1-032 can pass; no production implementation or deployment is required. Phase 2 still requires explicit owner approval.

## Recommended batches
1. P1-001–P1-004
2. P1-005–P1-008
3. P1-009–P1-016
4. P1-017–P1-024
5. P1-028, then P1-025–P1-027
6. P1-029–P1-031 and P1-033 (P1-033 depends on P1-002 and P1-018)
7. P1-032 — Phase 1 exit review, after all prerequisites are satisfied

## Label and milestone setup
The 21 project labels have been created and applied across the 32 approved Phase 1 issues and P1-033. All 33 issues are attached to the `Phase 1 — Platform Foundation` milestone. See the repository Labels page and milestone #1 for the live records.

## Batch 2 evidence
- [Activepieces CE Technical Evaluation](ACTIVEPIECES_TECHNICAL_EVALUATION.md) — P1-005; documentary review complete, runtime tests outstanding.
- [Activepieces Commercial Licensing Assessment](ACTIVEPIECES_COMMERCIAL_LICENSING_ASSESSMENT.md) — P1-006; preliminary assessment complete, written vendor clarification and legal review outstanding.
- [Alternative Automation Engines Evaluation](ALTERNATIVE_AUTOMATION_ENGINES_EVALUATION.md) — P1-007; documentary comparison complete, no engine selected, comparative runtime testing outstanding.
- [Infrastructure Feasibility Assessment](INFRASTRUCTURE_FEASIBILITY_ASSESSMENT.md) — P1-008; reference topologies and free-tier/cost-trigger assessment documented; provider, region and production design remain unselected.

These reports are preliminary research artefacts. They do not authorise production use, paid services, customer onboarding or final engine selection.
