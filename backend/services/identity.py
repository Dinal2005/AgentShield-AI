"""Caller identity contracts and a controlled synthetic adapter."""

from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Protocol
from uuid import UUID

from pydantic import AwareDatetime, field_validator, model_validator

from backend.domain.contracts import Contract, Identifier


class VerifiedCaller(Contract):
    """Identity and suite entitlement established by an injected authority."""

    principal_id: UUID
    authority: Identifier
    suites: frozenset[Identifier]
    valid_from: AwareDatetime
    expires_at: AwareDatetime

    @field_validator("valid_from", "expires_at")
    @classmethod
    def as_utc(cls, instant: datetime) -> datetime:
        """Normalise identity validity to exact UTC instants."""
        return instant.astimezone(UTC)

    @model_validator(mode="after")
    def validate_interval(self) -> "VerifiedCaller":
        """Reject invalid identity validity windows."""
        if self.valid_from >= self.expires_at:
            raise ValueError("Invalid identity validity interval.")
        return self

    def permits(self, suite: str, instant: datetime) -> bool:
        """Check a current entitlement by exact suite and UTC instant."""
        return (
            suite in self.suites
            and self.valid_from <= instant.astimezone(UTC) < self.expires_at
        )


class IdentityProvider(Protocol):
    """Resolve an opaque local handle at the controlled identity boundary."""

    def resolve(self, handle: UUID) -> VerifiedCaller | None:
        """Return an established identity or no match."""
        ...


class InMemoryIdentityProvider:
    """Resolve identities from trusted local setup for synthetic verification."""

    def __init__(self, identities: Mapping[UUID, VerifiedCaller]) -> None:
        self._identities = {
            handle: VerifiedCaller.model_validate(caller)
            for handle, caller in identities.items()
        }

    def resolve(self, handle: UUID) -> VerifiedCaller | None:
        """The handle is looked up independently of all proposal data."""
        return self._identities.get(handle)
