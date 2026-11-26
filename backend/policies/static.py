"""Static tool-and-operation authorisation against a frozen policy snapshot."""

from time import perf_counter_ns

from backend.domain.contracts import PolicyEngine
from backend.domain.decisions import PolicyDecision
from backend.policies._baseline import ConfiguredPolicyEngine


class StaticPolicyEngine(ConfiguredPolicyEngine):
    """Evaluate exact tool-operation grants with no task-specific inputs."""

    __slots__ = ()
    engine = PolicyEngine.STATIC

    def evaluate(self, payload: dict[str, object]) -> PolicyDecision:
        """Return the shared baseline decision."""
        return self._evaluate(payload, perf_counter_ns)
