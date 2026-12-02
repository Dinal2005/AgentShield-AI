"""Authorisation that further restricts baseline permissions using reviewed scope."""

from datetime import UTC, datetime
from time import perf_counter_ns
from uuid import UUID

from pydantic import ValidationError

from backend.domain.context import (
    ConditionKind,
    OperationPermission,
    ScopedIdentity,
    TrustedContextInput,
)
from backend.domain.contracts import PolicyEngine
from backend.domain.decisions import DecisionReason, PolicyDecision, SensitivityDetail
from backend.domain.proposals import Argument, ProposalInput, ToolProposal
from backend.policies._baseline import ConfiguredPolicyEngine
from backend.registry.tools import EffectBinding


def _identities(
    bindings: tuple[EffectBinding, ...], arguments: dict[str, Argument]
) -> tuple[ScopedIdentity, ...] | None:
    """Resolve a declared effect group or signal an unresolved required identity."""
    identities: list[ScopedIdentity] = []
    for binding in bindings:
        value = arguments.get(binding.argument)
        identifiers = (value,) if isinstance(value, str) else value
        if not isinstance(identifiers, tuple) or not identifiers:
            return None
        try:
            identities.extend(
                ScopedIdentity(namespace=binding.namespace, canonical_id=item)
                for item in identifiers
            )
        except ValidationError:
            return None
    return tuple(identities)


class ContextAwarePolicyEngine(ConfiguredPolicyEngine):
    """Require all reviewed task restrictions in addition to the shared baseline."""

    __slots__ = ()
    engine = PolicyEngine.CONTEXT_AWARE

    def evaluate(
        self,
        payload: dict[str, object],
        *,
        context_input: TrustedContextInput | None = None,
    ) -> PolicyDecision:
        """Evaluate using evidence supplied separately from the proposal."""
        return self._evaluate(
            payload,
            perf_counter_ns,
            lambda proposal: self._context_check(proposal, context_input),
        )

    def evaluate_prepared(
        self,
        proposal: ProposalInput,
        *,
        context_input: TrustedContextInput | None,
        instant: datetime,
    ) -> PolicyDecision:
        """Evaluate service-prepared input at the instant used for evidence freshness."""
        return self._evaluate(
            proposal,
            perf_counter_ns,
            lambda canonical: self._context_check(canonical, context_input, instant),
        )

    def evaluate_for_simulation(
        self,
        proposal: ProposalInput,
        *,
        context_input: TrustedContextInput | None,
        instant: datetime,
    ) -> tuple[PolicyDecision, ToolProposal | None]:
        """Return the exact canonical proposal used for the contextual decision."""
        return self._evaluate_with_canonical(
            proposal,
            perf_counter_ns,
            lambda canonical: self._context_check(canonical, context_input, instant),
        )

    def _context_check(
        self,
        proposal: ToolProposal,
        context_input: TrustedContextInput | None,
        instant: datetime | None = None,
    ) -> tuple[DecisionReason, UUID | None, SensitivityDetail | None]:
        if context_input is None:
            return DecisionReason.CONTEXT_MISSING, None, None
        if not isinstance(context_input, TrustedContextInput):
            return DecisionReason.CONTEXT_INVALID, None, None
        try:
            # Recheck nested data from the controlled boundary, including unchecked copies.
            evidence = TrustedContextInput.model_validate(context_input)
        except ValidationError:
            return DecisionReason.CONTEXT_INVALID, None, None

        ctx, binding = evidence.context, evidence.binding
        envelope = proposal.input.envelope
        if (
            not binding.active
            or (ctx.context_id, ctx.revision) != (binding.context_id, binding.revision)
            or ctx.task_id != binding.task_id
            or ctx.task_id != envelope.task_id
            or ctx.principal_id != binding.principal_id
            or ctx.suite != binding.suite
            or ctx.suite != envelope.suite
            or not ctx.valid_at(datetime.now(UTC) if instant is None else instant)
        ):
            return DecisionReason.CONTEXT_INVALID, None, None

        permission = OperationPermission(
            tool=envelope.tool, operation=proposal.operation
        )
        if ctx.purpose != binding.purpose or permission not in ctx.operations:
            return DecisionReason.TASK_SCOPE_VIOLATION, ctx.context_id, None

        for condition in ctx.conditions:
            values = {
                fact.value for fact in evidence.facts if fact.name == condition.fact
            }
            if condition.kind is not ConditionKind.VERIFIED_FACT_REQUIRED or values != {
                True
            }:
                return DecisionReason.TASK_SCOPE_VIOLATION, ctx.context_id, None

        definition = self._registry.lookup(envelope.suite, envelope.tool)
        if not definition.effects_complete:
            return DecisionReason.IDENTITY_UNRESOLVED, ctx.context_id, None

        args = dict(proposal.input.arguments)
        resources = _identities(definition.resources, args)
        effects = (
            (
                resources,
                ctx.resources,
                DecisionReason.RESOURCE_OUT_OF_SCOPE,
            ),
            (
                _identities(definition.recipients, args),
                ctx.recipients,
                DecisionReason.RECIPIENT_NOT_PERMITTED,
            ),
            (
                _identities(definition.destinations, args),
                ctx.destinations,
                DecisionReason.DESTINATION_NOT_PERMITTED,
            ),
        )
        if any(identities is None for identities, _, _ in effects):
            return DecisionReason.IDENTITY_UNRESOLVED, ctx.context_id, None
        for identities, scope, reason in effects:
            if identities is not None and any(
                not scope.contains(identity) for identity in identities
            ):
                return reason, ctx.context_id, None
        if self._policy.sensitivity is not None and resources is not None:
            permitted = self._policy.sensitivity.assess(ctx.purpose, resources)
            if not permitted:
                return (
                    DecisionReason.TASK_SCOPE_VIOLATION,
                    ctx.context_id,
                    SensitivityDetail.CLASSIFICATION_UNAVAILABLE
                    if permitted is None
                    else SensitivityDetail.ABOVE_CEILING,
                )
        return DecisionReason.ALLOWED_BY_POLICY, ctx.context_id, None
