-- DESIGN REVIEW WARNING — NON-DEPLOYABLE STRUCTURAL SKETCH (revision 0.6).
-- DO NOT APPLY. This file does not implement the normative controls in
-- docs/resource-lease-service/DESIGN_CORRECTIONS.md. It is retained only as
-- an initial schema discussion artifact. In particular it lacks:
-- * canonical idempotency reservation and winner/loser replay protocol;
-- * durable dispatch claim/attempt/generation and send-intent history;
-- * safe external side-effect and reconciliation protocol;
-- * deferred bidirectional guard/lease and operation/pointer parity;
-- * guarded state-transition functions and runtime roles/grants;
-- * trusted identity propagation, event provenance and independent reconciliation;
-- * canonical resource identity and persistent anti-reset generation registry.
-- No exactly-once external side-effect guarantee is possible from this DDL.
-- A replacement schema/functions/roles design and independent review are required.
-- PROPOSED ONLY — DO NOT APPLY. Requires PostgreSQL execution and independent review.
-- No runtime grants, API functions or provider access are defined in this migration.
BEGIN;
CREATE TABLE resource_guards (
 resource_key TEXT PRIMARY KEY CHECK(length(resource_key) BETWEEN 1 AND 512),
 guard_state TEXT NOT NULL DEFAULT 'FREE' CHECK(guard_state IN ('FREE','HELD','RECONCILIATION_REQUIRED','QUARANTINED')),
 current_lease_id UUID, dispatching_operation_id UUID,
 fencing_counter BIGINT NOT NULL DEFAULT 0 CHECK(fencing_counter >= 0),
 updated_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
 CHECK(guard_state <> 'FREE' OR (current_lease_id IS NULL AND dispatching_operation_id IS NULL)),
 CHECK(guard_state <> 'HELD' OR current_lease_id IS NOT NULL),
 CHECK(dispatching_operation_id IS NULL OR current_lease_id IS NOT NULL)
);
CREATE TABLE resource_leases (
 lease_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 resource_key TEXT NOT NULL REFERENCES resource_guards(resource_key),
 principal_id TEXT NOT NULL CHECK(length(principal_id) BETWEEN 1 AND 256),
 organisation TEXT NOT NULL CHECK(organisation='Konam-Automation-Platform'),
 repository TEXT NOT NULL CHECK(repository ~ '^Konam-Automation-Platform/[A-Za-z0-9._-]+$'),
 project TEXT NOT NULL CHECK(length(project) BETWEEN 1 AND 128),
 task_id TEXT NOT NULL CHECK(length(task_id) BETWEEN 1 AND 128),
 execution_id TEXT NOT NULL CHECK(length(execution_id) BETWEEN 1 AND 128),
 worker_run_id TEXT NOT NULL CHECK(length(worker_run_id) BETWEEN 1 AND 128),
 lease_status TEXT NOT NULL CHECK(lease_status IN ('CLAIMED','RENEWED','RELEASED','EXPIRED','RECONCILIATION_REQUIRED','REVOKED','QUARANTINED')),
 fencing_token BIGINT NOT NULL CHECK(fencing_token > 0),
 acquired_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
 expires_at TIMESTAMPTZ NOT NULL,
 heartbeat_at TIMESTAMPTZ, released_at TIMESTAMPTZ,
 UNIQUE(resource_key,fencing_token),
 UNIQUE(lease_id,resource_key,fencing_token),
 CHECK(expires_at > acquired_at),
 CHECK((lease_status='RELEASED') = (released_at IS NOT NULL))
);
ALTER TABLE resource_guards ADD CONSTRAINT resource_guards_current_lease_owner_fk
 FOREIGN KEY(current_lease_id,resource_key,fencing_counter)
 REFERENCES resource_leases(lease_id,resource_key,fencing_token) DEFERRABLE INITIALLY DEFERRED;
CREATE UNIQUE INDEX resource_leases_one_nonterminal_per_resource ON resource_leases(resource_key)
 WHERE lease_status IN ('CLAIMED','RENEWED','EXPIRED','RECONCILIATION_REQUIRED','REVOKED','QUARANTINED');
