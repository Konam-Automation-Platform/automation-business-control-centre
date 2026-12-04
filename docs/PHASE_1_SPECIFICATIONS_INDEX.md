# Phase 1 Specification Deliverables — Batch 1

**Status:** Drafts prepared for independent review; no implementation authorised.

| Work item | Deliverable | Scope covered | Current dependency |
|---|---|---|---|
| P1-010 | [Workflow Template Standard](WORKFLOW_TEMPLATE_STANDARD.md), [JSON Schema](../schemas/workflow-template/v1/workflow-template.schema.json), [synthetic example](../examples/workflow-templates/notify-operations.v1.yaml) | Manifest, typed inputs/outputs, versioning, compatibility, tenant configuration, secret references, review and release lifecycle | P1-002 and P1-009 complete; final engine mapping remains dependent on P1-005/P1-007 evidence |
| P1-011 | [Trigger and Webhook Architecture](TRIGGER_WEBHOOK_ARCHITECTURE.md) | Inbound/outbound webhooks, schedules, polling, authentication, replay, idempotency, tenant routing, delivery guarantees, retries and customer-hosted mode | P1-002 and P1-009 complete; P1-012 adds detailed monitoring/recovery |
| P1-013 | [AI Agent Architecture](AI_AGENT_ARCHITECTURE.md) | Agent/task lifecycle, identity, bounded planning, memory/context, tools, model adapter, workflow hand-off, approvals, evaluation and failure handling | P1-002 and P1-009 complete; detailed policy/model/tenant controls remain in P1-015/P1-016/P1-018/P1-021 |
| P1-017 | [Tenant Data Model](TENANT_DATA_MODEL.md) | Organisation/tenant/user/membership/product/subscription/entitlement/installation ERD, data dictionary, lifecycle, isolation, minimisation and migration implications | P1-002 complete; P1-018/P1-020/P1-021/P1-022 refine dependent domains |

## Review rules

- These are logical specifications, not production schemas, code, deployments or migration instructions.
- Acceptance remains open until each issue's criteria are reviewed against the deliverables and any owner decisions are recorded.
- No issue is closed solely because a document exists.
- P1-032 remains the Phase 1 exit gate and includes P1-033 as a mandatory prerequisite. Phase 2 requires separate explicit owner approval.
