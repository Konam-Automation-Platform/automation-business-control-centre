#!/usr/bin/env python3
"""Manual-to-automated contract checks for the Gateway API OpenAPI file (P1-033).

Class 1: OpenAPI validation, schema accept/reject cases and structural policy checks.
Class 2: reference-model tests of the documented rules (limits, state transitions,
cancellation races, idempotency). The reference model is written from the contract
prose; it shows the rules are precise, NOT that any implementation obeys them.
No network access, no secrets. Exit code 1 if any case does not behave as expected.
"""
import copy, json, pathlib, sys
import yaml
from jsonschema import Draft202012Validator
from openapi_spec_validator import validate

SPEC_PATH = pathlib.Path(__file__).resolve().parents[1] / "gateway-api.openapi.yaml"
spec = yaml.safe_load(SPEC_PATH.read_text(encoding="utf-8"))
validate(spec)
C, P = spec["components"], spec["paths"]
rows = []  # (class, expectation, result, description)


def check(schema, inst):
    root = {"$ref": f"#/components/schemas/{schema}", "components": C}
    return not list(Draft202012Validator(root).iter_errors(inst))


def sc(schema, inst, expect, label):
    rows.append(("1 schema", expect, "PASS" if check(schema, inst) == (expect == "accepted") else "FAIL", label))


def mut(x, f):
    y = copy.deepcopy(x); f(y); return y


def drop(x, *ks):
    return {k: v for k, v in x.items() if k not in ks}


now = "2026-12-03T01:00:00Z"
evt = lambda t, p, seq=1: {"event_id": "e1", "request_id": "r1", "correlation_id": "c1", "type": t, "sequence": seq, "occurred_at": now, "payload": p}
sub = {"client_request_ref": "cr1", "conversation_ref": "conv1", "goal": "Summarise this", "context": [{"message_ref": "m1", "role": "user", "content": "hello"}]}
status = {"request_id": "r1", "correlation_id": "c1", "state": "running", "state_version": 3, "last_event_sequence": 4, "cancel_outcome": "not_requested", "state_updated_at": now, "created_at": now, "poll_after_seconds": 2}
appr = {"approval_id": "a1", "binding_digest": "sha256:abcdef0123456789", "action": {"type": "send_email", "target": {"kind": "mailbox", "display": "sales@example.test"}}, "parameters": [{"name": "subject", "value_display": "Hello"}], "data_scope": "Customer contact list", "external_system": "Mail service", "consequences": "An email will be sent.", "risk_level": "medium", "policy_version": "p7", "expires_at": now}
purge_ok = {"purge_id": "p1", "status": "completed", "created_at": now, "updated_at": now, "completed_at": now, "results": [{"request_id": "r1", "status": "completed", "attempts": 1}, {"request_id": "r2", "status": "not_found"}], "evidence": {"cleared": ["request_context", "result_content"], "retained_metadata": ["request_id", "purge_record"]}}
ack = {"request_id": "r1", "correlation_id": "c1", "state": "accepted", "state_version": 1, "status_path": "/v1/requests/r1", "created_at": now}

