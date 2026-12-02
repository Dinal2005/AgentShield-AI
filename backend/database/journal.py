"""Transactional PostgreSQL journal and owner-filtered reads."""

from collections.abc import Iterator
from contextlib import contextmanager
from uuid import UUID

from sqlalchemy import Connection, Engine, RowMapping, insert, select, text
from sqlalchemy.exc import SQLAlchemyError

from backend.database.models import audit_events, authorisation_decisions
from backend.domain.contracts import DecisionOutcome, PolicyEngine
from backend.domain.decisions import DecisionReason, PolicyDecision, SensitivityDetail
from backend.services.exceptions import AuditError, ProviderError
from backend.services.journal import JournalRecord

SCHEMA_REVISION = "0001_operational_journal"


def require_schema(connection: Connection) -> None:
    """Require the migrated schema revision before using persistent storage."""
    revisions = (
        connection.execute(text("SELECT version_num FROM alembic_version"))
        .scalars()
        .all()
    )
    if revisions != [SCHEMA_REVISION]:
        raise ProviderError("Database schema is unavailable.")


class PostgresJournal:
    """Own short transactions and never return a decision before commit."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def ready(self) -> bool:
        """Probe the actual database and migration version without exposing diagnostics."""
        try:
            with self._read() as connection:
                connection.execute(select(authorisation_decisions.c.id).limit(0))
                connection.execute(select(audit_events.c.id).limit(0))
                return True
        except ProviderError:
            return False

    def append(self, record: JournalRecord) -> None:
        """Insert the decision and audit event in one transaction."""
        try:
            decision = PolicyDecision.model_validate(record.decision)
            with self._engine.begin() as connection:
                require_schema(connection)
                # Allocate audit sequence numbers in commit order for each actor.
                lock_key = int.from_bytes(
                    record.principal_id.bytes[-8:], "big", signed=True
                )
                connection.execute(
                    text("SELECT pg_advisory_xact_lock(:key)"), {"key": lock_key}
                )
                connection.execute(
                    insert(authorisation_decisions).values(
                        id=decision.decision_id,
                        principal_id=record.principal_id,
                        policy_id=record.policy_id,
                        policy_version=decision.policy_version,
                        engine=decision.engine.value,
                        registry_digest=record.registry_digest,
                        context_id=decision.context_id,
                        context_revision=record.context_revision,
                        rule_id=decision.rule_id,
                        proposal_digest=decision.proposal_digest,
                        outcome=decision.outcome.value,
                        reason_code=decision.reason_code.value,
                        explanation=decision.explanation,
                        decided_at=decision.decided_at,
                        duration_us=decision.duration_us,
                    )
                )
                connection.execute(
                    insert(audit_events).values(
                        id=record.audit_id,
                        actor_id=record.principal_id,
                        decision_id=decision.decision_id,
                        event_type="DECISION_RECORDED",
                        occurred_at=decision.decided_at,
                    )
                )
        except (SQLAlchemyError, ProviderError, ValueError):
            raise AuditError("Decision journalling failed.") from None

    @contextmanager
    def _read(self) -> Iterator[Connection]:
        try:
            with self._engine.connect() as connection:
                require_schema(connection)
                yield connection
        except (SQLAlchemyError, ValueError, KeyError):
            raise ProviderError("Decision storage is unavailable.") from None

    def owned(self, principal: UUID, decision_id: UUID) -> JournalRecord | None:
        """Filter owner and decision ID before reading a row."""
        d, a = authorisation_decisions, audit_events
        statement = (
            select(d, a.c.id.label("audit_id"))
            .join(
                a,
                a.c.decision_id == d.c.id,
            )
            .where(d.c.id == decision_id, d.c.principal_id == principal)
        )
        with self._read() as connection:
            row = connection.execute(statement).mappings().one_or_none()
            return _record(row) if row is not None else None

    def audit_page(
        self, principal: UUID, after: int, limit: int
    ) -> tuple[tuple[int, JournalRecord], ...]:
        """Read a bounded keyset page using the actor and sequence index."""
        d, a = authorisation_decisions, audit_events
        statement = (
            select(d, a.c.id.label("audit_id"), a.c.sequence)
            .select_from(
                a.join(d, d.c.id == a.c.decision_id),
            )
            .where(
                a.c.actor_id == principal,
                a.c.sequence > after,
            )
            .order_by(a.c.sequence)
            .limit(limit)
        )
        with self._read() as connection:
            return tuple(
                (row["sequence"], _record(row))
                for row in connection.execute(statement).mappings()
            )


def _record(row: RowMapping) -> JournalRecord:
    """Rebuild the domain projection. Explanations are derived from fixed templates."""
    detail = (
        next(
            (item for item in SensitivityDetail if item.value == row["explanation"]),
            None,
        )
        if row["reason_code"] == DecisionReason.TASK_SCOPE_VIOLATION
        else None
    )
    decision = PolicyDecision(
        sensitivity_detail=detail,
        decision_id=row["id"],
        outcome=DecisionOutcome(row["outcome"]),
        engine=PolicyEngine(row["engine"]),
        policy_version=row["policy_version"],
        reason_code=DecisionReason(row["reason_code"]),
        proposal_digest=row["proposal_digest"],
        rule_id=row["rule_id"],
        context_id=row["context_id"],
        decided_at=row["decided_at"],
        duration_us=row["duration_us"],
    )
    return JournalRecord(
        audit_id=row["audit_id"],
        principal_id=row["principal_id"],
        context_revision=row["context_revision"],
        policy_id=row["policy_id"],
        registry_digest=row["registry_digest"],
        decision=decision,
    )
