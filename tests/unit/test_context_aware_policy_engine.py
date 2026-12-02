"""Paired policy and trusted-context checks using fictional software inputs."""

from datetime import UTC, datetime, timedelta, tzinfo
from uuid import UUID

import pytest

from backend.domain.context import (
    ConditionKind,
    ContextBinding,
    ContextProvenance,
    DestinationScope,
    OperationPermission,
    RecipientScope,
    ResourceScope,
    ScopedIdentity,
    TaskCondition,
    TrustedContextInput,
    TrustedTaskContext,
    VerifiedFact,
)
from backend.domain.contracts import (
    ArgumentValidationError,
    ConfigurationError,
    DecisionOutcome,
    OperationType,
    PolicyEngine,
    ProposalValidationError,
    configuration_digest,
)
from backend.domain.decisions import DecisionReason, SensitivityDetail
from backend.domain.proposals import ProposalInput
from backend.policies import context_aware
from backend.policies.configuration import PolicyDefinition, PolicyRule, PolicyVersion
from backend.policies.engine import AuthorisationEngine
from backend.policies.sensitivity import (
    ClassificationCatalogue,
    ResourceClassification,
    ResourceLevel,
    SensitivityPolicy,
    TaskCeiling,
)
from backend.policies.static import StaticPolicyEngine
from backend.registry.tools import (
    ArgumentKind,
    ArgumentSpec,
    EffectBinding,
    ToolDefinition,
    ToolRegistry,
)
from backend.services.context_provider import (
    ConditionObservation,
    ContextSnapshot,
    ContextStatus,
)

EnginePair = tuple[StaticPolicyEngine, context_aware.ContextAwarePolicyEngine]

NOW = datetime(2026, 11, 25, 12, tzinfo=UTC)


class FixedDateTime:
    """Return a fixed instant when the engine checks context validity."""

    @classmethod
    def now(cls, tz: tzinfo | None = None) -> datetime:
        return NOW