POS = [
    ("SubmitRequest", sub, "valid submission"),
    ("RequestStatus", status, "valid running status"),
    ("RequestStatus", mut(status, lambda x: x.update(state="succeeded", cancel_outcome="not_requested", result={"content": "done", "content_format": "text", "truncated": False})), "valid succeeded status with result"),
    ("PendingApproval", appr, "approval with all display fields"),
    ("PendingApproval", mut(appr, lambda x: x.update(parameters=[], data_scope="not_applicable", external_system="not_applicable")), "approval with explicit not_applicable and no parameters"),
    ("ApprovalDecision", {"decision": "approve", "binding_digest": "sha256:abcdef0123456789"}, "decision with binding digest"),
    ("RequestEvent", evt("state_changed", {"from_state": "queued", "to_state": "running", "state_version": 2}), "state_changed event"),
    ("RequestEvent", evt("approval_requested", {"approval_id": "a1", "expires_at": now}), "approval_requested event"),
    ("RequestEvent", evt("approval_resolved", {"approval_id": "a1", "outcome": "approved"}), "approval_resolved event"),
    ("RequestEvent", evt("progress_note", {"note": "Working"}), "progress_note event"),
    ("RequestAcknowledgement", ack, "acknowledgement with relative status_path"),
    ("PurgeRequest", {"request_ids": ["r1", "r2"], "reason": "user_deleted_conversation"}, "purge request"),
    ("PurgeStatus", purge_ok, "completed purge with evidence, completion time and not_found no-op"),
    ("PurgeStatus", {"purge_id": "p2", "status": "in_progress", "created_at": now, "updated_at": now, "results": [{"request_id": "r1", "status": "pending"}]}, "in-progress purge without evidence"),
    ("PurgeStatus", {"purge_id": "p3", "status": "failed", "created_at": now, "updated_at": now, "results": [{"request_id": "r1", "status": "failed", "attempts": 5}]}, "failed purge with a failed result"),
    ("CompatibilityDeclaration", {"api_version": "1.0.0", "min_supported_gateway_client": "0.1.0", "max_supported_gateway_client": "0.9.9", "comparison": "semver"}, "compatibility declaration"),
]
for s, i, l in POS:
    sc(s, i, "accepted", l)

NEG = [
    ("SubmitRequest", mut(sub, lambda x: x.update(workspace_id="w1")), "authority field (workspace_id) in body"),
    ("SubmitRequest", mut(sub, lambda x: x.update(context=[sub["context"][0]] * 21)), "B-04.1 more than 20 context items"),
    ("SubmitRequest", mut(sub, lambda x: x.update(goal="x" * 16001)), "B-04.1 goal over 16,000 characters"),
    ("RequestAcknowledgement", mut(ack, lambda x: x.update(status_path="https://evil.example/v1/requests/r1")), "B-04.3 absolute URL as status_path"),
    ("RequestAcknowledgement", mut(ack, lambda x: x.update(status_path="/v1/requests/r1/../../admin")), "B-04.3 slash traversal in status_path"),
    ("RequestAcknowledgement", mut(ack, lambda x: x.update(status_path="/v1/requests/..")), "B-04 status_path '/v1/requests/..' (reviewer case)"),
    ("RequestAcknowledgement", mut(ack, lambda x: x.update(status_path="/v1/requests/.")), "B-04 status_path '/v1/requests/.'"),
    ("RequestAcknowledgement", mut(ack, lambda x: x.update(request_id="..")), "B-04 request_id '..' rejected as identifier"),
    ("RequestEvent", evt("progress_note", {"note": "hi", "engine_job_id": "wf-123"}), "B-04.2 engine identifier in event payload"),
    ("RequestEvent", evt("state_changed", {"note": "wrong shape"}), "B-04.2 wrong payload type for event"),
    ("ApprovalDecision", {"decision": "approve"}, "I-08 decision without binding digest"),
    ("PendingApproval", drop(appr, "parameters"), "B-05 approval missing parameters"),
    ("PendingApproval", drop(appr, "data_scope"), "B-05 approval missing data_scope"),
    ("PendingApproval", drop(appr, "external_system"), "B-05 approval missing external_system"),
    ("PendingApproval", mut(appr, lambda x: x.update(data_scope="")), "B-05 approval with empty data_scope"),
    ("RequestStatus", drop(status, "state_version"), "B-05 status without state_version"),
    ("RequestStatus", drop(status, "cancel_outcome"), "B-08 status without cancel_outcome"),
    ("RequestStatus", mut(status, lambda x: x.update(state="done")), "unknown state"),
    ("RequestStatus", mut(status, lambda x: x.update(cancel_outcome="cancelled")), "B-08 invalid cancel_outcome value"),
    ("PurgeRequest", {"request_ids": ["r%d" % i for i in range(101)], "reason": "user_deleted_conversation"}, "I-06 more than 100 requests"),
    ("PurgeRequest", {"request_ids": [], "reason": "user_deleted_conversation"}, "I-06 empty purge"),
    ("PurgeStatus", mut(purge_ok, lambda x: x.update(status="purged")), "I-06 ambiguous status 'purged'"),
    ("PurgeStatus", drop(purge_ok, "evidence"), "B-06 completed purge without evidence"),
    ("PurgeStatus", drop(purge_ok, "completed_at"), "B-06 completed purge without completion time"),
    ("PurgeStatus", mut(purge_ok, lambda x: x["results"].append({"request_id": "r3", "status": "failed", "attempts": 3})), "B-06 completed purge containing a failed item"),
    ("PurgeStatus", mut(purge_ok, lambda x: x["results"].append({"request_id": "r3", "status": "pending"})), "B-06 completed purge containing a pending item"),
    ("PurgeStatus", mut(purge_ok, lambda x: x.update(evidence={"cleared": ["request_context"]})), "B-06 completed purge with evidence missing retained-metadata list"),
    ("PurgeStatus", {"purge_id": "p3", "status": "failed", "created_at": now, "updated_at": now, "results": [{"request_id": "r1", "status": "completed"}]}, "B-06 failed purge with no failed item"),
    ("CompatibilityDeclaration", {"api_version": "1.0.0", "min_supported_gateway_client": "0.1.0", "max_supported_gateway_client": "0.9.9"}, "M-03 compatibility without comparison rule"),
]
for s, i, l in NEG:
    sc(s, i, "rejected", l)


