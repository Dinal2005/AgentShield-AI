"""Controlled in-memory context lifecycle and scoped fact evidence."""

from collections.abc import Iterator
from contextlib import AbstractContextManager, contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from threading import Lock
from typing import Protocol
from uuid import UUID

from pydantic import AwareDatetime, field_validator, model_validator

from backend.domain.context import (
    ContextBinding,
    TrustedContextInput,
    TrustedTaskContext,
    VerifiedFact,
)
from backend.domain.contracts import Identifier, PositiveRevision
from backend.services.exceptions import ProviderError


class ContextStatus(StrEnum):
    """Current context lifecycle states."""

    ACTIVE = "ACTIVE"
    REVOKED = "REVOKED"


class ConditionObservation(VerifiedFact):
    """A controlled fact tied to one exact context revision and source."""

    context_id: UUID
    revision: PositiveRevision
    source_id: UUID
    observed_at: AwareDatetime
    expires_at: AwareDatetime

    @field_validator("observed_at", "expires_at")
    @classmethod
    def as_utc(cls, instant: datetime) -> datetime:
        """Compare evidence times on a single timeline."""
        return instant.astimezone(UTC)

    @model_validator(mode="after")
    def validate_interval(self) -> "ConditionObservation":
        """Require a nonempty freshness interval."""
        if self.observed_at >= self.expires_at:
            raise ValueError("Invalid fact validity interval.")
        return self


@dataclass(frozen=True, slots=True)
class ContextSnapshot:
    """Immutable current context, status and provisioned observations."""

    context: TrustedTaskContext
    status: ContextStatus
    observations: tuple[ConditionObservation, ...]

    def evidence_at(self, instant: datetime) -> TrustedContextInput:
        """Withhold required fact groups if any observation is unusable."""
        ctx = self.context
        invalid_names = {
            fact.name
            for fact in self.observations
            if (fact.context_id, fact.revision) != (ctx.context_id, ctx.revision)
            or not fact.observed_at <= instant < fact.expires_at
        }
        return TrustedContextInput(
            context=ctx,
            binding=ContextBinding(
                context_id=ctx.context_id,
                revision=ctx.revision,
                task_id=ctx.task_id,
                principal_id=ctx.principal_id,
                suite=ctx.suite,
                purpose=ctx.purpose,
                active=self.status is ContextStatus.ACTIVE,
            ),
            facts=tuple(
                VerifiedFact(name=fact.name, value=fact.value)
                for fact in self.observations
                if fact.name not in invalid_names
            ),
        )


class ContextProvider(Protocol):
    """Read current context by exact ownership and hold it through decision commit."""

    def current(
        self, principal_id: UUID, task_id: UUID | None, suite: str
    ) -> AbstractContextManager[ContextSnapshot | None]:
        """Yield one consistent current snapshot or no visible context."""
        ...


@dataclass(frozen=True, slots=True)
class _ContextReader:
    """Expose lookup without administrative operations."""

    store: "InMemoryContextStore"

    def current(
        self, principal_id: UUID, task_id: UUID | None, suite: str
    ) -> AbstractContextManager[ContextSnapshot | None]:
        return self.store._current(principal_id, task_id, suite)


class InMemoryContextStore:
    """Administrative object held by trusted local composition code."""

    def __init__(self, fact_sources: frozenset[UUID]) -> None:
        self._sources = frozenset(fact_sources)
        self._lock = Lock()
        self._by_id: dict[UUID, ContextSnapshot] = {}
        self._by_binding: dict[tuple[UUID, UUID | None, str], UUID] = {}

    def reader(self) -> ContextProvider:
        """Give the service only the lookup interface."""
        return _ContextReader(self)

    def provision(
        self,
        context: TrustedTaskContext,
        observations: tuple[ConditionObservation, ...] = (),
    ) -> None:
        """Register revision one or advance exactly one revision with narrower scope."""
        context = TrustedTaskContext.model_validate(context)
        facts = tuple(
            ConditionObservation.model_validate(fact) for fact in observations
        )
        if any(
            (fact.context_id, fact.revision) != (context.context_id, context.revision)
            or fact.source_id not in self._sources
            for fact in facts
        ):
            raise ProviderError("Context fact configuration is invalid.")
        key = (context.principal_id, context.task_id, context.suite)
        with self._lock:
            old = self._by_id.get(context.context_id)
            if old is None:
                if context.revision != 1 or key in self._by_binding:
                    raise ProviderError(
                        "Context registration conflicts with current state."
                    )
            else:
                previous = old.context
                if (
                    old.status is not ContextStatus.ACTIVE
                    or self._by_binding.get(key) != context.context_id
                    or context.revision != previous.revision + 1
                    or context.purpose != previous.purpose
                    or context.valid_from < previous.valid_from
                    or context.expires_at > previous.expires_at
                    or not context.operations <= previous.operations
                    or not context.resources.identities <= previous.resources.identities
                    or not context.recipients.identities
                    <= previous.recipients.identities
                    or not context.destinations.identities
                    <= previous.destinations.identities
                    or not set(previous.conditions) <= set(context.conditions)
                ):
                    raise ProviderError(
                        "Context revision conflicts with current state."
                    )
            self._by_binding[key] = context.context_id
            self._by_id[context.context_id] = ContextSnapshot(
                context, ContextStatus.ACTIVE, facts
            )

    def revoke(self, context_id: UUID, revision: int) -> None:
        """Revoke the exact current revision. A revoked context cannot be reactivated."""
        with self._lock:
            snapshot = self._by_id.get(context_id)
            if snapshot is None or snapshot.context.revision != revision:
                raise ProviderError("Context revision is unavailable.")
            self._by_id[context_id] = ContextSnapshot(
                snapshot.context,
                ContextStatus.REVOKED,
                (),
            )

    @contextmanager
    def _current(
        self, principal_id: UUID, task_id: UUID | None, suite: Identifier
    ) -> Iterator[ContextSnapshot | None]:
        # Keep revocation and replacement out of the evaluation/journal interval.
        with self._lock:
            context_id = self._by_binding.get((principal_id, task_id, suite))
            yield self._by_id[context_id] if context_id is not None else None
