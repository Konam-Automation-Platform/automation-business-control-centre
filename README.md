# Konam Automation Platform — Business Control Centre

This repository is the primary governance and development-control workspace for Konam Automation Platform.

## Purpose
- Maintain the approved business and product direction.
- Hold the architecture and decision records.
- Manage the Phase 1 development backlog through GitHub Issues.
- Record risks, dependencies, approvals, evidence and readiness decisions.
- Provide a traceable control point for work across the platform repositories.

## Ecosystem strategy
The owner-approved Konam ecosystem direction is documented in:
- [Konam Ecosystem Strategy](docs/KONAM_ECOSYSTEM_STRATEGY.md)
- [Konam Platform Architecture](docs/KONAM_PLATFORM_ARCHITECTURE.md)
- [Repository Implementation Plan](docs/REPOSITORY_IMPLEMENTATION_PLAN.md)
- [Ecosystem Roadmap](docs/KONAM_ECOSYSTEM_ROADMAP.md)

These documents establish portfolio direction and proposed cross-repository boundaries. They do not override existing project specifications, issue scopes, ADRs or approval gates.

## Governance documents
- [Business Master Register](docs/BUSINESS_MASTER_REGISTER.md)
- [Technical Architecture Specification](docs/TECHNICAL_ARCHITECTURE.md)
- [Cross-Repository Integration Specification](docs/CROSS_REPOSITORY_INTEGRATION_SPECIFICATION.md)
- [Gateway-to-Konam Internal API Contract](docs/GATEWAY_API_CONTRACT.md) (draft 0.1; provisional decisions; P1-033 remains tracked)
- [Engine-Neutral Adapter Interface (P1-009)](docs/ENGINE_ADAPTER_INTERFACE_SPECIFICATION.md)
- [Engine Adapter Conformance Test Specification](docs/ENGINE_ADAPTER_CONFORMANCE_TEST_SPECIFICATION.md)
- [Reference Adapter OpenAPI Schema](schemas/engine-adapter/v1/engine-adapter.openapi.yaml) (planning contract; not deployed)
- [Project Governance](docs/PROJECT_GOVERNANCE.md)
- [Development Governance and Delivery Standard](docs/DEVELOPMENT_GOVERNANCE.md)
- [Architecture Decision Register](docs/ARCHITECTURE_DECISIONS.md)
- [Risk and Decision Register](docs/RISK_AND_DECISION_REGISTER.md)
- [Phase 1 Backlog Index](docs/PHASE_1_BACKLOG_INDEX.md)

## Operating boundaries
GitHub is the development-control and version-management layer. It is not the production workflow execution engine.

The platform is planned as a proprietary control plane with a replaceable execution plane. Activepieces Community Edition is an initial candidate only; its capabilities and commercial licensing must be validated before adoption.

## Phase 1 — Platform Foundation
Phase 1 is active and tracks 33 work items: P1-001 through P1-032, plus owner-approved P1-033. The Phase 1 backlog index and GitHub Issues are the source of truth for issue status and acceptance.

Phase 1 covers governance, technical and licensing validation, architecture, automation and agent foundations, customer-platform data/security design, initial product specifications, market validation and a formal readiness review. Customer discovery and pricing validation should proceed during Phase 1 through P1-029 to P1-031, in parallel with technical foundation work.

Phase 1 does **not** authorise full portal implementation, production deployment, live customer onboarding, paid infrastructure, production database migrations, marketplace and payment processing, or a commercial commitment to an unvalidated automation engine.

P1-032 is the mandatory Phase 1 exit gate and now formally depends on P1-001 through P1-031 plus P1-033. P1-033 is a mandatory prerequisite to the exit decision: its Konam-owned Gateway-to-Konam API contract must be sufficiently complete, versioned, internally consistent and independently reviewed, with required owner decisions resolved or explicitly dispositioned. This requires no production implementation, deployed endpoint or hosted migration. Completion of the backlog does not itself authorise Phase 2; explicit owner approval is required.

## Initial product priorities
1. AI Business Enquiry Manager
2. AI Business Administration Assistant
3. AI Sales and Follow-up Assistant

These are candidate offers to validate, not an instruction to build all three simultaneously. The initial target markets are Papua New Guinea and international markets. Delivery is hybrid: managed hosting and customer-hosted deployments. Target customers include businesses and other organisations.

## Approval gates
- Explicit owner approval is required before protected merges where not already granted for the specific scope, production deployments, destructive actions, paid services/upgrades, material scope changes and hosted database migrations.
- P1-032 is the mandatory Phase 1 exit gate requiring explicit owner approval before Phase 2.
- Issue completion does not itself authorise Phase 2.

## Status
Phase 1 governance baseline and backlog established. Existing technical and licensing evaluation and API-contract work continues under its assigned issues. No production implementation or deployment is authorised by this repository bootstrap.