# ---- class 2: reference model of the documented rules
def r2(expect, label, ok):
    rows.append(("2 rule model", expect, "PASS" if ok else "FAIL", label))


def limits(body, utf8=True):
    errs = []
    txt = len(body["goal"]) + sum(len(c) for c in body.get("constraints", [])) + sum(len(c["content"]) for c in body.get("context", []))
    raw = json.dumps(body, ensure_ascii=not utf8).encode("utf-8")
    if txt > 64000: errs.append("text")
    if len(raw) > 256 * 1024: errs.append("bytes")
    return errs


def lim_body(goal_n, item_n, items=4, ch="y", g="x"):
    return {"client_request_ref": "c", "conversation_ref": "v", "goal": g * goal_n, "context": [{"message_ref": "m%d" % i, "role": "user", "content": ch * item_n} for i in range(items)]}


r2("accepted", "B-04.1 total text exactly 64,000 characters", limits(lim_body(16000, 12000)) == [])
r2("rejected", "B-10 total text 64,001 characters", limits(lim_body(16001, 12000)) == ["text"])
r2("rejected", "B-10 20 context items of 16,000 characters (320,000 total) pass per-item limits but fail the cumulative cap", "text" in limits(lim_body(1, 16000, items=20, ch="z", g="g")))
r2("rejected", "B-10 body over 256 KiB although under 64,000 characters (escaped non-ASCII encoding)", limits(lim_body(16000, 12000, ch="\u00e9", g="\u00e9"), utf8=False) == ["bytes"])
r2("accepted", "same content as UTF-8 stays within both caps", limits(lim_body(16000, 12000, ch="\u00e9", g="\u00e9"), utf8=True) == [])

TERM = {"succeeded", "failed", "cancelled", "timed_out"}
ALLOWED = {"accepted": {"queued", "running", "cancel_requested", "failed", "timed_out"}, "queued": {"running", "cancel_requested", "cancelled", "failed", "timed_out"}, "running": {"awaiting_approval", "succeeded", "failed", "cancel_requested", "timed_out"}, "awaiting_approval": {"running", "cancel_requested", "failed", "cancelled", "timed_out"}, "cancel_requested": {"cancelled", "succeeded", "failed", "timed_out"}}