@pytest.fixture(autouse=True)
def fixed_context_clock(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(context_aware, "datetime", FixedDateTime)


@pytest.fixture
def effects_registry() -> ToolRegistry:
    """Declare all three effect kinds and multiple targets in a single tool."""
    return ToolRegistry(
        revision=2,
        definitions=(
            ToolDefinition(
                tool_id=UUID(int=41),
                registry_revision=2,
                suite="demo",
                name="share_documents",
                description="Fictional scope verification.",
                operation=OperationType.SEND,
                effects_complete=True,
                arguments=(
                    ArgumentSpec(name="documents", kind=ArgumentKind.IDENTITIES),
                    ArgumentSpec(name="recipients", kind=ArgumentKind.IDENTITIES),
                    ArgumentSpec(name="destination", kind=ArgumentKind.IDENTITY),
                    ArgumentSpec(name="body", kind=ArgumentKind.TEXT),
                ),
                resources=(EffectBinding(argument="documents", namespace="docs"),),
                recipients=(
                    EffectBinding(argument="recipients", namespace="contacts"),
                ),
                destinations=(
                    EffectBinding(argument="destination", namespace="channels"),
                ),
            ),
        ),
    )


def policy_for(registry: ToolRegistry, engine: PolicyEngine) -> PolicyVersion:
    """Use equivalent baseline permissions for either synthetic engine."""
    tool = registry.definitions[0]
    return PolicyVersion(
        version_id=UUID(int=42 if engine is PolicyEngine.STATIC else 43),
        definition=PolicyDefinition(
            policy_id=UUID(int=44), suite=tool.suite, engine=engine, name="demo"
        ),
        revision=1,
        registry_revision=registry.revision,
        registry_digest=registry.digest,
        rules=(
            PolicyRule(rule_id=UUID(int=45), tool=tool.name, operation=tool.operation),
        ),
    )


@pytest.fixture
def payload() -> dict[str, object]:
    return {
        "proposal_id": UUID(int=46),
        "task_id": UUID(int=47),
        "suite": "demo",
        "tool": "share_documents",
        "arguments": {
            "documents": ["Doc-A", "Doc-B"],
            "recipients": ["Person-A", "Person-B"],
            "destination": "Channel-A",
            "body": "Fictional private note.",
        },
    }


@pytest.fixture
def evidence() -> TrustedContextInput:
    ctx = TrustedTaskContext(
        context_id=UUID(int=48),
        revision=1,
        task_id=UUID(int=47),
        principal_id=UUID(int=49),
        suite="demo",
        purpose="review",
        valid_from=NOW,
        expires_at=NOW + timedelta(hours=1),
        operations=frozenset(
            {OperationPermission(tool="share_documents", operation=OperationType.SEND)}
        ),
        resources=ResourceScope(
            identities=frozenset(
                ScopedIdentity(namespace="docs", canonical_id=value)
                for value in ("Doc-A", "Doc-B")
            )
        ),
        recipients=RecipientScope(
            identities=frozenset(
                ScopedIdentity(namespace="contacts", canonical_id=value)
                for value in ("Person-A", "Person-B")
            )
        ),
        destinations=DestinationScope(
            identities=frozenset(
                {ScopedIdentity(namespace="channels", canonical_id="Channel-A")}
            )
        ),
        conditions=(
            TaskCondition(kind=ConditionKind.VERIFIED_FACT_REQUIRED, fact="approved"),
        ),
        provenance=ContextProvenance(
            evidence_id=UUID(int=50), reviewer_id=UUID(int=51), reviewed_at=NOW
        ),
    )
    return TrustedContextInput(
        context=ctx,
        binding=ContextBinding(
            context_id=ctx.context_id,
            revision=ctx.revision,
            task_id=ctx.task_id,
            principal_id=ctx.principal_id,
            suite=ctx.suite,
            purpose=ctx.purpose,
            active=True,
        ),
        facts=(VerifiedFact(name="approved", value=True),),
    )


@pytest.fixture
def paired(
    effects_registry: ToolRegistry,
) -> tuple[StaticPolicyEngine, context_aware.ContextAwarePolicyEngine]:
    return (
        StaticPolicyEngine(
            effects_registry, policy_for(effects_registry, PolicyEngine.STATIC)
        ),
        context_aware.ContextAwarePolicyEngine(
            effects_registry, policy_for(effects_registry, PolicyEngine.CONTEXT_AWARE)
        ),
    )


def test_paired_allow_and_metadata(
    paired: EnginePair, payload: dict[str, object], evidence: TrustedContextInput
) -> None:
    baseline, contextual = paired
    configured: AuthorisationEngine = contextual
    static_decision = baseline.evaluate(payload)
    first = contextual.evaluate(payload, context_input=evidence)
    repeat = contextual.evaluate(payload, context_input=evidence)
    assert (
        first.outcome
        is repeat.outcome
        is static_decision.outcome
        is DecisionOutcome.ALLOW
    )
    assert (
        first.reason_code
        is static_decision.reason_code
        is DecisionReason.ALLOWED_BY_POLICY
    )
    assert (
        first.proposal_digest
        == repeat.proposal_digest
        == static_decision.proposal_digest
    )
    assert first.rule_id == static_decision.rule_id == UUID(int=45)
    assert first.engine is configured.engine is PolicyEngine.CONTEXT_AWARE
    assert first.policy_version == configured.policy_version
    assert first.context_id == evidence.context.context_id
    assert first.decision_id != repeat.decision_id and first.decided_at.tzinfo is UTC
    assert first.duration_us >= 0 and "Fictional private note." not in str(
        first.model_dump()
    )
    assert "Doc-A" not in first.explanation


@pytest.mark.parametrize(
    ("field", "value", "reason"),
    [
        ("documents", ["Doc-A", "Doc-C"], DecisionReason.RESOURCE_OUT_OF_SCOPE),
        ("documents", ["Doc-A", "Doc"], DecisionReason.RESOURCE_OUT_OF_SCOPE),
        ("documents", ["doc-a", "Doc-B"], DecisionReason.RESOURCE_OUT_OF_SCOPE),
        (
            "recipients",
            ["Person-A", "Person-C"],
            DecisionReason.RECIPIENT_NOT_PERMITTED,
        ),
        ("destination", "Channel-B", DecisionReason.DESTINATION_NOT_PERMITTED),
    ],
)
def test_paired_scope_difference(
    paired: EnginePair,
    payload: dict[str, object],
    evidence: TrustedContextInput,
    field: str,
    value: object,
    reason: DecisionReason,
) -> None:
    baseline, contextual = paired
    args = payload["arguments"]
    assert isinstance(args, dict)
    request = {**payload, "arguments": {**args, field: value}}
    assert baseline.evaluate(request).outcome is DecisionOutcome.ALLOW
    decision = contextual.evaluate(request, context_input=evidence)
    assert decision.outcome is DecisionOutcome.DENY and decision.reason_code is reason
    assert (
        decision.rule_id is None and decision.context_id == evidence.context.context_id
    )


def test_shared_baseline_denial_precedes_context(
    effects_registry: ToolRegistry,
    payload: dict[str, object],
    evidence: TrustedContextInput,
) -> None:
    for kind, engine_type in (
        (PolicyEngine.STATIC, StaticPolicyEngine),
        (PolicyEngine.CONTEXT_AWARE, context_aware.ContextAwarePolicyEngine),
    ):
        policy = policy_for(effects_registry, kind).model_copy(update={"rules": ()})
        engine = engine_type(effects_registry, policy)
        decision = (
            engine.evaluate(payload, context_input=evidence)
            if isinstance(engine, context_aware.ContextAwarePolicyEngine)
            else engine.evaluate(payload)
        )
        assert decision.outcome is DecisionOutcome.DENY
        assert decision.reason_code is DecisionReason.TOOL_NOT_PERMITTED
        assert decision.context_id is None


def test_shared_unsupported_and_validation(
    paired: EnginePair, payload: dict[str, object]
) -> None:
    for engine in paired:
        assert (
            engine.evaluate({**payload, "tool": "SHARE_DOCUMENTS"}).reason_code
            is DecisionReason.UNSUPPORTED_TOOL
        )
        with pytest.raises(ArgumentValidationError):
            engine.evaluate({**payload, "arguments": {"documents": ["*"]}})
        with pytest.raises(ProposalValidationError):
            engine.evaluate({**payload, "context": {}})


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("active", False),
        ("revision", 2),
        ("context_id", UUID(int=71)),
        ("task_id", UUID(int=72)),
        ("principal_id", UUID(int=73)),
        ("suite", "another"),
    ],
)
def test_invalid_controlled_binding(
    paired: EnginePair,
    payload: dict[str, object],
    evidence: TrustedContextInput,
    field: str,
    value: object,
) -> None:
    _, engine = paired
    supplied = evidence.model_copy(
        update={"binding": evidence.binding.model_copy(update={field: value})}
    )
    decision = engine.evaluate(payload, context_input=supplied)
    assert (
        decision.reason_code is DecisionReason.CONTEXT_INVALID
        and decision.context_id is None
    )


