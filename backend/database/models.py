"""SQLAlchemy Core table definitions for the operational PostgreSQL schema."""

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    Index,
    Integer,
    MetaData,
    String,
    Table,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.dialects.postgresql import JSONB

from backend.domain.decisions import DecisionReason

metadata = MetaData()
ENGINES = "'STATIC', 'CONTEXT_AWARE'"
OPERATIONS = "'READ', 'UPDATE', 'SEND'"
REASONS = ", ".join(f"'{reason.value}'" for reason in DecisionReason)

tool_definitions = Table(
    "tool_definitions",
    metadata,
    Column("id", Uuid, primary_key=True),
    Column("registry_revision", Integer, nullable=False),
    Column("suite", String(64), nullable=False),
    Column("tool_name", String(64), nullable=False),
    Column("operation", String(8), nullable=False),
    Column("definition", JSONB, nullable=False),
    UniqueConstraint("registry_revision", "suite", "tool_name"),
    CheckConstraint(
        "registry_revision > 0 AND jsonb_typeof(definition) = 'object'",
        name="ck_tool_revision",
    ),
    CheckConstraint(f"operation IN ({OPERATIONS})", name="ck_tool_operation"),
)

policy_definitions = Table(
    "policy_definitions",
    metadata,
    Column("id", Uuid, primary_key=True),
    Column("suite", String(64), nullable=False),
    Column("engine", String(16), nullable=False),
    Column("name", String(64), nullable=False),
    UniqueConstraint("suite", "engine"),
    UniqueConstraint("id", "engine"),
    CheckConstraint(f"engine IN ({ENGINES})", name="ck_policy_engine"),
)

policy_versions = Table(
    "policy_versions",
    metadata,
    Column("id", Uuid, primary_key=True),
    Column("definition_id", Uuid, nullable=False),
    Column("engine", String(16), nullable=False),
    Column("revision", Integer, nullable=False),
    Column("registry_revision", Integer, nullable=False),
    Column("registry_digest", String(64), nullable=False),
    Column("configuration_digest", String(64), nullable=False),
    Column("published_at", DateTime(timezone=True), nullable=False),
    ForeignKeyConstraint(
        ["definition_id", "engine"],
        ["policy_definitions.id", "policy_definitions.engine"],
    ),
    UniqueConstraint("definition_id", "revision"),
    UniqueConstraint("id", "definition_id", "engine", "registry_digest"),
    CheckConstraint(
        "revision > 0 AND registry_revision > 0", name="ck_policy_revision"
    ),
    CheckConstraint(
        "registry_digest ~ '^[0-9a-f]{64}$' AND configuration_digest ~ '^[0-9a-f]{64}$'",
        name="ck_policy_digests",
    ),
)

policy_rules = Table(
    "policy_rules",
    metadata,
    Column("id", Uuid, primary_key=True),
    Column("version_id", Uuid, ForeignKey("policy_versions.id"), nullable=False),
    Column(
        "tool_id", Uuid, ForeignKey("tool_definitions.id"), nullable=False, index=True
    ),
    Column("operation", String(8), nullable=False),
    UniqueConstraint("version_id", "tool_id", "operation"),
    UniqueConstraint("id", "version_id"),
    CheckConstraint(f"operation IN ({OPERATIONS})", name="ck_rule_operation"),
)

trusted_task_contexts = Table(
    "trusted_task_contexts",
    metadata,
    Column("id", Uuid, primary_key=True),
    Column("revision", Integer, primary_key=True),
    Column("principal_id", Uuid, nullable=False),
    Column("task_id", Uuid, nullable=False),
    Column("suite", String(64), nullable=False),
    Column("purpose", String(64), nullable=False),
    Column("evidence_id", Uuid, nullable=False),
    Column("reviewer_id", Uuid, nullable=False),
    Column("reviewed_at", DateTime(timezone=True), nullable=False),
    Column("valid_from", DateTime(timezone=True), nullable=False),
    Column("expires_at", DateTime(timezone=True), nullable=False),
    Column("conditions", JSONB, nullable=False),
    UniqueConstraint("id", "revision", "principal_id"),
    UniqueConstraint("principal_id", "task_id", "suite", "revision"),
    CheckConstraint(
        "revision > 0 AND reviewed_at <= valid_from AND valid_from < expires_at",
        name="ck_context_validity",
    ),
    CheckConstraint("jsonb_typeof(conditions) = 'array'", name="ck_context_conditions"),
)

