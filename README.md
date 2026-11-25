# Konam Automation Platform — Business Control Centre

This repository is the primary governance and development-control workspace for Konam Automation Platform.

## Purpose
- Maintain the approved business and product direction.
- Hold the architecture and decision records.
- Manage the Phase 1 development backlog through GitHub Issues.
- Record risks, dependencies, approvals, evidence and readiness decisions.
- Provide a traceable control point for work across the platform repositories.

## Operating boundaries
GitHub is the development-control and version-management layer. It is not the production workflow execution engine.

The platform is planned as a proprietary control plane with a replaceable execution plane. Activepieces Community Edition is an initial candidate only; its capabilities and commercial licensing must be validated before adoption.

## Phase 1
Phase 1 covers governance, technical and licensing validation, architecture, automation and agent foundations, customer-platform data/security design, initial product specifications, market validation and a formal readiness review.

Phase 1 does **not** authorise full portal implementation, production deployment, live customer onboarding, paid infrastructure, production database migrations, marketplace/payment processing or a commercial commitment to an unvalidated automation engine.

The 32 approved Phase 1 issues are identified P1-001 through P1-032. Their actual GitHub issue numbers are authoritative after import.

## Governance and approvals
- ChatGPT acts as Chief AI Architect, lead planner, implementation coordinator and independent reviewer.
- Work is delivered in small, reviewable batches.
- Explicit owner approval is required before main merges, production deployments, destructive actions, paid services/upgrades, material scope changes and hosted database migrations.
- P1-032 is the mandatory Phase 1 exit gate. Phase 2 cannot begin without explicit owner approval.
- No issue assignment implies authority to bypass an approval gate.

## Backlog conventions
Each issue records its internal P1 identifier, epic, priority, purpose, scope, exclusions, requirements, acceptance criteria, deliverables, dependencies and approval constraints. GitHub issue numbers and URLs are used for operational tracking.

## Initial product priorities
1. AI Business Enquiry Manager
2. AI Business Administration Assistant
3. AI Sales and Follow-up Assistant

The initial target markets are Papua New Guinea and international markets. Delivery is hybrid: managed hosting and customer-hosted deployments. Target customers include businesses and other organisations.

## Repository structure
- `docs/PROJECT_GOVERNANCE.md` — governance, scope and operating rules.
- `docs/ARCHITECTURE_DECISIONS.md` — architecture decision register.
- GitHub Issues — execution backlog and evidence trail.

## Status
Governance and Phase 1 backlog setup. No product implementation is authorised by this repository bootstrap.