class Req:
    def __init__(s): s.state = "accepted"; s.v = 1; s.co = "not_requested"

    def commit(s, new):
        if s.state in TERM or new not in ALLOWED.get(s.state, set()): return False
        if new == "cancel_requested": s.co = "requested"
        if s.state == "cancel_requested": s.co = "honoured" if new == "cancelled" else "too_late"
        s.state = new; s.v += 1; return True

    def cancel(s):
        if s.state in TERM:
            if s.co == "not_requested": s.co = "too_late"
            return 200
        return 202 if s.commit("cancel_requested") else 409


a = Req(); a.commit("running"); c1 = a.cancel(); a.commit("succeeded")
r2("accepted", "B-08 cancel accepted first, completion then wins: ends succeeded with cancel_outcome too_late, never cancelled", (a.state, a.co, c1) == ("succeeded", "too_late", 202))
b = Req(); b.commit("running"); b.commit("succeeded"); v0 = b.v; c2 = b.cancel()
r2("accepted", "B-08 completion first, then cancel: 200, state and version unchanged, outcome too_late", (b.state, c2, b.v == v0, b.co) == ("succeeded", 200, True, "too_late"))
h = Req(); h.commit("running"); h.cancel(); h.commit("cancelled")
r2("accepted", "B-08 cancel honoured: ends cancelled with outcome honoured", (h.state, h.co) == ("cancelled", "honoured"))
t = Req(); t.commit("running"); t.commit("failed")
r2("rejected", "terminal state is immutable (failed to running refused)", t.commit("running") is False and t.state == "failed")
q = Req(); [q.commit(x) for x in ("running", "awaiting_approval", "running", "succeeded")]
r2("accepted", "every committed change increments state_version by exactly one", q.v == 5)
held = 3
r2("rejected", "client ignores a status whose state_version is not higher than the one held", not (2 > held) and not (3 > held) and (4 > held))


class Idem:
    def __init__(s): s.rec = {}

    def reserve(s, principal, ws, op, key, digest, t=0):
        k = (principal, ws, op, key); r = s.rec.get(k)
        if r and (r["terminal_at"] is None or t < r["terminal_at"] + 72 * 3600):
            if r["digest"] != digest: return ("409", "idempotency_conflict")
            return ("200", "replay") if r["terminal_at"] is not None else ("409", "conflict_in_progress")
        s.rec[k] = {"digest": digest, "terminal_at": None}; return ("202", "new")

    def finish(s, principal, ws, op, key, t): s.rec[(principal, ws, op, key)]["terminal_at"] = t


I = Idem()
r2("accepted", "B-05 first use of a key is accepted", I.reserve("u1", "w1", "submit", "k1", "D1") == ("202", "new"))
r2("rejected", "B-05 concurrent duplicate while first is processing gets conflict, never a second operation", I.reserve("u1", "w1", "submit", "k1", "D1") == ("409", "conflict_in_progress"))
r2("rejected", "B-05 same key, different content: idempotency_conflict", I.reserve("u1", "w1", "submit", "k1", "D2") == ("409", "idempotency_conflict"))
r2("accepted", "B-05 same key from a different user is independent (no cross-user cache exposure)", I.reserve("u2", "w1", "submit", "k1", "D9") == ("202", "new"))
I.finish("u1", "w1", "submit", "k1", 1000)
r2("accepted", "B-05 replay after completion returns the stored original", I.reserve("u1", "w1", "submit", "k1", "D1", t=1000 + 3600) == ("200", "replay"))
J = Idem(); J.reserve("u", "w", "o", "k", "D")
r2("accepted", "B-07 non-terminal reservation never expires", J.reserve("u", "w", "o", "k", "D", t=10 ** 9) == ("409", "conflict_in_progress"))
J = Idem(); J.reserve("u", "w", "o", "k", "D"); J.finish("u", "w", "o", "k", 0)
r2("accepted", "B-07 still a replay at 71 hours after terminal; Gateway 48-hour window is contained", J.reserve("u", "w", "o", "k", "D", t=71 * 3600) == ("200", "replay") and 48 < 72)
J = Idem(); J.reserve("u", "w", "o", "k", "D"); J.finish("u", "w", "o", "k", 0)
r2("accepted", "B-07 after 72 hours the key is treated as new (clients must not reuse keys)", J.reserve("u", "w", "o", "k", "D", t=73 * 3600) == ("202", "new"))


