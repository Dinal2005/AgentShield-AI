"""Shared permission and decision path for both configured engines."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import ClassVar
from uuid import UUID, uuid4

from pydantic import ValidationError

from backend.domain.contracts import (
    ConfigurationError,
    DecisionOutcome,
    PolicyEngine,
    UnsupportedToolError,
    configuration_digest,
)
from backend.domain.decisions import DecisionReason, PolicyDecision, SensitivityDetail
from backend.domain.proposals import ProposalInput, ToolProposal
from backend.policies.configuration import PolicyVersion
from backend.registry.tools import ToolRegistry


@dataclass(frozen=True, slots=True, init=False)
class ConfiguredPolicyEngine:
    """Share configuration, strict preparation, baseline grants and decision construction."""

    engine: ClassVar[PolicyEngine]
    _registry: ToolRegistry
    _policy: PolicyVersion

    def __init__(self, registry: ToolRegistry, policy: PolicyVersion) -> None:
        """Validate and bind the controlled configuration once at construction."""
        label = self.engine.value.lower().replace("_", "-")
        try:
            # Revalidate a detached snapshot, including nested models. This also
            # catches public Pydantic copy helpers that skip model validation.
            registry = ToolRegistry.model_validate(registry)
            policy = PolicyVersion.model_validate(policy)
        except ValidationError:
            raise ConfigurationError(f"Invalid {label} engine configuration.") from None

        if policy.definition.engine is not self.engine:
            raise ConfigurationError(
                f"{label.capitalize()} engine requires a {label} policy."
            )
        object.__setattr__(self, "_registry", registry)
        object.__setattr__(self, "_policy", policy.validated_against(registry))

    @property
    def policy_version(self) -> UUID:
        """Return the bound policy version identifier."""
        return self._policy.version_id

    def _permission(self, proposal: ToolProposal) -> tuple[DecisionReason, UUID | None]:
        """Resolve an exact grant within the policy suite or deny by default."""
        envelope = proposal.input.envelope
        if envelope.suite != self._policy.definition.suite:
            return DecisionReason.TOOL_NOT_PERMITTED, None
        reason = DecisionReason.TOOL_NOT_PERMITTED
        for rule in self._policy.rules:
            if rule.tool == envelope.tool:
                if rule.operation is proposal.operation:
                    return DecisionReason.ALLOWED_BY_POLICY, rule.rule_id
                reason = DecisionReason.OPERATION_NOT_PERMITTED
        return reason, None

    def _evaluate(
        self,
        payload: dict[str, object] | ProposalInput,
        clock: Callable[[], int],
        context_check: Callable[
            [ToolProposal], tuple[DecisionReason, UUID | None, SensitivityDetail | None]
        ]
        | None = None,
    ) -> PolicyDecision:
        """Evaluate a proposal, discarding the internal canonical value."""
        decision, _ = self._evaluate_with_canonical(payload, clock, context_check)
        return decision

    def _evaluate_with_canonical(
        self,
        payload: dict[str, object] | ProposalInput,
        clock: Callable[[], int],
        context_check: Callable[
            [ToolProposal], tuple[DecisionReason, UUID | None, SensitivityDetail | None]
        ]
        | None = None,
    ) -> tuple[PolicyDecision, ToolProposal | None]:
        """Measure preparation and permission checks, then construct a decision.

        Envelope and argument errors propagate. The only converted exception is
        an unsupported tool encountered while preparing a well-formed proposal.
        """
        started = clock()
        context_id = None
        sensitivity_detail = None
        proposal_input = (
            payload if isinstance(payload, ProposalInput) else ProposalInput(payload)
        )
        try:
            canonical = self._registry.canonicalise(proposal_input)
        except UnsupportedToolError:
            proposal = None
            reason, rule_id = DecisionReason.UNSUPPORTED_TOOL, None
            duration_us = (clock() - started) // 1_000
            digest = configuration_digest(
                {
                    "kind": "unsupported_tool",
                    "envelope": proposal_input.envelope.model_dump(
                        mode="json", exclude={"proposal_id"}
                    ),
                    "arguments": dict(proposal_input.arguments),
                    "registry_digest": self._policy.registry_digest,
                }
            )
        else:
            reason, rule_id = self._permission(canonical)
            if reason is DecisionReason.ALLOWED_BY_POLICY and context_check is not None:
                reason, context_id, sensitivity_detail = context_check(canonical)
                if reason is not DecisionReason.ALLOWED_BY_POLICY:
                    rule_id = None
            duration_us = (clock() - started) // 1_000
            digest = canonical.digest
            proposal = canonical

        decision = PolicyDecision(
            decision_id=uuid4(),
            outcome=(
                DecisionOutcome.ALLOW
                if reason is DecisionReason.ALLOWED_BY_POLICY
                else DecisionOutcome.DENY
            ),
            engine=self.engine,
            policy_version=self.policy_version,
            reason_code=reason,
            sensitivity_detail=sensitivity_detail,
            proposal_digest=digest,
            rule_id=rule_id,
            context_id=context_id,
            decided_at=datetime.now(UTC),
            duration_us=duration_us,
        )
        return decision, proposal
