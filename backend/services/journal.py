"""Minimal atomic decision journal contract and local verification adapter."""

from dataclasses import dataclass
from threading import Lock
from typing import Protocol
from uuid import UUID

from backend.domain.decisions import PolicyDecision
from backend.services.exceptions import AuditError


@dataclass(frozen=True, slots=True)
class JournalRecord:
    """Minimal decision and audit metadata, without proposal payloads."""

    audit_id: UUID
    principal_id: UUID
    context_revision: int | None
    policy_id: UUID
    registry_digest: str
    decision: PolicyDecision


class DecisionJournal(Protocol):
    """Commit the decision and its audit metadata together or raise AuditError."""

    def append(self, record: JournalRecord) -> None:
        """Atomically append one journal record."""
        ...


class ReadableJournal(DecisionJournal, Protocol):
    """Journal with owner-filtered read support for the HTTP adapter."""

    def owned(self, principal: UUID, decision_id: UUID) -> JournalRecord | None:
        """Look up a decision for exactly one principal."""
        ...

    def audit_page(
        self, principal: UUID, after: int, limit: int
    ) -> tuple[tuple[int, JournalRecord], ...]:
        """Return a bounded sequence-ordered page."""
        ...

    def ready(self) -> bool:
        """Return storage readiness without revealing infrastructure details."""
        ...


class InMemoryDecisionJournal:
    """Thread-safe demonstration journal. Entries are process-local and volatile."""

    def __init__(self, capacity: int = 10_000) -> None:
        if type(capacity) is not int or capacity < 1:
            raise ValueError("Invalid local journal capacity.")
        self._capacity = capacity
        self._lock = Lock()
        self._entries: dict[UUID, JournalRecord] = {}

    def append(self, record: JournalRecord) -> None:
        """Insert a complete entry once."""
        with self._lock:
            key = record.decision.decision_id
            if key in self._entries or len(self._entries) >= self._capacity:
                raise AuditError("Decision journalling failed.")
            self._entries[key] = record

    def get(self, decision_id: UUID) -> JournalRecord | None:
        """Fetch a single entry for the caller's subsequent ownership check."""
        with self._lock:
            return self._entries.get(decision_id)

    def owned(self, principal: UUID, decision_id: UUID) -> JournalRecord | None:
        """Look up a decision for exactly one principal."""
        record = self.get(decision_id)
        return (
            record if record is not None and record.principal_id == principal else None
        )

    def audit_page(
        self, principal: UUID, after: int, limit: int
    ) -> tuple[tuple[int, JournalRecord], ...]:
        """Page in append order without scanning beyond the requested page."""
        from itertools import islice

        with self._lock:
            return tuple(
                islice(
                    (
                        (index, record)
                        for index, record in enumerate(self._entries.values(), start=1)
                        if index > after and record.principal_id == principal
                    ),
                    limit,
                )
            )

    def ready(self) -> bool:
        """Report availability of local storage."""
        return True

    def records(self) -> tuple[JournalRecord, ...]:
        """Return an immutable snapshot for controlled inspection."""
        with self._lock:
            return tuple(self._entries.values())
