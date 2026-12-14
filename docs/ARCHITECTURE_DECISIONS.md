# Architecture Decision Register

Status labels describe the planning position; proposed choices are not implementation authorisations.

| ADR | Decision | Status |
|---|---|---|
| ADR-001 | GitHub is development control and version management, not the production workflow runtime. | Accepted planning decision |
| ADR-002 | Support hybrid managed-hosting and customer-hosted delivery. | Accepted planning decision |
| ADR-003 | Separate proprietary control plane from replaceable execution plane. | Accepted planning decision |
| ADR-004 | Activepieces Community Edition is the initial automation-engine candidate, conditional on validation. | Conditional |
| ADR-005 | Next.js and TypeScript are candidate customer-interface technologies. | Proposed |
| ADR-006 | Python and TypeScript are candidate platform-service languages. | Proposed |
| ADR-007 | PostgreSQL is the initial relational data foundation candidate; Supabase is a candidate platform. | Proposed |
| ADR-008 | Use API-first integration design and MCP-compatible tool integration where appropriate. | Proposed |
| ADR-009 | Tenant isolation is a foundational security requirement. | Accepted planning decision |
| ADR-010 | Centralise secrets and credential governance; do not expose raw credentials to agents unnecessarily. | Accepted planning decision |
| ADR-011 | Require human approval for high-risk AI-agent actions. | Accepted planning decision |
| ADR-012 | Prefer free-first/open-source components and avoid unapproved paid services. | Accepted planning decision |
| ADR-013 | Keep workflow definitions, engine adapters and product versions engine-neutral where practical. | Accepted planning decision |
| ADR-014 | GitHub Issues is the primary development backlog and handover system. | Accepted planning decision |
| ADR-015 | Validate PNG and international markets through staged research and experiments. | Accepted planning decision |
| ADR-016 | Adopt an AI-first, workflow-second problem-solving architecture coordinated by the Konam Capability Router. | Accepted strategic direction |
| ADR-017 | Use transactional resource-lease coordination for protected concurrent mutations, with provider operations mediated through restricted adapters. | Proposed; not implementation-approved |

### ADR-016 — AI-first, workflow-second problem-solving

**Decision:** Konam is an AI-powered problem-solving and workflow execution platform, not merely a catalogue of predefined workflows. The platform must support three complementary capabilities:

1. **AI Intelligence:** connected AI models may solve suitable requests dynamically through reasoning, conversation, document analysis, coding and authorised tool integrations, without requiring a predefined workflow.
2. **Workflow Automation:** reusable workflows handle recurring or deterministic tasks where consistent steps, triggers, integrations, business rules, approvals, monitoring or repeatable execution provide clear value.
3. **Konam Capability Router:** Konam's model-agnostic internal routing and orchestration capability assesses each request and selects direct AI handling, external tools/integrations, an existing workflow, a recommendation for a new workflow assessment, or a combination. It also determines when human approval is required. This internal capability is distinct from the separate customer-facing Workflow Gateway application.

The Konam Capability Router should progressively assess: (a) can AI safely solve this directly; (b) are external tools or integrations needed; (c) is an existing approved workflow suitable; (d) is a new workflow justified by recurring value or operational requirements; and (e) does the proposed action require human approval. It must not create a workflow merely because a problem appears in a catalogue.

**Governance boundary:** AI models, tools and workflow engines remain replaceable providers behind controlled interfaces. The Konam Capability Router must respect tenant context, entitlements, permissions, data policies, audit requirements, rate/cost limits and human-approval rules. Model output is not itself authorisation to perform an action. Workflow execution remains subject to the existing engine-neutral and security principles.

**Status and scope:** This is an accepted strategic architecture direction for future planning and specifications. It does not add a Phase 1 implementation deliverable, alter the approved 32-issue backlog, select a model/provider, approve a new workflow, or authorise implementation, spending, production use or scope expansion. Relevant existing specifications should reflect this principle when they are worked on within their already-approved scope.

## Decision safeguards
- ADR-004 is not a final commercial engine selection. P1-005 and P1-006 must establish technical fit and licensing/commercial suitability.
- Proposed technologies remain candidates until their validation issues are complete.
- Material changes require a recorded decision and owner approval.
- No ADR authorises paid subscriptions, production deployment, production migrations or out-of-scope implementation.


### ADR-017 — Resource lease coordination (proposed)

**Recommendation:** Use PostgreSQL transactional guard rows, leases, monotonic fencing counters, scoped idempotency, a durable provider-operation outbox and reconciliation for uncertain external outcomes. Activepieces Tables remain audit/visibility mirrors only. Provider credentials are held only by restricted adapters; direct worker write paths invalidate the safety model.

**Safety constraints:** Expiry is not automatic takeover. An uncertain provider result blocks successors until independently reconciled. The schema alone is insufficient: reviewed transaction functions, deferred guard/operation consistency enforcement, least-privilege roles and provider-specific failure tests are mandatory.

**Status:** Proposed design only. No database/provider selected, no migration or service implementation authorised, and no production use approved. See [Resource Lease Service](resource-lease-service/README.md). Separate owner approval is required for infrastructure and implementation.
