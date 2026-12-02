"""Orchestrate local caller, policy, context and mandatory audit boundaries."""

import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID, uuid4

from pydantic import ValidationError

from backend.domain.contracts import ConfigurationError, DecisionOutcome
from backend.domain.decisions import PolicyDecision
from backend.domain.proposals import ProposalInput
from backend.services.context_provider import ContextProvider
from backend.services.exceptions import IdentityError, ProviderError
from backend.services.identity import IdentityProvider, VerifiedCaller
from backend.services.journal import DecisionJournal, JournalRecord
from backend.services.policy_provider import PolicyProvider
from backend.services.simulation import (
    ExecutionStatus,
    SimulationReceipt,
    _SimulationContinuation,
)

_LOG = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class AuthorisationResult:
    """Return an authorisation and, when enabled, its separate simulation status."""

    decision: PolicyDecision
    execution_status: ExecutionStatus = "not_attempted"
    receipt: SimulationReceipt | None = None


def _utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass(frozen=True, slots=True)
class AuthorisationService:
    """Authorise without executing tools or exposing administrative operations."""

    identities: IdentityProvider
    contexts: ContextProvider
    policies: PolicyProvider
    journal: DecisionJournal
    clock: Callable[[], datetime] = _utc_now

    def authorise(self, handle: UUID, payload: dict[str, object]) -> PolicyDecision:
        """Return a contextual decision only after mandatory journalling."""
        return self.authorise_request(handle, payload).decision

    def authorise_request(
        self, handle: UUID, payload: dict[str, object], *, simulate: bool = False
    ) -> AuthorisationResult:
        """Optionally issue an inert receipt after a journal acknowledgement."""
        caller = self.identities.resolve(handle) if isinstance(handle, UUID) else None
        if not isinstance(caller, VerifiedCaller):
            raise IdentityError("Verified caller is unavailable.")
        try:
            caller = VerifiedCaller.model_validate(caller)
        except ValidationError:
            raise IdentityError("Verified caller is unavailable.") from None

        proposal = ProposalInput(payload)
        envelope = proposal.envelope
        self._require_entitlement(caller, envelope.suite, self.clock())
        policy = self.policies.resolve(envelope.suite)
        if policy is None or policy.suite != envelope.suite:
            raise ConfigurationError("Operational policy is unavailable.")

        with self.contexts.current(
            caller.principal_id, envelope.task_id, envelope.suite
        ) as current:
            instant = self.clock()
            self._require_entitlement(caller, envelope.suite, instant)
            if current is not None and (
                current.context.principal_id,
                current.context.task_id,
                current.context.suite,
            ) != (caller.principal_id, envelope.task_id, envelope.suite):
                # Foreign and absent contexts share the same external outcome.
                current = None
            evidence = current.evidence_at(instant) if current is not None else None
            simulate = simulate and envelope.suite == "enterprise"
            if simulate:
                decision, canonical = policy.engine.evaluate_for_simulation(
                    proposal, context_input=evidence, instant=instant
                )
            else:
                decision = policy.engine.evaluate_prepared(
                    proposal, context_input=evidence, instant=instant
                )
                canonical = None
            self.journal.append(
                JournalRecord(
                    audit_id=uuid4(),
                    principal_id=caller.principal_id,
                    context_revision=(
                        current.context.revision
                        if current is not None
                        and decision.context_id == current.context.context_id
                        else None
                    ),
                    policy_id=policy.policy_id,
                    registry_digest=policy.registry_digest,
                    decision=decision,
                )
            )
            if not simulate or decision.outcome is not DecisionOutcome.ALLOW:
                return AuthorisationResult(decision)

            # The immutable input and registry are the ones used by the engine.
            # Keep the context lease through the immediate post-commit continuation.
            try:
                if canonical is None:
                    raise ValueError("Simulation proposal is unavailable.")
                receipt = _SimulationContinuation(canonical, decision).use(canonical)
            except Exception:
                _LOG.warning("Fictional execution failed after authorisation.")
                return AuthorisationResult(decision, "failed")
            return AuthorisationResult(decision, "simulated", receipt)

    @staticmethod
    def _require_entitlement(
        caller: VerifiedCaller, suite: str, instant: datetime
    ) -> None:
        if instant.utcoffset() is None:
            raise ProviderError("Service time is unavailable.")
        if not caller.permits(suite, instant):
            raise IdentityError("Verified caller is unavailable.")
