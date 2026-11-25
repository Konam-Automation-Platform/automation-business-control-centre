# Konam Automation Platform — Business Master Register

**Document status:** Baseline business register  
**Phase:** 1 — Foundation and validation  
**Owner:** Konam Automation Platform  
**Control repository:** `Konam-Automation-Platform/automation-business-control-centre`

## 1. Business purpose and ambition
Konam Automation Platform is intended to become a commercial platform for delivering reusable, AI-enabled business workflows and agents. It will combine productised workflow capabilities with a proprietary customer and governance control plane, while keeping the workflow execution layer replaceable.

The long-term ambition is a platform and product catalogue serving Papua New Guinea and international markets.

## 2. Target markets and customers
- **Geographic scope:** Papua New Guinea and international markets, validated in stages.
- **Customer types:** Businesses and other organisations.
- **Initial wedge:** Practical business workflow automation and AI assistance that addresses identifiable operational problems.
- **Delivery model:** Hybrid — managed hosting and customer-hosted installations.

No market demand, willingness to pay or product-market fit is assumed to be proven until supported by research and customer evidence.

## 3. Initial product priorities
1. **AI Business Enquiry Manager** — assist with enquiry intake, classification, response drafting, routing, escalation and follow-up.
2. **AI Business Administration Assistant** — assist with routine administrative tasks, document preparation, reminders and coordination.
3. **AI Sales and Follow-up Assistant** — assist with lead capture, qualification support, follow-up drafting and pipeline visibility.

These are product priorities for specification and validation, not authorisation to build or launch them.

## 4. Business model and delivery principles
- Offer both managed-hosted and customer-hosted delivery options.
- Keep customer-facing products and commercial entitlements under a proprietary control plane.
- Use a replaceable execution plane for workflow runtime.
- Design for repeatable product templates and controlled customer configuration.
- Validate packaging, pricing, support requirements and unit economics before commercial commitments.

## 5. Platform architecture direction
- GitHub is the source-control, planning, governance and development-control environment. It is not the production workflow execution engine.
- The platform separates the proprietary control plane from the execution plane.
- Automation engines and AI model providers should be accessed through replaceable adapters.
- PostgreSQL is the initial relational data foundation candidate; Supabase is a candidate platform, not an irrevocable selection.
- Activepieces Community Edition is the initial automation-engine candidate only, subject to technical and commercial licensing validation.
- Next.js/TypeScript, Python/TypeScript, Cloudflare and suitable application hosting remain candidates pending relevant validation.

## 6. Strategic constraints
- Prefer open-source and free-first components where practical.
- Do not incur paid service, subscription or upgrade costs without explicit owner approval.
- Protect tenant data and credentials from the beginning; enforce least privilege.
- AI agents must have scoped permissions and auditable tool access.
- High-risk, external, financial, destructive or irreversible actions require human approval.
- Keep implementation in small, reviewable batches.
- Stop and escalate when required data, access, capability or approval is unavailable.

## 7. Phase 1 objectives
Phase 1 establishes business governance, technical architecture, licensing and engine validation, infrastructure feasibility, automation and agent framework specifications, customer-platform data and security design, product specifications, market validation plans and a formal readiness review.

### Explicit Phase 1 exclusions
- Full customer portal implementation.
- Production launch or production deployment.
- Live customer onboarding or processing of live customer data.
- Paid infrastructure, subscriptions or upgrades.
- Production database migrations.
- Payment processing or marketplace implementation.
- Final commercial commitment to an automation engine before validation.

## 8. Governance and approval authority
The owner retains business and risk acceptance authority. ChatGPT acts as Chief AI Architect, lead planner, implementation coordinator and independent reviewer within approved scope.

Explicit owner approval is required before:
- Main-branch merges where not already specifically approved.
- Production deployments.
- Destructive or irreversible actions.
- Paid services, subscriptions, upgrades or material expenditure.
- Material scope or architecture changes.
- Hosted database migrations or production data changes.
- Phase 2 commencement.

Routine planning, research, specifications and review may proceed within the approved issue scope and available access.

## 9. Phase 1 exit gate
P1-032 is mandatory. It must assess evidence for P1-001 through P1-031, document unresolved risks and propose a bounded Phase 2 scope. Completion of P1-032 does not itself authorise Phase 2. Explicit owner approval is required.

## 10. Business decision status
The market ambition, hybrid delivery model, customer breadth, initial product priorities, GitHub governance role and control-plane/execution-plane separation are approved planning direction. Specific technology choices, licensing conclusions, pricing and market-fit claims remain conditional or unvalidated until their relevant issues are completed.

## 11. Change history
- Baseline: created during Phase 1 Batch 1 to consolidate the approved business direction and constraints.
