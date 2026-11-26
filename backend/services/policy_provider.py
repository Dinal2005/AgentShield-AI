"""Controlled operational policy selection by exact suite."""

from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from backend.domain.contracts import ConfigurationError
from backend.policies.configuration import PolicyVersion
from backend.policies.context_aware import ContextAwarePolicyEngine
from backend.registry.tools import ToolRegistry


@dataclass(frozen=True, slots=True, init=False)
class OperationalPolicy:
    """Bind one contextual engine and its provenance together at setup."""

    suite: str
    policy_id: UUID
    registry_digest: str
    engine: ContextAwarePolicyEngine

    def __init__(self, registry: ToolRegistry, version: PolicyVersion) -> None:
        engine = ContextAwarePolicyEngine(registry, version)
        object.__setattr__(self, "suite", version.definition.suite)
        object.__setattr__(self, "policy_id", version.definition.policy_id)
        object.__setattr__(self, "registry_digest", version.registry_digest)
        object.__setattr__(self, "engine", engine)


class PolicyProvider(Protocol):
    """Resolve a preapproved operational policy."""

    def resolve(self, suite: str) -> OperationalPolicy | None:
        """Return the controlled contextual policy for the requested suite."""
        ...


class InMemoryPolicyProvider:
    """Hold fixed contextual policies supplied by trusted local setup."""

    def __init__(self, policies: tuple[OperationalPolicy, ...]) -> None:
        self._policies = {policy.suite: policy for policy in policies}
        if len(self._policies) != len(policies):
            raise ConfigurationError("Multiple operational policies for one suite.")

    def resolve(self, suite: str) -> OperationalPolicy | None:
        """Look up the exact suite and never substitute another policy."""
        return self._policies.get(suite)
