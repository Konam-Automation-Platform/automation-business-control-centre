# Project Governance

## 1. Authority and roles
- Owner: JennyJoshua / Konam Automation Platform.
- Chief AI Architect, lead planner, implementation coordinator and independent reviewer: ChatGPT.
- All implementation agents or services operate only within explicitly approved scope and permissions.

## 2. Product and market direction
- Market: Papua New Guinea and international.
- Customer types: businesses and other organisations.
- Delivery: hybrid managed hosting and customer-hosted installations.
- Long-term ambition: a commercial automation platform and catalogue.
- Initial products: AI Business Enquiry Manager; AI Business Administration Assistant; AI Sales and Follow-up Assistant.

## 3. Core architecture principles
1. GitHub is the development control plane, not the production workflow runtime.
2. Separate the proprietary customer/business control plane from the replaceable workflow execution plane.
3. Keep automation-engine, AI-model and external-tool integrations behind replaceable adapters.
4. Apply an AI-first, workflow-second principle: use direct AI intelligence or authorised tools when sufficient; use reusable workflows when repeatability, triggers, deterministic steps, business rules, approvals or monitoring justify them.
5. Use a model-agnostic Workflow Gateway to assess and route requests among direct AI handling, external tools, existing workflows or a justified proposal for a new workflow; enforce human approval where required.
6. Treat tenant isolation, secrets protection, auditability and least privilege as foundational requirements.
7. Require human approval for high-risk agent actions.
8. Prefer open-source and free-first components where practical; do not incur paid costs without explicit owner approval.

These principles guide future planning and specifications. They do not, by themselves, create new Phase 1 deliverables or authorise implementation. The approved backlog and each issue's acceptance criteria remain the scope authority.

## 4. Phase 1 scope
Phase 1 includes governance, architecture, technical and licensing validation, engine evaluation, infrastructure feasibility, automation and agent framework design, tenant/data/security foundations, product specifications, market validation and Phase 2 readiness.

Excluded from Phase 1: full customer portal implementation; production launch/deployment; live customer onboarding; paid services/upgrades; production database migrations; payment processing; marketplace implementation; and irreversible external actions.

## 5. Approval gates
Explicit owner approval is required before:
- merging to main where approval has not already been granted for that specific scope;
- production deployments;
- destructive or irreversible actions;
- paid services, subscriptions, upgrades or material spend;
- material scope or architecture changes;
- hosted database migrations or production data changes;
- Phase 2 commencement.

## 6. Work management
- GitHub Issues is the primary backlog and handover system.
- Use small, reviewable batches.
- Each issue must state purpose, scope, exclusions, acceptance criteria, evidence/deliverables and dependencies.
- Record decisions in the architecture decision register.
- A completed issue requires evidence and review; merely writing a document does not satisfy an acceptance criterion unless the document is the intended deliverable.

## 7. Phase 1 exit
P1-032 is the mandatory readiness review. Completion of the backlog does not itself authorise Phase 2. The owner must explicitly approve the Phase 1 exit and Phase 2 scope.

## 8. Technology candidates (not commitments)
- Automation: Activepieces Community Edition is the initial candidate, subject to technical and commercial licensing validation. Alternatives include n8n, Node-RED, Kestra and custom orchestration.
- UI: Next.js and TypeScript are candidates.
- Services: Python and TypeScript are candidates.
- Data: PostgreSQL is the initial relational foundation candidate; Supabase is a candidate hosting/developer platform.
- Hosting/infrastructure: Cloudflare and suitable application hosting are candidates, subject to feasibility and cost review.

No candidate becomes a binding implementation choice until its relevant validation and approval issue is completed.
