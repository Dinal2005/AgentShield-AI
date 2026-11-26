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

    def records(self) -> tuple[JournalRecord, ...]:
        """Return an immutable snapshot for controlled inspection."""
        with self._lock:
            return tuple(self._entries.values())
