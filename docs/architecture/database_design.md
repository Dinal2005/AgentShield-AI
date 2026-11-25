# PostgreSQL 16 design

Proposed logical and physical schema. PolicyDefinition owns revisions, each revision owns fixed operation grants, and reviewed TrustedTaskContext owns typed scope grants. PolicyDecision links the resolved policy version and optional context. AuditEvent records the committed decision. Evaluation runs, labels and results remain offline, reducing leakage and avoiding duplication of the archive.

## Physical specification

Columns are NOT NULL unless identified as nullable. UUIDs are application-generated. Use timestamptz for UTC instants. PK and unique constraints provide default B-tree indexes. Digests are bytea checked for 32 bytes. Enumerated columns use CHECK constraints on the values defined below or in the linked domain contract.

| Table and purpose | Columns and keys | Constraints and additional indexes |
| --- | --- | --- |
| tool_definitions, versioned registry | id uuid PK, registry_revision integer, suite text, tool_name text, argument_schema jsonb, operation_map jsonb | Unique (registry_revision, suite, tool_name). Revision positive. Both JSON values must be objects. Immutable per revision. |
| policy_definitions, stable identities | id uuid PK, suite text, engine text, name text | Unique (suite, engine). Engine STATIC or CONTEXT_AWARE. |
| policy_versions, frozen snapshots | id uuid PK, definition_id uuid FK policy_definitions, revision integer, registry_revision integer, configuration_digest bytea, published_at timestamptz | Unique (definition_id, revision), positive revisions. Definition prefix supports version lookup. |
| policy_rules, tool-operation grants | id uuid PK, version_id uuid FK policy_versions, tool_id uuid FK tool_definitions, operation text | Unique (version_id, tool_id, operation). Index tool_id. Publication validates matching suite and registry revision and operation membership. Rules are frozen in one publication transaction. |
| trusted_task_contexts, reviewed bindings | id uuid PK, principal_id uuid, task_id uuid, suite text, revision integer, purpose_code text, valid_from timestamptz, expires_at timestamptz, provenance_ref text, conditions jsonb | Unique (principal_id, task_id, revision). Positive revision and expires_at greater than valid_from. Conditions must be a JSON array using a closed predicate vocabulary. Binding lookup uses unique index. |
| context_grants, typed exact scopes | context_id uuid FK trusted_task_contexts, scope_kind text, namespace text, canonical_id text | Composite PK covers all columns. Scope kind OPERATION, RESOURCE, RECIPIENT or DESTINATION. No blank namespace or canonical ID. |
| authorisation_decisions, outcome journal | id uuid PK, principal_id uuid, version_id uuid FK policy_versions, context_id uuid nullable FK trusted_task_contexts, rule_id uuid nullable FK policy_rules, proposal_digest bytea, outcome text, reason_code text, decided_at timestamptz, duration_us bigint | Outcome ALLOW or DENY, duration nonnegative. Composite FK (rule_id, version_id) to policy_rules (id, version_id), which needs a supporting unique constraint. Index (principal_id, decided_at, id), version_id and context_id. Restrict reason_code to the closed decision reason list in the policy design and enforce consistency with outcome. |
| audit_events, recorded decision events | id uuid PK, decision_id uuid FK authorisation_decisions, actor_id uuid, event_type text, occurred_at timestamptz | Unique decision_id, event_type constrained to DECISION_RECORDED for this release. Index (occurred_at, id). |

Use restrictive foreign keys. Validate cross-table context binding and policy publication invariants in the application transaction before insertion. Proposal arguments, request text, endpoint values, original traces and reference labels are absent from operational decisions and events. Use JSONB for versioned tool contracts and structured condition predicates where heterogeneous shape warrants it. Normalised grant and rule rows avoid repeating permissions, policy identity and decision metadata.

## Retention and append-only controls

The runtime role reads permitted configuration and appends decisions and audits. Revoke UPDATE, DELETE and TRUNCATE on journal tables. A separate owner manages DDL. Persist the decision and exactly one event in one transaction. The unique FK enforces at most one event, while the application transaction provides completeness. Role tests verify both assumptions. Table owners and privileged operators can override database controls, so append-only privileges do not provide cryptographic tamper evidence.

Retain referenced policy and context revisions while dependent journal rows exist. Keep tool definitions and policy configuration as reproducibility records under the approved retention plan. Expire context validity independently of storage retention. Use an authorised maintenance role for expiry-based deletion of audit events, decisions and then unreferenced context or policy rows. Retention periods, backup expiry and legal exceptions are pending approval. See [security design](security_architecture.md).
