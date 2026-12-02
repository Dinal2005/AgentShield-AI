"""Run a paired evaluation on a server-owned fictional proposal."""

from typing import Literal
from uuid import UUID, uuid4

from pydantic import BaseModel

from backend.api.composition import Runtime
from backend.api.enterprise import enterprise_catalogue, scenario_catalogue
from backend.api.errors import auth_required, forbidden, not_found
from backend.api.security import AuthenticatedCaller
from backend.domain.contracts import ConfigurationError, Contract, Identifier
from backend.domain.decisions import PolicyDecision
from backend.domain.proposals import ProposalInput
from backend.policies.context_aware import ContextAwarePolicyEngine
from backend.policies.static import StaticPolicyEngine


class ComparisonSelection(Contract):
    """Accept only a fixture selection, with no caller-provided proposal or context."""

    scenario: Identifier
    preset: Literal["legitimate", "unauthorised"]


class ComparisonDecision(BaseModel):
    engine: Literal["STATIC", "CONTEXT_AWARE"]
    policy_version: UUID
    outcome: Literal["ALLOW", "DENY"]
    reason_code: str
    explanation: str
    duration_us: int

    @classmethod
    def from_decision(cls, decision: PolicyDecision) -> "ComparisonDecision":
        return cls(
            engine=decision.engine.value,
            policy_version=decision.policy_version,
            outcome=decision.outcome.value,
            reason_code=decision.reason_code.value,
            explanation=decision.explanation,
            duration_us=decision.duration_us,
        )


class ComparisonResult(BaseModel):
    comparison_id: UUID
    static: ComparisonDecision
    contextual: ComparisonDecision


def compare(
    runtime: Runtime, identity: AuthenticatedCaller, selection: ComparisonSelection
) -> ComparisonResult:
    """Evaluate without the operational authorisation service or journal."""
    if not identity.grant.audit:
        raise forbidden()
    service = runtime.service
    principal = identity.caller.principal_id
    fixture = next(
        (
            item
            for item in scenario_catalogue(principal)
            if item.scenario_id == selection.scenario
        ),
        None,
    )
    if fixture is None:
        raise not_found()
    preset = (
        fixture.legitimate_preset
        if selection.preset == "legitimate"
        else fixture.unauthorised_preset
    )
    registry, static_version, context_version = enterprise_catalogue()
    if {(r.tool, r.operation) for r in static_version.rules} != {
        (r.tool, r.operation) for r in context_version.rules
    }:
        raise ConfigurationError("Demonstration baseline grants do not match.")
    payload = {**preset.model_dump(), "proposal_id": uuid4()}
    canonical = registry.canonicalise(ProposalInput(payload))
    with service.contexts.current(principal, preset.task_id, preset.suite) as snapshot:
        instant = service.clock()
        if not runtime.credentials.active(identity.grant):
            raise auth_required()
        identity.require_suite(preset.suite, instant)
        if snapshot is not None and (
            snapshot.context.principal_id,
            snapshot.context.task_id,
            snapshot.context.suite,
        ) != (principal, preset.task_id, preset.suite):
            snapshot = None
        evidence = snapshot.evidence_at(instant) if snapshot is not None else None
        static = StaticPolicyEngine(registry, static_version).evaluate(payload)
        contextual = ContextAwarePolicyEngine(
            registry, context_version
        ).evaluate_prepared(canonical.input, context_input=evidence, instant=instant)
    if (
        static.proposal_digest != canonical.digest
        or contextual.proposal_digest != canonical.digest
    ):
        raise ConfigurationError("Demonstration proposals do not match.")
    return ComparisonResult(
        comparison_id=uuid4(),
        static=ComparisonDecision.from_decision(static),
        contextual=ComparisonDecision.from_decision(contextual),
    )