# ---- class 1b: structural checks on the OpenAPI document
def struct(label, ok):
    rows.append(("1 structure", "accepted", "PASS" if ok else "FAIL", label))


sec = C["securitySchemes"]
nonc = [(m.upper() + " " + p, op) for p, o in P.items() for m, op in o.items() if p != "/v1/compatibility"]
cmp_ = P["/v1/compatibility"]["get"]
struct("B-01 service credential is an apiKey in the Konam-Service-Authorization header (not HTTP bearer)", sec["gatewayServiceCredential"]["type"] == "apiKey" and sec["gatewayServiceCredential"]["in"] == "header" and sec["gatewayServiceCredential"]["name"] == "Konam-Service-Authorization")
struct("B-01 user token uses the standard Authorization bearer scheme", sec["delegatedUserToken"]["type"] == "http" and sec["delegatedUserToken"]["scheme"] == "bearer")
struct("B-01 both credentials are required together by default (one security requirement listing both)", spec["security"] == [{"delegatedUserToken": [], "gatewayServiceCredential": []}])
struct("B-01 no operation other than compatibility overrides the two-credential default", all("security" not in op for _, op in nonc))
struct("B-02 compatibility is an explicit service-credential-only exception", cmp_["security"] == [{"gatewayServiceCredential": []}])
struct("B-02 compatibility requires Gateway-Client-Version and documents 401, 429, 500, 503, 504", any("GatewayClientVersion" in json.dumps(p) for p in cmp_["parameters"]) and {"200", "401", "429", "500", "503", "504"} <= set(cmp_["responses"]))
struct("B-03 every workspace-scoped operation documents 404 (%d operations)" % len(nonc), all("404" in op["responses"] for _, op in nonc))
struct("B-03 403 and 404 are both documented where a permission failure can occur", all("403" in op["responses"] for _, op in nonc))
struct("every non-compatibility operation documents 401, 426, 429, 500, 503 and 504", all({"401", "426", "429", "500", "503", "504"} <= set(op["responses"]) for _, op in nonc))
struct("M-02 cancel documents both 200 (already terminal) and 202 (newly accepted)", {"200", "202"} <= set(P["/v1/requests/{requestId}/cancel"]["post"]["responses"]))
struct("every response declares Konam-API-Version and X-Correlation-Id", all(("$ref" in r) or {"Konam-API-Version", "X-Correlation-Id"} <= set(r.get("headers", {})) for p in P.values() for op in p.values() for r in op["responses"].values()) and all({"Konam-API-Version", "X-Correlation-Id"} <= set(r["headers"]) for r in C["responses"].values()))
struct("every write operation requires an Idempotency-Key parameter", all(any("IdempotencyKey" in json.dumps(x) for x in op["parameters"]) for p in P.values() for m, op in p.items() if m == "post"))
struct("approval decision documents 409 for a stale or mismatched binding", "409" in P["/v1/requests/{requestId}/approvals/{approvalId}/decision"]["post"]["responses"])

failed = [r for r in rows if r[2] != "PASS"]
by = {}
for r in rows: by[r[0]] = by.get(r[0], 0) + 1
print(f"OpenAPI {spec['openapi']} valid; {len(rows)} cases, {len(rows) - len(failed)} behaved as expected; by class: {by}")
for r in failed: print("UNEXPECTED:", r)
sys.exit(1 if failed else 0)
