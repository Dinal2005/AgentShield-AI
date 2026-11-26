"""Framework-independent decision interface for configured engines."""

from typing import Protocol
from uuid import UUID

from backend.domain.contracts import PolicyEngine
from backend.domain.decisions import PolicyDecision


class AuthorisationEngine(Protocol):
    """Evaluate a decoded proposal using the engine's controlled configuration."""

    @property
    def engine(self) -> PolicyEngine:
        """Identify the configured engine."""
        ...

    @property
    def policy_version(self) -> UUID:
        """Identify the policy version used for decisions."""
        ...

    def evaluate(self, payload: dict[str, object]) -> PolicyDecision:
        """Validate and evaluate or propagate a typed input or configuration failure."""
        ...