context_grants = Table(
    "context_grants",
    metadata,
    Column("context_id", Uuid, primary_key=True),
    Column("revision", Integer, primary_key=True),
    Column("kind", String(16), primary_key=True),
    Column("namespace", String(64), primary_key=True),
    Column("canonical_id", String(128), primary_key=True),
    ForeignKeyConstraint(
        ["context_id", "revision"],
        ["trusted_task_contexts.id", "trusted_task_contexts.revision"],
    ),
    CheckConstraint(
        "kind IN ('OPERATION', 'RESOURCE', 'RECIPIENT', 'DESTINATION')",
        name="ck_scope_kind",
    ),
    CheckConstraint(
        "length(namespace) > 0 AND length(canonical_id) > 0", name="ck_scope_identity"
    ),
)

authorisation_decisions = Table(
    "authorisation_decisions",
    metadata,
    Column("id", Uuid, primary_key=True),
    Column("principal_id", Uuid, nullable=False),
    Column("policy_id", Uuid, nullable=False),
    Column("policy_version", Uuid, nullable=False, index=True),
    Column("engine", String(16), nullable=False),
    Column("registry_digest", String(64), nullable=False),
    Column("context_id", Uuid),
    Column("context_revision", Integer),
    Column("rule_id", Uuid),
    Column("proposal_digest", String(64), nullable=False),
    Column("outcome", String(5), nullable=False),
    Column("reason_code", String(32), nullable=False),
    Column("explanation", String(160), nullable=False),
    Column("decided_at", DateTime(timezone=True), nullable=False),
    Column("duration_us", BigInteger, nullable=False),
    ForeignKeyConstraint(
        ["policy_version", "policy_id", "engine", "registry_digest"],
        [
            "policy_versions.id",
            "policy_versions.definition_id",
            "policy_versions.engine",
            "policy_versions.registry_digest",
        ],
    ),
    ForeignKeyConstraint(
        ["context_id", "context_revision", "principal_id"],
        [
            "trusted_task_contexts.id",
            "trusted_task_contexts.revision",
            "trusted_task_contexts.principal_id",
        ],
    ),
    ForeignKeyConstraint(
        ["rule_id", "policy_version"], ["policy_rules.id", "policy_rules.version_id"]
    ),
    UniqueConstraint("id", "principal_id"),
    CheckConstraint(
        "(context_id IS NULL) = (context_revision IS NULL)",
        name="ck_decision_context_pair",
    ),
    CheckConstraint(
        "duration_us >= 0 AND isfinite(decided_at)", name="ck_decision_timing"
    ),
    CheckConstraint("proposal_digest ~ '^[0-9a-f]{64}$'", name="ck_proposal_digest"),
    CheckConstraint(
        f"reason_code IN ({REASONS}) AND outcome IN ('ALLOW', 'DENY') AND (outcome = 'ALLOW') = (reason_code = 'ALLOWED_BY_POLICY')",
        name="ck_decision_outcome",
    ),
)

audit_events = Table(
    "audit_events",
    metadata,
    Column("id", Uuid, primary_key=True),
    Column("sequence", BigInteger, Identity(always=True), nullable=False, unique=True),
    Column("decision_id", Uuid, nullable=False, unique=True),
    Column("actor_id", Uuid, nullable=False),
    Column("event_type", String(24), nullable=False),
    Column("occurred_at", DateTime(timezone=True), nullable=False),
    ForeignKeyConstraint(
        ["decision_id", "actor_id"],
        ["authorisation_decisions.id", "authorisation_decisions.principal_id"],
    ),
    CheckConstraint(
        "event_type = 'DECISION_RECORDED' AND isfinite(occurred_at)",
        name="ck_audit_metadata",
    ),
)
Index("ix_audit_actor_sequence", audit_events.c.actor_id, audit_events.c.sequence)
