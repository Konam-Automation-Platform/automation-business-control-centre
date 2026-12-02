# Activepieces CE — vendor licensing clarification request

**Work item:** P1-006 (GitHub issue #6)  
**Prepared:** 2026-12-02  
**Status:** Draft for owner review; not sent  
**Recipient:** licensing@activepieces.com (confirm current contact before sending)  
**Official licence reference:** https://www.activepieces.com/docs/about/license

## Draft message

**Subject:** Written licensing clarification — multi-customer automation service using Activepieces Community Edition

Hello Activepieces team,

We are evaluating Activepieces Community Edition as a replaceable workflow execution engine within the Konam Automation Platform, a separately developed automation service.

Before making any technical or commercial commitment, we would appreciate written clarification of the licensing boundary for the following intended operating model.

### Intended model

1. Konam operates and administers a self-hosted Activepieces instance.
2. Konam customers interact with a separate Konam-owned application and API; they do not access the Activepieces editor or administration UI.
3. Konam's control plane authenticates each customer, applies tenant-specific authorization and approval policies, and invokes approved workflows through the Activepieces API.
4. Workflows are authored and maintained by Konam operators. Customers initially submit requests and receive results; they cannot create, edit, import or publish Activepieces flows.
5. The instance may serve multiple unrelated customer organisations. Credentials and execution data would be logically separated by tenant, subject to a separate security architecture and validation.
6. Konam may charge customers for the overall automation service, onboarding, configuration, support and completed workflow outcomes. We would not sell Activepieces itself as a standalone product.
7. We may later consider customer-configurable workflow building or an embedded/white-labelled builder, but that is not part of the initial model.

### Questions

Could you please answer each item explicitly, and identify the applicable licence or product plan?

1. Does the MIT-licensed Community Edition permit Konam to operate one self-hosted instance for multiple unrelated customers under the model described above, where customers never access the Activepieces UI or editor?
2. Does using the Activepieces API from a separate Konam control plane to create, update, enable, disable, trigger or inspect workflows change the licensing position, even when these operations are performed only by Konam staff/services?
3. Is it permitted to charge customers for access to Konam's automation service and workflow outcomes while the underlying Community Edition remains hidden from customers?
4. Are there restrictions on storing separate customer credentials/connections in one CE instance, or on using Konam-managed tenant routing and authorization around that instance?
5. Would the answer change if customers can submit natural-language requests that Konam's AI converts into pre-approved workflow inputs, without customers editing workflow definitions?
6. Which specific capabilities require a commercial licence for this model (for example, embedding, white-labelling, SSO/RBAC, multi-tenancy, audit, governance, or support)?
7. If the initial model is allowed under MIT, are there any conditions, notices, attribution requirements, limits or deployment patterns we must follow?
8. If a commercial licence is required, please identify the appropriate plan, relevant feature entitlements, service-provider/managed-hosting terms and indicative pricing or minimum commitment.

We are seeking a written response tied to this specific operating model so that we can make a compliant architecture and business decision before implementation.

Thank you.

Konam Automation Platform

## Owner review checklist before sending

- [ ] Confirm the intended customer journey and service model are accurately described.
- [ ] Confirm the recipient/contact address from Activepieces' current official site.
- [ ] Decide whether to include Konam's legal business identity/contact details.
- [ ] Owner authorises sending the request.
- [ ] Save the vendor's complete written response and date in the P1-006 evidence record.
- [ ] Have counsel review the response and applicable licence before commercial adoption.

## Evidence boundary

The official licence page says the core is MIT-licensed while Enterprise/Cloud features are under a commercial licence, and directs questions to the vendor. This request does not assume that the MIT licence answers every hosted, managed-service or product-integration scenario. No message has been sent, no vendor response has been received, and P1-006 remains open.
