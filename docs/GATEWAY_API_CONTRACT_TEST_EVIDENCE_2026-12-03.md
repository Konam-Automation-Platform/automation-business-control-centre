# Gateway API Contract: Test Evidence Record (3 December 2026)

> **First recorded as manual evidence on 3 December 2026; the same 77 cases now also run in CI** (workflow *Gateway API contract checks*, added 4 December 2026; first run: https://github.com/Konam-Automation-Platform/automation-business-control-centre/actions/runs/47313474520). The manual run was by Claude in an ad hoc environment against `schemas/gateway-api/v1/gateway-api.openapi.yaml` at draft 0.3. They are **not** automated tests in continuous integration (none exist in this repository) and **not** runtime integration tests (no implementation exists). Class 2 cases run against a small reference model written from the contract's prose, so they show the documented rules are precise, not that any implementation obeys them. The script is not committed (P1-033 authorises documentation only).

| # | Class | Expectation | Result | Case |
|---|---|---|---|---|
| 1 | 1 schema | accepted | PASS | valid submission |
| 2 | 1 schema | accepted | PASS | valid running status |
| 3 | 1 schema | accepted | PASS | valid succeeded status with result |
| 4 | 1 schema | accepted | PASS | approval with all display fields |
| 5 | 1 schema | accepted | PASS | approval with explicit not_applicable and no parameters |
| 6 | 1 schema | accepted | PASS | decision with binding digest |
| 7 | 1 schema | accepted | PASS | state_changed event |
| 8 | 1 schema | accepted | PASS | approval_requested event |
| 9 | 1 schema | accepted | PASS | approval_resolved event |
| 10 | 1 schema | accepted | PASS | progress_note event |
| 11 | 1 schema | accepted | PASS | acknowledgement with relative status_path |
| 12 | 1 schema | accepted | PASS | purge request |
| 13 | 1 schema | accepted | PASS | completed purge with evidence, completion time and not_found no-op |
| 14 | 1 schema | accepted | PASS | in-progress purge without evidence |
| 15 | 1 schema | accepted | PASS | failed purge with a failed result |
| 16 | 1 schema | accepted | PASS | compatibility declaration |
| 17 | 1 schema | rejected | PASS | authority field (workspace_id) in body |
| 18 | 1 schema | rejected | PASS | B-04.1 more than 20 context items |
| 19 | 1 schema | rejected | PASS | B-04.1 goal over 16,000 characters |
| 20 | 1 schema | rejected | PASS | B-04.3 absolute URL as status_path |
| 21 | 1 schema | rejected | PASS | B-04.3 slash traversal in status_path |
| 22 | 1 schema | rejected | PASS | B-04 status_path '/v1/requests/..' (reviewer case) |
| 23 | 1 schema | rejected | PASS | B-04 status_path '/v1/requests/.' |
| 24 | 1 schema | rejected | PASS | B-04 request_id '..' rejected as identifier |
| 25 | 1 schema | rejected | PASS | B-04.2 engine identifier in event payload |
| 26 | 1 schema | rejected | PASS | B-04.2 wrong payload type for event |
| 27 | 1 schema | rejected | PASS | I-08 decision without binding digest |
| 28 | 1 schema | rejected | PASS | B-05 approval missing parameters |
| 29 | 1 schema | rejected | PASS | B-05 approval missing data_scope |
| 30 | 1 schema | rejected | PASS | B-05 approval missing external_system |
| 31 | 1 schema | rejected | PASS | B-05 approval with empty data_scope |
| 32 | 1 schema | rejected | PASS | B-05 status without state_version |
| 33 | 1 schema | rejected | PASS | B-08 status without cancel_outcome |
| 34 | 1 schema | rejected | PASS | unknown state |
| 35 | 1 schema | rejected | PASS | B-08 invalid cancel_outcome value |
| 36 | 1 schema | rejected | PASS | I-06 more than 100 requests |
| 37 | 1 schema | rejected | PASS | I-06 empty purge |
| 38 | 1 schema | rejected | PASS | I-06 ambiguous status 'purged' |
| 39 | 1 schema | rejected | PASS | B-06 completed purge without evidence |
| 40 | 1 schema | rejected | PASS | B-06 completed purge without completion time |
| 41 | 1 schema | rejected | PASS | B-06 completed purge containing a failed item |
| 42 | 1 schema | rejected | PASS | B-06 completed purge containing a pending item |
| 43 | 1 schema | rejected | PASS | B-06 completed purge with evidence missing retained-metadata list |
| 44 | 1 schema | rejected | PASS | B-06 failed purge with no failed item |
| 45 | 1 schema | rejected | PASS | M-03 compatibility without comparison rule |
| 46 | 2 rule model | accepted | PASS | B-04.1 total text exactly 64,000 characters |
| 47 | 2 rule model | rejected | PASS | B-10 total text 64,001 characters |
| 48 | 2 rule model | rejected | PASS | B-10 20 context items of 16,000 characters (320,000 total) pass per-item limits but fail the cumulative cap |
| 49 | 2 rule model | rejected | PASS | B-10 body over 256 KiB although under 64,000 characters (escaped non-ASCII encoding) |
| 50 | 2 rule model | accepted | PASS | same content as UTF-8 stays within both caps |
| 51 | 2 rule model | accepted | PASS | B-08 cancel accepted first, completion then wins: ends succeeded with cancel_outcome too_late, never cancelled |
| 52 | 2 rule model | accepted | PASS | B-08 completion first, then cancel: 200, state and version unchanged, outcome too_late |
| 53 | 2 rule model | accepted | PASS | B-08 cancel honoured: ends cancelled with outcome honoured |
| 54 | 2 rule model | rejected | PASS | terminal state is immutable (failed to running refused) |
| 55 | 2 rule model | accepted | PASS | every committed change increments state_version by exactly one |
| 56 | 2 rule model | rejected | PASS | client ignores a status whose state_version is not higher than the one held |
| 57 | 2 rule model | accepted | PASS | B-05 first use of a key is accepted |
| 58 | 2 rule model | rejected | PASS | B-05 concurrent duplicate while first is processing gets conflict, never a second operation |
| 59 | 2 rule model | rejected | PASS | B-05 same key, different content: idempotency_conflict |
| 60 | 2 rule model | accepted | PASS | B-05 same key from a different user is independent (no cross-user cache exposure) |
| 61 | 2 rule model | accepted | PASS | B-05 replay after completion returns the stored original |
| 62 | 2 rule model | accepted | PASS | B-07 non-terminal reservation never expires |
| 63 | 2 rule model | accepted | PASS | B-07 still a replay at 71 hours after terminal; Gateway 48-hour window is contained |
| 64 | 2 rule model | accepted | PASS | B-07 after 72 hours the key is treated as new (clients must not reuse keys) |
| 65 | 1 structure | accepted | PASS | B-01 service credential is an apiKey in the Konam-Service-Authorization header (not HTTP bearer) |
| 66 | 1 structure | accepted | PASS | B-01 user token uses the standard Authorization bearer scheme |
| 67 | 1 structure | accepted | PASS | B-01 both credentials are required together by default (one security requirement listing both) |
| 68 | 1 structure | accepted | PASS | B-01 no operation other than compatibility overrides the two-credential default |
| 69 | 1 structure | accepted | PASS | B-02 compatibility is an explicit service-credential-only exception |
| 70 | 1 structure | accepted | PASS | B-02 compatibility requires Gateway-Client-Version and documents 401, 429, 500, 503, 504 |
| 71 | 1 structure | accepted | PASS | B-03 every workspace-scoped operation documents 404 (8 operations) |
| 72 | 1 structure | accepted | PASS | B-03 403 and 404 are both documented where a permission failure can occur |
| 73 | 1 structure | accepted | PASS | every non-compatibility operation documents 401, 426, 429, 500, 503 and 504 |
| 74 | 1 structure | accepted | PASS | M-02 cancel documents both 200 (already terminal) and 202 (newly accepted) |
| 75 | 1 structure | accepted | PASS | every response declares Konam-API-Version and X-Correlation-Id |
| 76 | 1 structure | accepted | PASS | every write operation requires an Idempotency-Key parameter |
| 77 | 1 structure | accepted | PASS | approval decision documents 409 for a stale or mismatched binding |

**Totals:** 77 cases, 77 behaved as expected. By class: 1 schema = 45, 1 structure = 13, 2 rule model = 19.

**CI status on 3 December (superseded on 4 December 2026: the workflow now exists and its first run passed all 77 cases):** zero workflows defined in either repository; zero check runs on the heads of Gateway PRs #55 and #56 and Konam PR #40 when checked on 3 December 2026 (heads move with each commit, so re-check before any merge).
