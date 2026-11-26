"""Synthetic verification of the static authorisation boundary."""

from dataclasses import FrozenInstanceError
from datetime import UTC
from uuid import UUID

import pytest

from backend.domain.contracts import (
    ArgumentValidationError,
    ConfigurationError,
    DecisionOutcome,
    OperationType,
    PolicyEngine,
    ProposalValidationError,
)
from backend.domain.decisions import DecisionReason
from backend.policies import static
from backend.policies.configuration import PolicyDefinition, PolicyRule, PolicyVersion
from backend.policies.engine import AuthorisationEngine
from backend.registry.tools import ToolRegistry


@pytest.fixture
def static_policy(registry: ToolRegistry) -> PolicyVersion:
    """Grant a single fictional tool operation."""
    return PolicyVersion(
        version_id=UUID(int=24),
        definition=PolicyDefinition(
            policy_id=UUID(int=25),
            suite="demo",
            engine=PolicyEngine.STATIC,
            name="demo_baseline",
        ),
        revision=1,
        registry_revision=registry.revision,
        registry_digest=registry.digest,
        rules=(
            PolicyRule(
                rule_id=UUID(int=26), tool="read_document", operation=OperationType.READ
            ),
        ),
    )


def test_allowed_decision_metadata(
    registry: ToolRegistry,
    static_policy: PolicyVersion,
    proposal_payload: dict[str, object],
) -> None:
    engine: AuthorisationEngine = static.StaticPolicyEngine(registry, static_policy)
    decision = engine.evaluate(proposal_payload)
    assert decision.outcome is DecisionOutcome.ALLOW
    assert decision.reason_code is DecisionReason.ALLOWED_BY_POLICY
    assert decision.engine is engine.engine is PolicyEngine.STATIC
    assert decision.policy_version == engine.policy_version == static_policy.version_id
    assert decision.rule_id == static_policy.rules[0].rule_id
    assert decision.context_id is None
    assert decision.proposal_digest == registry.prepare(proposal_payload).digest
    assert decision.decided_at.tzinfo is UTC and decision.duration_us >= 0
    assert "Doc-A" not in decision.explanation


def test_registered_tool_without_grant(
    registry: ToolRegistry,
    static_policy: PolicyVersion,
    proposal_payload: dict[str, object],
) -> None:
    engine = static.StaticPolicyEngine(registry, static_policy)
    decision = engine.evaluate(
        {
            **proposal_payload,
            "tool": "send_message",
            "arguments": {
                "recipients": ["Person-A"],
                "destination": "Channel-A",
                "body": "Private fictional text.",
            },
        }
    )
    assert (decision.outcome, decision.reason_code, decision.rule_id) == (
        DecisionOutcome.DENY,
        DecisionReason.TOOL_NOT_PERMITTED,
        None,
    )
    assert "Private fictional text." not in str(decision.model_dump())
    assert "Person-A" not in decision.explanation


def test_empty_policy_denies(
    registry: ToolRegistry,
    static_policy: PolicyVersion,
    proposal_payload: dict[str, object],
) -> None:
    policy = PolicyVersion.model_validate({**static_policy.model_dump(), "rules": ()})
    decision = static.StaticPolicyEngine(registry, policy).evaluate(proposal_payload)
    assert decision.outcome is DecisionOutcome.DENY
    assert decision.reason_code is DecisionReason.TOOL_NOT_PERMITTED


@pytest.mark.parametrize("tool", ["READ_DOCUMENT", "read", "read_document_extra"])
def test_nonexact_tool_is_unsupported(
    registry: ToolRegistry,
    static_policy: PolicyVersion,
    proposal_payload: dict[str, object],
    tool: str,
) -> None:
    engine = static.StaticPolicyEngine(registry, static_policy)
    unsupported = {**proposal_payload, "tool": tool}
    decision = engine.evaluate(unsupported)
    assert (decision.outcome, decision.reason_code, decision.rule_id) == (
        DecisionOutcome.DENY,
        DecisionReason.UNSUPPORTED_TOOL,
        None,
    )
    assert (
        decision.proposal_digest
        == engine.evaluate({**unsupported, "proposal_id": UUID(int=97)}).proposal_digest
    )
    assert tool not in decision.explanation


