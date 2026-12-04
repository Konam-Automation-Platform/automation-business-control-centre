# Workflow Template Standard

**Work item:** P1-010 — Workflow Template Standards  
**Status:** Phase 1 specification baseline; implementation not authorised  
**Version:** 0.1

## 1. Purpose and boundaries

Define a portable, versioned description for reusable workflow templates that can be validated and mapped to a selected execution engine through the engine-neutral adapter in [P1-009](ENGINE_ADAPTER_INTERFACE_SPECIFICATION.md).

A template is a reviewed, reusable definition. It is not a live workflow instance, tenant credential store, deployment instruction or proof that a selected engine supports every feature.

Konam owns the template registry, review state, version history, compatibility policy and tenant configuration policy. The execution engine receives only a validated, approved, materialised execution definition through the adapter boundary.

This standard does not select Activepieces or another engine, authorise a runtime adapter, publish a customer workflow, or authorise live execution.

## 2. Design principles

1. **Engine-neutral first:** template metadata and public inputs/outputs must not expose engine-specific IDs or proprietary payloads.
2. **Immutable versions:** once published, a version is immutable. Changes create a new version.
3. **No tenant secrets in templates:** templates contain logical secret references only. Secret values remain in a mediated credential store.
4. **Tenant configuration is constrained:** a tenant may configure only explicitly declared parameters and approved environment values.
5. **Typed contracts:** every input and output has a machine-readable schema and documented limits.
6. **Review before publication:** templates pass schema validation, security review and compatibility checks before publication.
7. **Fail closed:** unsupported capabilities, missing secrets, incompatible versions or failed policy checks prevent activation.
8. **Portable but honest:** portability limitations and engine-specific extensions are declared, never silently emulated.

## 3. Template manifest

The canonical manifest is YAML or JSON validated against [workflow-template.schema.json](../schemas/workflow-template/v1/workflow-template.schema.json).

| Field | Requirement | Meaning |
|---|---|---|
| `schemaVersion` | Required | Version of this manifest schema |
| `templateId` | Required | Stable, globally unique logical identifier |
| `name` | Required | Human-readable name |
| `version` | Required | Immutable semantic version |
| `description` | Required | Purpose, expected outcome and limitations |
| `category` | Required | Controlled catalogue category |
| `compatibility` | Required | Supported Konam adapter/API range and declared capabilities |
| `inputs` | Required | Typed input definitions and validation rules |
| `outputs` | Required | Typed output contract |
| `parameters` | Optional | Safe tenant-configurable values |
| `secretReferences` | Optional | Logical names of credentials required at runtime |
| `environment` | Required | Allowed environment variables/configuration keys; never secret values |
| `execution` | Required | Logical steps/capabilities and hand-off requirements |
| `lifecycle` | Required | Draft/review/published/deprecated/retired state |
| `governance` | Required | Owner, reviewers, risk class and approval requirements |

The manifest must not contain principal IDs, tenant authority claims, raw API keys, passwords, tokens, private keys, unrestricted code, or direct database connection strings.

## 4. Versioning and compatibility

- Use semantic versions: MAJOR.MINOR.PATCH.
- PATCH: non-breaking metadata, documentation or implementation corrections that preserve the public contract.
- MINOR: backward-compatible optional inputs, outputs or capabilities.
- MAJOR: breaking input/output, permission, execution or compatibility changes.
- A published version is immutable. Do not replace an existing version in place.
- A template declares the supported adapter contract range and required capabilities.
- The registry checks compatibility before a template is offered to a tenant or activated.
- Deprecated versions remain identifiable for existing installations until an approved migration or retirement plan is completed.
- A rollback selects a previously published immutable version; it does not mutate the current version or reverse external side effects already completed.

## 5. Inputs, outputs and parameters

Input and output schemas use JSON Schema-compatible types and explicit constraints such as required fields, maximum lengths, enumerations and array limits.

Tenant parameters must be allowlisted and typed. The platform validates values at configuration time and again before execution. A tenant cannot override the template's permission policy, callback destination policy, secret scope, tenant identity, retry ceilings or approval requirements.

Outputs must declare their shape and sensitivity. Large outputs should use an authorised opaque file reference rather than embedding unrestricted public URLs or binary content.

## 6. Secrets and environment configuration

- Templates declare logical references such as `crm.primary`, not secret values.
- Konam resolves each reference for the authenticated tenant and the specific execution.
- The engine receives only the minimum short-lived credential material required for the action, through the approved adapter/secret mediation design.
- Secret values must not be included in template exports, logs, prompts, run history or tenant-editable parameters.
- Missing, expired, revoked or out-of-scope credentials cause a safe failure before the dependent action.
- Environment configuration is separated from secrets and is restricted to declared keys and value constraints.

## 7. Review and release lifecycle

```mermaid
stateDiagram-v2
  [*] --> draft
  draft --> review: submit
  review --> draft: changes requested
  review --> validated: schema and security checks pass
  validated --> published: authorised release approval
  published --> deprecated: replacement available
  deprecated --> retired: migration window complete
  published --> review: new version only
```

A release requires:
- Manifest and schema validation; the schema requires explicit approval for external-side-effect and irreversible steps.
- Input/output and parameter validation tests.
- Capability and adapter compatibility evidence.
- Security review for tools, credentials, tenant context and external side effects.
- Declared risk classification and human-approval points.
- Owner/reviewer approval under the applicable governance policy.
- Versioned release notes and rollback target.

A workflow template is not activated for a tenant merely because it is published. Tenant entitlement, configuration, credential access and execution policy are checked separately.

## 8. Tenant-specific configuration boundary

The shared template is immutable and tenant-neutral. Tenant configuration is stored separately and references a specific template version.

Tenant configuration may set declared parameters and permitted environment values. It cannot alter:
- template identity/version or execution engine authority;
- tenant identity, principal, membership or entitlement;
- tool permissions, approval policy or risk classification;
- secret values or credential ownership;
- arbitrary code, network destinations or retry/timeout limits beyond approved bounds.

Every tenant configuration is validated against the selected immutable template version. Configuration changes are audited and do not rewrite the shared template.

## 9. Failure, retries and idempotency

The template declares retry safety at the action boundary. A workflow with external side effects must use idempotency keys or deduplication where supported. Retries are bounded and policy-controlled by Konam, not freely set by a template author or tenant.

The engine adapter normalises engine-specific states and errors. Unknown or unsupported states are surfaced as an explicit failure/unknown condition and must not be reported as success.

## 10. Sample non-production template

See [notify-operations.v1.yaml](../examples/workflow-templates/notify-operations.v1.yaml). It uses synthetic values, no secret payloads and a logical notification capability only.

## 11. Acceptance evidence for P1-010

| Criterion | Evidence in this specification |
|---|---|
| Documented standard with schema/example | Sections 3 and 10; JSON Schema and sample manifest |
| Version and compatibility rules | Section 4 |
| Tenant data and credentials excluded | Sections 5–8 |
| Review and release lifecycle | Section 7 |

**Open dependencies:** final adapter capability vocabulary and engine-specific mapping must be reconciled with P1-009 conformance work and the P1-005/P1-007 engine evaluations. No runtime support is assumed by this document.