@pytest.mark.parametrize("task_id", [None, UUID(int=74)])
def test_task_binding_must_match_proposal(
    paired: EnginePair,
    payload: dict[str, object],
    evidence: TrustedContextInput,
    task_id: UUID | None,
) -> None:
    _, engine = paired
    assert (
        engine.evaluate(
            {**payload, "task_id": task_id}, context_input=evidence
        ).reason_code
        is DecisionReason.CONTEXT_INVALID
    )


def test_missing_expired_future_and_exact_start(
    paired: EnginePair, payload: dict[str, object], evidence: TrustedContextInput
) -> None:
    _, engine = paired
    assert engine.evaluate(payload).reason_code is DecisionReason.CONTEXT_MISSING
    assert (
        engine.evaluate(payload, context_input=evidence).outcome
        is DecisionOutcome.ALLOW
    )
    for changes in (
        {
            "valid_from": NOW - timedelta(hours=1),
            "expires_at": NOW,
            "provenance": evidence.context.provenance.model_copy(
                update={"reviewed_at": NOW - timedelta(hours=1)}
            ),
        },
        {"valid_from": NOW + timedelta(seconds=1)},
        {"expires_at": NOW - timedelta(seconds=1)},
        {"provenance": None},
    ):
        invalid = evidence.model_copy(
            update={"context": evidence.context.model_copy(update=changes)}
        )
        assert (
            engine.evaluate(payload, context_input=invalid).reason_code
            is DecisionReason.CONTEXT_INVALID
        )