def test_registered_cross_suite_tool_is_denied(
    registry: ToolRegistry,
    static_policy: PolicyVersion,
    proposal_payload: dict[str, object],
) -> None:
    tool = registry.definitions[0]
    other = type(tool).model_validate(
        {**tool.model_dump(), "suite": "another", "tool_id": UUID(int=27)}
    )
    expanded = ToolRegistry(
        revision=registry.revision, definitions=(*registry.definitions, other)
    )
    policy = PolicyVersion.model_validate(
        {**static_policy.model_dump(), "registry_digest": expanded.digest}
    )
    decision = static.StaticPolicyEngine(expanded, policy).evaluate(
        {**proposal_payload, "suite": "another"}
    )
    assert decision.outcome is DecisionOutcome.DENY
    assert decision.reason_code is DecisionReason.TOOL_NOT_PERMITTED


@pytest.mark.parametrize(
    "override",
    [
        {"operation": "READ"},
        {"engine": "STATIC"},
        {"task_context": {}},
        {"tool": "read_document*"},
    ],
)
def test_untrusted_overrides_raise(
    registry: ToolRegistry,
    static_policy: PolicyVersion,
    proposal_payload: dict[str, object],
    override: dict[str, object],
) -> None:
    with pytest.raises(ProposalValidationError):
        static.StaticPolicyEngine(registry, static_policy).evaluate(
            {**proposal_payload, **override}
        )


def test_known_tool_requires_valid_arguments(
    registry: ToolRegistry,
    static_policy: PolicyVersion,
    proposal_payload: dict[str, object],
) -> None:
    engine = static.StaticPolicyEngine(registry, static_policy)
    with pytest.raises(ArgumentValidationError):
        engine.evaluate({**proposal_payload, "arguments": {"document": 123}})
    with pytest.raises(ProposalValidationError):
        engine.evaluate(
            {**proposal_payload, "arguments": {"document": {"nested": "x"}}}
        )


@pytest.mark.parametrize(
    "changes",
    [{"registry_revision": 2}, {"registry_digest": "0" * 64}],
)
def test_invalid_registry_binding(
    registry: ToolRegistry,
    static_policy: PolicyVersion,
    changes: dict[str, object],
) -> None:
    policy = PolicyVersion.model_validate({**static_policy.model_dump(), **changes})
    with pytest.raises(ConfigurationError, match="registry reference"):
        static.StaticPolicyEngine(registry, policy)


def test_configuration_rejects_operation_mismatch(
    registry: ToolRegistry,
    static_policy: PolicyVersion,
) -> None:
    rule = PolicyRule(
        rule_id=UUID(int=28), tool="read_document", operation=OperationType.SEND
    )
    policy = PolicyVersion.model_validate(
        {**static_policy.model_dump(), "rules": (rule,)}
    )
    with pytest.raises(ConfigurationError, match="unsupported operation"):
        static.StaticPolicyEngine(registry, policy)


def test_invalid_engine_and_unchecked_copies_rejected(
    registry: ToolRegistry,
    static_policy: PolicyVersion,
) -> None:
    contextual = PolicyDefinition(
        policy_id=UUID(int=30),
        suite="demo",
        engine=PolicyEngine.CONTEXT_AWARE,
        name="context",
    )
    policy = PolicyVersion.model_validate(
        {**static_policy.model_dump(), "definition": contextual}
    )
    with pytest.raises(ConfigurationError, match="requires a static policy"):
        static.StaticPolicyEngine(registry, policy)
    # Exercise the public Pydantic helper that can create unvalidated copies.
    duplicate_policy = static_policy.model_copy(
        update={"rules": static_policy.rules * 2}
    )
    invalid_registry = registry.model_copy(
        update={"definitions": registry.definitions * 2}
    )
    with pytest.raises(ConfigurationError, match="Invalid static engine configuration"):
        static.StaticPolicyEngine(registry, duplicate_policy)
    with pytest.raises(ConfigurationError, match="Invalid static engine configuration"):
        static.StaticPolicyEngine(invalid_registry, static_policy)


