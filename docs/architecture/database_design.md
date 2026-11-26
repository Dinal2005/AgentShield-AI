# PostgreSQL 16 design

Phase 5B implements eight operational tables through Alembic revision `0001_operational_journal`, plus the Alembic version table. SQLAlchemy Core defines the tables. The service contract remains framework-independent.

## Physical schema

Columns are non-null unless marked optional. UUIDs are application-generated. PostgreSQL timestamptz stores instants, and the application connections use UTC. PK and unique constraints provide B-tree indexes.

| Table | Columns and types | Keys and constraints |
| --- | --- | --- |
| tool_definitions | id uuid, registry_revision integer, suite and tool_name varchar(64), operation varchar(8), definition jsonb | PK id, unique revision/suite/tool, positive revision, valid operation and JSON object checks |
| policy_definitions | id uuid, suite and name varchar(64), engine varchar(16) | PK id, unique suite/engine and id/engine, closed engine check |
| policy_versions | id and definition_id uuid, engine varchar(16), revision and registry_revision integer, registry_digest and configuration_digest varchar(64), published_at timestamptz | PK id, composite FK definition/engine, unique definition/revision and id/definition/engine/registry digest, positive revisions and lowercase SHA-256 checks |
| policy_rules | id, version_id and tool_id uuid, operation varchar(8) | PK id, FKs to version and tool, unique version/tool/operation and id/version, operation check and tool index |
| trusted_task_contexts | id, principal_id, task_id, evidence_id and reviewer_id uuid, revision integer, suite and purpose varchar(64), reviewed_at/valid_from/expires_at timestamptz, conditions jsonb | Composite PK id/revision, unique principal/task/suite/revision and id/revision/principal. Positive revision, ordered validity interval and array checks |
| context_grants | context_id uuid, revision integer, kind varchar(16), namespace varchar(64), canonical_id varchar(128) | All columns form PK, composite context FK, closed kind and nonempty identity checks |
| authorisation_decisions | id, principal_id, policy_id and policy_version uuid, optional context_id and rule_id uuid, optional context_revision integer, engine varchar(16), registry_digest and proposal_digest varchar(64), outcome varchar(5), reason_code varchar(32), explanation varchar(160), decided_at timestamptz, duration_us bigint | PK id, unique id/principal, composite FKs to policy version/definition/engine/digest, optional context/revision/principal and rule/version. CHECK context field pairing, finite timestamp, nonnegative duration, digest and consistent closed outcome/reason. Index policy_version |
| audit_events | id, decision_id and actor_id uuid, sequence bigint generated always, event_type varchar(24), occurred_at timestamptz | PK id, unique sequence and decision, composite decision/actor FK, fixed event type and finite time. Index actor/sequence for bounded reads |

The schema uses JSONB only for heterogeneous registry definitions and condition descriptors. It persists neither raw proposal values, bearer credentials, identity handles, archive traces nor labels. Digests are canonical hex representations. The reviewed publication workflow verifies rule/registry compatibility in Python. Journal foreign keys ensure that recorded policy, rule and context references identify existing provenance. The journal summary stores the fixed explanation and reconstructs the API explanation from the domain reason code.

## Transactions and privileges

A synchronous bounded SQLAlchemy pool supplies short connections. The journal opens one transaction, verifies the migration, takes a transaction-scoped per-principal advisory lock, inserts the decision and audit event and commits before returning. A deferred constraint trigger rejects a decision without an audit event at commit. Composite ownership and unique audit constraints prevent a mismatched or second audit event. Role tests verify that runtime cannot update or delete history or create schema objects. The provisioning role owns DDL and controlled snapshots. Auditor capability is enforced at the HTTP boundary. There is no separate database auditor account.

One actor's sequence is assigned under a transaction lock to avoid exposing a higher committed cursor before a lower uncommitted event. PostgreSQL retrieval filters owner or actor in SQL. Audit uses ascending sequence keysets with a bounded lookahead. Cursor signing keys remain process-local, so clients restart pagination after API restart.

Duplicates fail without replacing history. Confirmed insert and commit rejection rolls back both rows. If connectivity is lost at commit, the database may have committed even though the API reports failure. There is no client idempotency key or automatic retry. Reconcile against journal IDs when available. Retention is pending approval. Privileged owners can alter data and controls. This is append-only behaviour for the runtime role.

## Persisted configuration and volatile lifecycle

Controlled provisioning persists the fictional registry, policy and context provenance. Startup requires the matching approved policy digest and loads the stored demonstration context snapshots. The active policy provider is fixed in memory. Current context selection, revocation, condition observations, local credentials and identity remain process-local. Supersession and revocation do not survive restart or coordinate across processes. PostgreSQL rejects journal references to unprovisioned revisions. No durable context administration API is provided.

The 30-day fictional revision-one validity starts at provisioning. Repeated provisioning retains existing rows and timestamps, and refreshes the configured runtime role credential. Configure a dedicated disposable local environment when an expired demonstration needs resetting. Preserve the named demonstration volume unless separately authorised to remove it.