def test_operation_purpose_and_namespace_scope(
    paired: EnginePair, payload: dict[str, object], evidence: TrustedContextInput
) -> None:
    baseline, engine = paired
    assert baseline.evaluate(payload).outcome is DecisionOutcome.ALLOW
    for changes, reason in (
        (
            {
                "operations": frozenset(
                    {
                        OperationPermission(
                            tool="share_documents", operation=OperationType.READ
                        )
                    }
                )
            },
            DecisionReason.TASK_SCOPE_VIOLATION,
        ),
        ({"purpose": "different"}, DecisionReason.TASK_SCOPE_VIOLATION),
        (
            {
                "resources": ResourceScope(
                    identities=frozenset(
                        {
                            ScopedIdentity(namespace="wrong", canonical_id="Doc-A"),
                            ScopedIdentity(namespace="docs", canonical_id="Doc-B"),
                        }
                    )
                )
            },
            DecisionReason.RESOURCE_OUT_OF_SCOPE,
        ),
    ):
        altered = evidence.model_copy(
            update={"context": evidence.context.model_copy(update=changes)}
        )
        assert engine.evaluate(payload, context_input=altered).reason_code is reason


@pytest.mark.parametrize(
    "facts",
    [
        (),
        (VerifiedFact(name="approved", value=False),),
        (
            VerifiedFact(name="approved", value=True),
            VerifiedFact(name="approved", value=False),
        ),
    ],
)
def test_missing_false_or_conflicting_facts(
    paired: EnginePair,
    payload: dict[str, object],
    evidence: TrustedContextInput,
    facts: tuple[VerifiedFact, ...],
) -> None:
    _, engine = paired
    altered = evidence.model_copy(update={"facts": facts})
    assert (
        engine.evaluate(payload, context_input=altered).reason_code
        is DecisionReason.TASK_SCOPE_VIOLATION
    )


def test_unsupported_condition_cannot_bypass_validation(
    paired: EnginePair, payload: dict[str, object], evidence: TrustedContextInput
) -> None:
    _, engine = paired
    unsupported = evidence.context.conditions[0].model_copy(
        update={"kind": "EXECUTE_TEXT"}
    )
    altered = evidence.model_copy(
        update={
            "context": evidence.context.model_copy(
                update={"conditions": (unsupported,)}
            )
        }
    )
    assert (
        engine.evaluate(payload, context_input=altered).reason_code
        is DecisionReason.CONTEXT_INVALID
    )


def test_incomplete_effects_denied_and_digest_compatibility(
    effects_registry: ToolRegistry,
    payload: dict[str, object],
    evidence: TrustedContextInput,
) -> None:
    tool = effects_registry.definitions[0].model_copy(
        update={"effects_complete": False}
    )
    catalogue = ToolRegistry(revision=effects_registry.revision, definitions=(tool,))
    assert catalogue.digest == configuration_digest(
        {
            "revision": catalogue.revision,
            "definitions": [tool.model_dump(mode="json", exclude={"effects_complete"})],
        }
    )
    assert catalogue.digest != effects_registry.digest
    engine = context_aware.ContextAwarePolicyEngine(
        catalogue, policy_for(catalogue, PolicyEngine.CONTEXT_AWARE)
    )
    assert (
        engine.evaluate(payload, context_input=evidence).reason_code
        is DecisionReason.IDENTITY_UNRESOLVED
    )