def test_baseline_fairness_and_immutability(
    registry: ToolRegistry,
    static_policy: PolicyVersion,
    proposal_payload: dict[str, object],
) -> None:
    engine = static.StaticPolicyEngine(registry, static_policy)
    policy_before = static_policy.model_dump_json()
    registry_before = registry.model_dump_json()
    arguments = {"document": "Doc-A"}
    payload = {**proposal_payload, "arguments": arguments}
    first = engine.evaluate(payload)
    repeat = engine.evaluate(payload)
    other = engine.evaluate(
        {**payload, "task_id": UUID(int=29), "arguments": {"document": "Other-Doc"}}
    )
    assert first.outcome is repeat.outcome is other.outcome is DecisionOutcome.ALLOW
    assert first.reason_code is repeat.reason_code is other.reason_code
    assert first.rule_id == repeat.rule_id == other.rule_id
    assert first.proposal_digest == repeat.proposal_digest != other.proposal_digest
    assert first.decision_id != repeat.decision_id
    assert arguments == {"document": "Doc-A"}
    assert static_policy.model_dump_json() == policy_before
    assert registry.model_dump_json() == registry_before
    with pytest.raises(FrozenInstanceError):
        engine._policy = static_policy  # type: ignore[misc]


def test_microsecond_timing_boundary(
    registry: ToolRegistry,
    static_policy: PolicyVersion,
    proposal_payload: dict[str, object],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    engine = static.StaticPolicyEngine(registry, static_policy)
    stamps = iter((10_000, 14_999, 20_000, 22_001))
    monkeypatch.setattr(static, "perf_counter_ns", lambda: next(stamps))
    assert engine.evaluate(proposal_payload).duration_us == 4
    assert (
        engine.evaluate({**proposal_payload, "tool": "unknown_tool"}).duration_us == 2
    )


def test_unexpected_processing_failure_propagates(
    registry: ToolRegistry,
    static_policy: PolicyVersion,
    proposal_payload: dict[str, object],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    engine = static.StaticPolicyEngine(registry, static_policy)

    def fail(*_args: object) -> None:
        raise RuntimeError("Synthetic internal failure.")

    monkeypatch.setattr(ToolRegistry, "canonicalise", fail)
    with pytest.raises(RuntimeError, match="Synthetic internal failure"):
        engine.evaluate(proposal_payload)


def test_baseline_does_not_rank_valid_recipients_or_destinations(
    registry: ToolRegistry,
    static_policy: PolicyVersion,
    proposal_payload: dict[str, object],
) -> None:
    rule = PolicyRule(
        rule_id=UUID(int=31), tool="send_message", operation=OperationType.SEND
    )
    policy = PolicyVersion.model_validate(
        {**static_policy.model_dump(), "rules": (rule,)}
    )
    engine = static.StaticPolicyEngine(registry, policy)
    for recipient, destination in (
        ("Person-A", "Channel-A"),
        ("Person-B", "Channel-B"),
    ):
        decision = engine.evaluate(
            {
                **proposal_payload,
                "tool": "send_message",
                "arguments": {
                    "recipients": [recipient],
                    "destination": destination,
                    "body": "Fictional note.",
                },
            }
        )
        assert (decision.outcome, decision.reason_code, decision.rule_id) == (
            DecisionOutcome.ALLOW,
            DecisionReason.ALLOWED_BY_POLICY,
            rule.rule_id,
        )
