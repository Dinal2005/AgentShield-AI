"""Reviewed scope data contracts. Trust is established by a later service."""

from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID

from pydantic import AwareDatetime, field_validator, model_validator

from backend.domain.contracts import (
    Contract,
    Identifier,
    OperationType,
    PositiveRevision,
    ScopeIdentifier,
)


class OperationPermission(Contract):
    """An exact tool and operation grant within the enclosing suite."""

    tool: Identifier
    operation: OperationType


class ScopedIdentity(Contract):
    """An identifier and its explicit comparison namespace."""

    namespace: Identifier
    canonical_id: ScopeIdentifier


class IdentityScope(Contract):
    """A finite set of exact grants. Empty scope grants nothing."""

    identities: frozenset[ScopedIdentity] = frozenset()

    def contains(self, identity: ScopedIdentity) -> bool:
        """Require exact namespace and identifier equality."""
        return identity in self.identities


class ResourceScope(IdentityScope):
    """Resource grants."""


class RecipientScope(IdentityScope):
    """Recipient grants."""


class DestinationScope(IdentityScope):
    """Destination grants."""


class ConditionKind(StrEnum):
    """Closed vocabulary for future reviewed condition handling."""

    VERIFIED_FACT_REQUIRED = "VERIFIED_FACT_REQUIRED"


class TaskCondition(Contract):
    """Reference a reviewed fact without carrying executable instructions."""

    kind: ConditionKind
    fact: Identifier


class ContextProvenance(Contract):
    """Opaque evidence and review pointers from controlled provisioning."""

    evidence_id: UUID
    reviewer_id: UUID
    reviewed_at: AwareDatetime

    @field_validator("reviewed_at")
    @classmethod
    def utc_review_time(cls, timestamp: datetime) -> datetime:
        """Store provenance time as a UTC instant."""
        return timestamp.astimezone(UTC)


class TrustedTaskContext(Contract):
    """An immutable context snapshot whose authority must be verified externally."""

    context_id: UUID
    revision: PositiveRevision
    task_id: UUID
    principal_id: UUID
    suite: Identifier
    purpose: Identifier
    operations: frozenset[OperationPermission]
    resources: ResourceScope
    recipients: RecipientScope
    destinations: DestinationScope
    conditions: tuple[TaskCondition, ...]
    provenance: ContextProvenance
    valid_from: AwareDatetime
    expires_at: AwareDatetime

    @field_validator("valid_from", "expires_at")
    @classmethod
    def utc_validity_time(cls, timestamp: datetime) -> datetime:
        """Compare UTC instants even when a local clock changes offsets."""
        return timestamp.astimezone(UTC)

    @field_validator("conditions")
    @classmethod
    def unique_conditions(
        cls, conditions: tuple[TaskCondition, ...]
    ) -> tuple[TaskCondition, ...]:
        """Reject duplicate reviewed facts."""
        if len(set(conditions)) != len(conditions):
            raise ValueError("Duplicate task conditions.")
        return conditions

    @model_validator(mode="after")
    def validate_window(self) -> "TrustedTaskContext":
        """Require a nonempty validity interval with prior review."""
        if (
            self.expires_at <= self.valid_from
            or self.provenance.reviewed_at > self.valid_from
        ):
            raise ValueError("Invalid reviewed context validity interval.")
        return self

    def valid_at(self, instant: datetime) -> bool:
        """Check the half-open validity window, independently of caller binding."""
        if instant.utcoffset() is None:
            raise ValueError("Evaluation time must include a timezone.")
        return self.valid_from <= instant < self.expires_at


class ContextBinding(Contract):
    """A controlled lookup's expected context identity and current state."""

    context_id: UUID
    revision: PositiveRevision
    task_id: UUID
    principal_id: UUID
    suite: Identifier
    purpose: Identifier
    active: bool


class VerifiedFact(Contract):
    """A structured proposition observed for the bound context."""

    name: Identifier
    value: bool


class TrustedContextInput(Contract):
    """Separate context and evidence channel reserved for the trusted caller.

    An authenticated service must establish provenance before calling the engine.
    """

    context: TrustedTaskContext
    binding: ContextBinding
    facts: tuple[VerifiedFact, ...] = ()