CREATE TABLE protected_operations (
 operation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 resource_key TEXT NOT NULL REFERENCES resource_guards(resource_key),
 lease_id UUID NOT NULL, fencing_token BIGINT NOT NULL CHECK(fencing_token > 0),
 principal_id TEXT NOT NULL CHECK(length(principal_id) BETWEEN 1 AND 256),
 endpoint_scope TEXT NOT NULL CHECK(length(endpoint_scope) BETWEEN 1 AND 128),
 idempotency_key TEXT NOT NULL CHECK(length(idempotency_key) BETWEEN 16 AND 200),
 request_fingerprint TEXT NOT NULL CHECK(request_fingerprint ~ '^[0-9a-f]{64}$'),
 provider TEXT NOT NULL CHECK(provider IN ('github','render','supabase')),
 operation_type TEXT NOT NULL CHECK(length(operation_type) BETWEEN 1 AND 128),
 target_reference TEXT NOT NULL CHECK(length(target_reference) BETWEEN 1 AND 512),
 payload JSONB NOT NULL CHECK(jsonb_typeof(payload)='object'),
 operation_status TEXT NOT NULL CHECK(operation_status IN ('QUEUED','DISPATCHING','SUCCEEDED','FAILED','UNKNOWN','CANCELLED')),
 dispatch_attempt_count INTEGER NOT NULL DEFAULT 0 CHECK(dispatch_attempt_count >= 0),
 dispatch_claim_id UUID, dispatch_claim_expires_at TIMESTAMPTZ,
 provider_request_id TEXT, provider_idempotency_key TEXT, last_error_code TEXT,
 created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
 dispatch_started_at TIMESTAMPTZ, completed_at TIMESTAMPTZ, result_evidence JSONB,
 UNIQUE(principal_id,endpoint_scope,idempotency_key),
 UNIQUE(operation_id,resource_key,lease_id,fencing_token),
 FOREIGN KEY(lease_id,resource_key,fencing_token) REFERENCES resource_leases(lease_id,resource_key,fencing_token),
 CHECK(octet_length(payload::text) <= 262144),
 CHECK((operation_status IN ('SUCCEEDED','FAILED','CANCELLED')) = (completed_at IS NOT NULL)),
 CHECK((dispatch_claim_id IS NULL) = (dispatch_claim_expires_at IS NULL))
);
ALTER TABLE resource_guards ADD CONSTRAINT resource_guards_dispatch_owner_fk
 FOREIGN KEY(dispatching_operation_id,resource_key,current_lease_id,fencing_counter)
 REFERENCES protected_operations(operation_id,resource_key,lease_id,fencing_token) DEFERRABLE INITIALLY DEFERRED;
CREATE UNIQUE INDEX protected_operations_one_unresolved_per_resource ON protected_operations(resource_key)
 WHERE operation_status IN ('QUEUED','DISPATCHING','UNKNOWN');
CREATE TABLE resource_lease_events (
 event_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 lease_id UUID, resource_key TEXT NOT NULL REFERENCES resource_guards(resource_key),
 operation_id UUID, event_type TEXT NOT NULL CHECK(length(event_type) BETWEEN 1 AND 128),
 actor_principal_id TEXT NOT NULL CHECK(length(actor_principal_id) BETWEEN 1 AND 256),
 fencing_token BIGINT, evidence JSONB NOT NULL DEFAULT '{}'::jsonb CHECK(jsonb_typeof(evidence)='object'),
 occurred_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
 FOREIGN KEY(lease_id,resource_key,fencing_token) REFERENCES resource_leases(lease_id,resource_key,fencing_token),
 FOREIGN KEY(operation_id,resource_key,lease_id,fencing_token) REFERENCES protected_operations(operation_id,resource_key,lease_id,fencing_token),
 CHECK((lease_id IS NULL) = (fencing_token IS NULL)),
 CHECK(operation_id IS NULL OR lease_id IS NOT NULL)
);
CREATE TABLE lease_idempotency (
 principal_id TEXT NOT NULL, endpoint_scope TEXT NOT NULL, idempotency_key TEXT NOT NULL,
 request_fingerprint TEXT NOT NULL CHECK(request_fingerprint ~ '^[0-9a-f]{64}$'),
 lease_id UUID REFERENCES resource_leases(lease_id),
 operation_id UUID REFERENCES protected_operations(operation_id),
 response JSONB, created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
 PRIMARY KEY(principal_id,endpoint_scope,idempotency_key),
 CHECK(lease_id IS NULL OR operation_id IS NULL)
);
CREATE INDEX resource_leases_expiry_idx ON resource_leases(expires_at) WHERE lease_status IN ('CLAIMED','RENEWED');
CREATE INDEX protected_operations_queue_idx ON protected_operations(resource_key,created_at) WHERE operation_status IN ('QUEUED','DISPATCHING','UNKNOWN');
CREATE INDEX lease_events_resource_time_idx ON resource_lease_events(resource_key,occurred_at);
CREATE FUNCTION reject_lease_event_mutation() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION 'resource_lease_events is append-only'; END;
$$;
CREATE TRIGGER resource_lease_events_no_update_delete BEFORE UPDATE OR DELETE ON resource_lease_events
 FOR EACH ROW EXECUTE FUNCTION reject_lease_event_mutation();
CREATE TRIGGER resource_lease_events_no_truncate BEFORE TRUNCATE ON resource_lease_events
 FOR EACH STATEMENT EXECUTE FUNCTION reject_lease_event_mutation();
-- Separate reviewed migration required: non-login owner; least-privilege API/dispatcher/
-- reconciler/provider/auditor roles; REVOKE/GRANT; fixed-search_path SECURITY DEFINER
-- functions; deferred unresolved-operation/guard-pointer parity; legal transition enforcement.
COMMIT;