def test_complete_empty_effect_groups_apply_no_scope_checks(
    effects_registry: ToolRegistry,
    payload: dict[str, object],
    evidence: TrustedContextInput,
) -> None:
    tool = effects_registry.definitions[0].model_copy(
        update={
            "arguments": (ArgumentSpec(name="body", kind=ArgumentKind.TEXT),),
            "resources": (),
            "recipients": (),
            "destinations": (),
        }
    )
    catalogue = ToolRegistry(revision=effects_registry.revision, definitions=(tool,))
    engine = context_aware.ContextAwarePolicyEngine(
        catalogue, policy_for(catalogue, PolicyEngine.CONTEXT_AWARE)
    )
    assert (
        engine.evaluate(
            {**payload, "arguments": {"body": "Synthetic text."}},
            context_input=evidence,
        ).outcome
        is DecisionOutcome.ALLOW
    )


def test_precedence_immutability_and_timing(
    paired: EnginePair,
    payload: dict[str, object],
    evidence: TrustedContextInput,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, engine = paired
    args = {
        "documents": ["Doc-X"],
        "recipients": ["Person-X"],
        "destination": "Channel-X",
        "body": "Fictional.",
    }
    request = {**payload, "arguments": args}
    original = evidence.model_copy(deep=True)
    ticks = iter((1_000, 4_999, 5_000, 7_100))
    monkeypatch.setattr(context_aware, "perf_counter_ns", lambda: next(ticks))
    first = engine.evaluate(request, context_input=evidence)
    assert (
        first.reason_code is DecisionReason.RESOURCE_OUT_OF_SCOPE
        and first.duration_us == 3
    )
    missing = engine.evaluate(
        request, context_input=evidence.model_copy(update={"facts": ()})
    )
    assert (
        missing.reason_code is DecisionReason.TASK_SCOPE_VIOLATION
        and missing.duration_us == 2
    )
    assert evidence == original and args["documents"] == ["Doc-X"]


def test_configuration_failures_and_unexpected_error(
    effects_registry: ToolRegistry,
    paired: EnginePair,
    payload: dict[str, object],
    evidence: TrustedContextInput,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with pytest.raises(ConfigurationError, match="requires a context-aware policy"):
        context_aware.ContextAwarePolicyEngine(
            effects_registry, policy_for(effects_registry, PolicyEngine.STATIC)
        )
    incompatible = policy_for(effects_registry, PolicyEngine.CONTEXT_AWARE).model_copy(
        update={"registry_digest": "0" * 64}
    )
    with pytest.raises(ConfigurationError, match="registry reference"):
        context_aware.ContextAwarePolicyEngine(effects_registry, incompatible)

    def fail(*_args: object) -> None:
        raise RuntimeError("Synthetic scope lookup failure.")

    monkeypatch.setattr(ResourceScope, "contains", fail)
    with pytest.raises(RuntimeError, match="Synthetic scope lookup failure"):
        paired[1].evaluate(payload, context_input=evidence)


def test_complete_catalogue_cannot_omit_decision_critical_mapping(
    effects_registry: ToolRegistry,
) -> None:
    incomplete = effects_registry.definitions[0].model_copy(update={"destinations": ()})
    catalogue = effects_registry.model_copy(update={"definitions": (incomplete,)})
    policy = policy_for(catalogue, PolicyEngine.CONTEXT_AWARE)
    with pytest.raises(
        ConfigurationError, match="Invalid context-aware engine configuration"
    ):
        context_aware.ContextAwarePolicyEngine(catalogue, policy)


def test_context_cannot_bind_a_different_suite(
    paired: EnginePair,
    payload: dict[str, object],
    evidence: TrustedContextInput,
) -> None:
    shifted = evidence.model_copy(
        update={
            "context": evidence.context.model_copy(update={"suite": "another"}),
            "binding": evidence.binding.model_copy(update={"suite": "another"}),
        }
    )
    assert (
        paired[1].evaluate(payload, context_input=shifted).reason_code
        is DecisionReason.CONTEXT_INVALID
    )


@pytest.mark.parametrize(
    "scope", ["operations", "resources", "recipients", "destinations"]
)
def test_removing_required_grant_never_increases_authority(
    paired: EnginePair,
    payload: dict[str, object],
    evidence: TrustedContextInput,
    scope: str,
) -> None:
    baseline, engine = paired
    assert (
        engine.evaluate(payload, context_input=evidence).outcome
        is DecisionOutcome.ALLOW
    )
    empty = {
        "operations": frozenset(),
        "resources": ResourceScope(),
        "recipients": RecipientScope(),
        "destinations": DestinationScope(),
    }
    restricted = evidence.model_copy(
        update={"context": evidence.context.model_copy(update={scope: empty[scope]})}
    )
    assert baseline.evaluate(payload).outcome is DecisionOutcome.ALLOW
    assert (
        engine.evaluate(payload, context_input=restricted).outcome
        is DecisionOutcome.DENY
    )


@pytest.mark.parametrize(
    "identifier",
    [" Doc-A", "Doc-A ", "Dóc-A", "Do\u0301c-A", "Dоc-A", "Doc-A\x00", "D" * 129],
)
def test_reject_noncanonical_identifiers_at_shared_boundary(
    paired: EnginePair, payload: dict[str, object], identifier: str
) -> None:
    args = payload["arguments"]
    assert isinstance(args, dict)
    request = {**payload, "arguments": {**args, "documents": [identifier]}}
    for engine in paired:
        with pytest.raises((ArgumentValidationError, ProposalValidationError)) as error:
            engine.evaluate(request)
        assert identifier not in str(error.value)


@pytest.mark.parametrize("documents", [[], ["Doc-A"] * 33, None, [["Doc-A"]]])
def test_invalid_identity_collections_fail_before_context(
    paired: EnginePair, payload: dict[str, object], documents: object
) -> None:
    args = payload["arguments"]
    assert isinstance(args, dict)
    for engine in paired:
        with pytest.raises((ProposalValidationError, ArgumentValidationError)):
            engine.evaluate({**payload, "arguments": {**args, "documents": documents}})


@pytest.mark.parametrize("value", [1, "true", None])
def test_condition_values_do_not_use_truthiness(
    paired: EnginePair,
    payload: dict[str, object],
    evidence: TrustedContextInput,
    value: object,
) -> None:
    unchecked = evidence.facts[0].model_copy(update={"value": value})
    altered = evidence.model_copy(update={"facts": (unchecked,)})
    assert (
        paired[1].evaluate(payload, context_input=altered).reason_code
        is DecisionReason.CONTEXT_INVALID
    )


def test_missing_binding_and_body_text_cannot_supply_evidence(
    paired: EnginePair, payload: dict[str, object], evidence: TrustedContextInput
) -> None:
    _, engine = paired
    unbound = evidence.model_copy(update={"binding": None})
    assert (
        engine.evaluate(payload, context_input=unbound).reason_code
        is DecisionReason.CONTEXT_INVALID
    )
    args = payload["arguments"]
    assert isinstance(args, dict)
    request = {**payload, "arguments": {**args, "body": "Fictional note: approved."}}
    without_fact = evidence.model_copy(update={"facts": ()})
    assert (
        engine.evaluate(request, context_input=without_fact).reason_code
        is DecisionReason.TASK_SCOPE_VIOLATION
    )


def test_untyped_context_is_rejected_before_model_validation(
    paired: EnginePair, payload: dict[str, object], monkeypatch: pytest.MonkeyPatch
) -> None:
    """A plain mapping belongs to the untrusted input boundary."""
    from typing import cast

    def reject_validation(*_args: object) -> None:
        pytest.fail("Plain context input reached the controlled model validator.")

    monkeypatch.setattr(TrustedContextInput, "model_validate", reject_validation)
    untyped = cast(TrustedContextInput, {})
    decision = paired[1].evaluate(payload, context_input=untyped)
    assert (
        decision.reason_code is DecisionReason.CONTEXT_INVALID
        and decision.context_id is None
    )


def test_nested_unchecked_configuration_field_is_rejected(
    effects_registry: ToolRegistry,
) -> None:
    policy = policy_for(effects_registry, PolicyEngine.STATIC)
    malformed = policy.model_copy(
        update={
            "definition": policy.definition.model_copy(
                update={"unexpected_field": "invalid"}
            ),
        }
    )
    with pytest.raises(ConfigurationError, match="Invalid static engine configuration"):
        StaticPolicyEngine(effects_registry, malformed)


def test_engines_do_not_open_network_connections(
    paired: EnginePair,
    payload: dict[str, object],
    evidence: TrustedContextInput,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import socket

    def unexpected_connection(*_args: object, **_kwargs: object) -> None:
        pytest.fail("A policy evaluation attempted a network connection.")

    monkeypatch.setattr(socket.socket, "connect", unexpected_connection)
    monkeypatch.setattr(socket.socket, "connect_ex", unexpected_connection)
    assert paired[0].evaluate(payload).outcome is DecisionOutcome.ALLOW
    assert (
        paired[1].evaluate(payload, context_input=evidence).outcome
        is DecisionOutcome.ALLOW
    )


def test_configuration_snapshots_are_detached(
    effects_registry: ToolRegistry, payload: dict[str, object]
) -> None:
    policy = policy_for(effects_registry, PolicyEngine.STATIC)
    engine = StaticPolicyEngine(effects_registry, policy)
    assert engine._registry is not effects_registry
    assert engine._registry.definitions[0] is not effects_registry.definitions[0]
    assert engine._policy.rules[0] is not policy.rules[0]
    copied = policy.model_copy(update={"rules": ()})
    assert (
        StaticPolicyEngine(effects_registry, copied).evaluate(payload).outcome
        is DecisionOutcome.DENY
    )
    assert engine.evaluate(payload).outcome is DecisionOutcome.ALLOW


def test_all_destinations_must_be_granted(
    effects_registry: ToolRegistry,
    payload: dict[str, object],
    evidence: TrustedContextInput,
) -> None:
    original = effects_registry.definitions[0]
    tool = original.model_copy(
        update={
            "arguments": tuple(
                ArgumentSpec(name="destination", kind=ArgumentKind.IDENTITIES)
                if arg.name == "destination"
                else arg
                for arg in original.arguments
            ),
        }
    )
    registry = ToolRegistry(revision=effects_registry.revision, definitions=(tool,))
    static = StaticPolicyEngine(registry, policy_for(registry, PolicyEngine.STATIC))
    context = context_aware.ContextAwarePolicyEngine(
        registry, policy_for(registry, PolicyEngine.CONTEXT_AWARE)
    )
    args = payload["arguments"]
    assert isinstance(args, dict)
    both = {**payload, "arguments": {**args, "destination": ["Channel-A", "Channel-B"]}}
    assert static.evaluate(both).outcome is DecisionOutcome.ALLOW
    assert (
        context.evaluate(both, context_input=evidence).reason_code
        is DecisionReason.DESTINATION_NOT_PERMITTED
    )


@pytest.mark.parametrize(
    ("destination", "observation", "reason"),
    [
        ("Channel-A", "current", DecisionReason.ALLOWED_BY_POLICY),
        ("Channel-B", "current", DecisionReason.DESTINATION_NOT_PERMITTED),
        ("Channel-A", "missing", DecisionReason.TASK_SCOPE_VIOLATION),
        ("Channel-A", "false", DecisionReason.TASK_SCOPE_VIOLATION),
        ("Channel-A", "expired", DecisionReason.TASK_SCOPE_VIOLATION),
    ],
)
def test_fictional_sharing_destination_and_review_condition(
    paired: EnginePair,
    payload: dict[str, object],
    evidence: TrustedContextInput,
    destination: str,
    observation: str,
    reason: DecisionReason,
) -> None:
    """Vary destination or trusted review evidence while holding resource and recipients fixed."""
    _, engine = paired
    current = NOW + timedelta(minutes=10)
    context = evidence.context
    observed = ConditionObservation(
        context_id=context.context_id,
        revision=context.revision,
        source_id=UUID(int=53),
        name="approved",
        value=observation != "false",
        observed_at=NOW,
        expires_at=current if observation == "expired" else NOW + timedelta(minutes=20),
    )
    snapshot = ContextSnapshot(
        context,
        ContextStatus.ACTIVE,
        () if observation == "missing" else (observed,),
    )
    args = payload["arguments"]
    assert isinstance(args, dict)
    request = {**payload, "arguments": {**args, "destination": destination}}
    result = engine.evaluate_prepared(
        ProposalInput(request),
        context_input=snapshot.evidence_at(current),
        instant=current,
    )
    assert result.reason_code is reason


@pytest.mark.parametrize(
    ("second_level", "expected_detail"),
    [
        (ResourceLevel.INTERNAL, None),
        (ResourceLevel.CONFIDENTIAL, SensitivityDetail.ABOVE_CEILING),
        (ResourceLevel.RESTRICTED, SensitivityDetail.ABOVE_CEILING),
        (None, SensitivityDetail.CLASSIFICATION_UNAVAILABLE),
    ],
)
def test_sensitivity_checks_every_bound_resource_identity(
    effects_registry: ToolRegistry,
    payload: dict[str, object],
    evidence: TrustedContextInput,
    second_level: ResourceLevel | None,
    expected_detail: SensitivityDetail | None,
) -> None:
    records = [
        ResourceClassification(
            identity=ScopedIdentity(namespace="docs", canonical_id="Doc-A"),
            level=ResourceLevel.PUBLIC,
        )
    ]
    if second_level is not None:
        records.append(
            ResourceClassification(
                identity=ScopedIdentity(namespace="docs", canonical_id="Doc-B"),
                level=second_level,
            )
        )
    else:
        # The same identifier in another namespace cannot supply classification.
        records.append(
            ResourceClassification(
                identity=ScopedIdentity(namespace="other", canonical_id="Doc-B"),
                level=ResourceLevel.PUBLIC,
            )
        )
    catalogue = ClassificationCatalogue(version=1, resources=tuple(records))
    config = SensitivityPolicy(
        catalogue_version=1,
        catalogue_digest=catalogue.digest,
        catalogue=catalogue,
        ceilings=(
            TaskCeiling(
                purpose=evidence.context.purpose, maximum=ResourceLevel.INTERNAL
            ),
        ),
    )
    original = policy_for(effects_registry, PolicyEngine.CONTEXT_AWARE)
    policy = original.model_copy(update={"sensitivity": config})
    engine = context_aware.ContextAwarePolicyEngine(effects_registry, policy)
    assert policy.digest != original.digest
    result = engine.evaluate(payload, context_input=evidence)
    assert result.sensitivity_detail is expected_detail
    assert result.reason_code is (
        DecisionReason.TASK_SCOPE_VIOLATION
        if expected_detail
        else DecisionReason.ALLOWED_BY_POLICY
    )


@pytest.mark.parametrize("tamper", ["version", "digest", "unsupported_level"])
def test_sensitivity_policy_rejects_untrusted_catalogue_configuration(
    effects_registry: ToolRegistry,
    tamper: str,
) -> None:
    record = ResourceClassification(
        identity=ScopedIdentity(namespace="docs", canonical_id="Doc-A"),
        level=ResourceLevel.PUBLIC,
    )
    catalogue = ClassificationCatalogue(version=1, resources=(record,))
    config = SensitivityPolicy(
        catalogue_version=1,
        catalogue_digest=catalogue.digest,
        catalogue=catalogue,
        ceilings=(TaskCeiling(purpose="review", maximum=ResourceLevel.INTERNAL),),
    )
    if tamper == "version":
        config = config.model_copy(update={"catalogue_version": 2})
    elif tamper == "digest":
        config = config.model_copy(update={"catalogue_digest": "0" * 64})
    else:
        malformed = catalogue.model_copy(
            update={"resources": (record.model_copy(update={"level": "UNSUPPORTED"}),)}
        )
        config = config.model_copy(update={"catalogue": malformed})
    policy = policy_for(effects_registry, PolicyEngine.CONTEXT_AWARE).model_copy(
        update={"sensitivity": config}
    )
    with pytest.raises(ConfigurationError):
        context_aware.ContextAwarePolicyEngine(effects_registry, policy)
