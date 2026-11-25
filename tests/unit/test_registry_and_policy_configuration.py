"""Verify synthetic tool schemas and policy publication contracts."""

import json
from uuid import UUID

import pytest
from pydantic import ValidationError

from backend.domain.contracts import (
    ArgumentValidationError,
    ConfigurationError,
    OperationType,
    PolicyEngine,
    UnsupportedToolError,
)
from backend.policies.configuration import PolicyDefinition, PolicyRule, PolicyVersion
from backend.registry.tools import (
    ArgumentKind,
    ArgumentSpec,
    EffectBinding,
    ToolDefinition,
    ToolRegistry,
)


@pytest.mark.parametrize("tool", ["unknown_tool", "READ_DOCUMENT"])
def test_unknown_tool(
    registry: ToolRegistry, proposal_payload: dict[str, object], tool: str
) -> None:
    with pytest.raises(UnsupportedToolError):
        registry.prepare({**proposal_payload, "tool": tool})


@pytest.mark.parametrize(
    "args",
    [
        {},
        {"document": "Doc-A", "extra": 2},
        {"document": "Doc-*"},
        {"document": None},
        {"document": ["Doc-A"]},
    ],
)
def test_reject_invalid_known_tool_args(
    registry: ToolRegistry, proposal_payload: dict[str, object], args: object
) -> None:
    with pytest.raises(ArgumentValidationError):
        registry.prepare({**proposal_payload, "arguments": args})


def test_multi_recipient_contract(
    registry: ToolRegistry, proposal_payload: dict[str, object]
) -> None:
    args = {
        "recipients": ["Recipient-A", "Recipient-B"],
        "destination": "Channel-A",
        "body": "Synthetic only.",
        "priority": 2,
    }
    payload = {**proposal_payload, "tool": "send_message", "arguments": args}
    assert registry.prepare(payload).operation is OperationType.SEND
    for field, value in [
        ("recipients", []),
        ("recipients", ["Recipient-A", "*"]),
        ("priority", True),
        ("body", 2),
    ]:
        with pytest.raises(ArgumentValidationError):
            registry.prepare({**payload, "arguments": {**args, field: value}})


def test_number_and_boolean_schema() -> None:
    number = ArgumentSpec(name="number", kind=ArgumentKind.NUMBER)
    boolean = ArgumentSpec(name="flag", kind=ArgumentKind.BOOLEAN)
    assert number.accepts(7) and number.accepts(1.5) and not number.accepts(True)
    assert boolean.accepts(False) and not boolean.accepts(1)


def test_catalogue_rejects_duplicates_and_revision_mismatch(
    registry: ToolRegistry,
) -> None:
    tool = registry.definitions[0]
    for revision, definitions in [
        (1, ()),
        (1, (tool, tool)),
        (2, (tool,)),
        (1, (tool, tool.model_copy(update={"name": "alternate"}))),
        (1, (tool, tool.model_copy(update={"tool_id": UUID(int=3)}))),
    ]:
        with pytest.raises(ValidationError, match="catalogue"):
            ToolRegistry(revision=revision, definitions=definitions)


@pytest.mark.parametrize(
    "changes",
    [
        {"description": " "},
        {"arguments": (ArgumentSpec(name="bad-name", kind=ArgumentKind.TEXT),)},
        {"arguments": (ArgumentSpec(name="document", kind=ArgumentKind.IDENTITY),) * 2},
        {"resources": (EffectBinding(argument="missing", namespace="docs"),)},
        {"resources": (EffectBinding(argument="document", namespace="docs"),) * 2},
        {
            "arguments": (
                ArgumentSpec(
                    name="document", kind=ArgumentKind.IDENTITY, required=False
                ),
            )
        },
    ],
)
def test_reject_invalid_schemas(
    registry: ToolRegistry, changes: dict[str, object]
) -> None:
    data = {**registry.definitions[0].model_dump(), **changes}
    with pytest.raises(ValidationError):
        ToolDefinition.model_validate(data)


def test_registry_json_integrity_and_order(registry: ToolRegistry) -> None:
    loaded = ToolRegistry.from_json(registry.model_dump_json())
    assert loaded == registry
    assert (
        ToolRegistry(revision=1, definitions=registry.definitions[::-1]).digest
        == registry.digest
    )
    altered = registry.definitions[0].model_copy(
        update={"description": "Revised demo description."}
    )
    assert (
        ToolRegistry(revision=1, definitions=(altered, registry.definitions[1])).digest
        != registry.digest
    )


@pytest.mark.parametrize(
    "payload",
    [
        '{"revision":1,"revision":2}',
        '{"value":Infinity}',
        '{"revision":"1","definitions":[]}',
        '{"definitions":[]}',
        b"\xff",
        "{",
        "[" * 3000,
        "é" * 200_000,
        b"x" * 262_145,
    ],
)
def test_invalid_registry_json(payload: str | bytes) -> None:
    with pytest.raises(ConfigurationError):
        ToolRegistry.from_json(payload)


@pytest.fixture
def snapshot(registry: ToolRegistry) -> PolicyVersion:
    return PolicyVersion(
        version_id=UUID(int=4),
        definition=PolicyDefinition(
            policy_id=UUID(int=5),
            suite="demo",
            engine=PolicyEngine.STATIC,
            name="baseline",
        ),
        revision=1,
        registry_revision=registry.revision,
        registry_digest=registry.digest,
        rules=(
            PolicyRule(
                rule_id=UUID(int=6), tool="read_document", operation=OperationType.READ
            ),
            PolicyRule(
                rule_id=UUID(int=7), tool="send_message", operation=OperationType.SEND
            ),
        ),
    )


def test_policy_integrity_and_determinism(
    snapshot: PolicyVersion, registry: ToolRegistry
) -> None:
    assert PolicyVersion.from_json(snapshot.model_dump_json(), registry) == snapshot
    reverse = snapshot.model_copy(update={"rules": snapshot.rules[::-1]})
    assert (
        PolicyVersion.from_json(reverse.model_dump_json(), registry).digest
        == snapshot.digest
    )
    assert (
        snapshot.model_copy(update={"rules": ()}).validated_against(registry).rules
        == ()
    )
    assert snapshot.model_copy(update={"revision": 2}).digest != snapshot.digest


@pytest.mark.parametrize(
    "changes",
    [
        {"registry_revision": 2},
        {"registry_digest": "0" * 64},
        {
            "rules": [
                {"rule_id": str(UUID(int=6)), "tool": "missing", "operation": "READ"}
            ]
        },
        {
            "rules": [
                {
                    "rule_id": str(UUID(int=6)),
                    "tool": "read_document",
                    "operation": "SEND",
                }
            ]
        },
        {
            "rules": [
                {
                    "rule_id": str(UUID(int=6)),
                    "tool": "read_document",
                    "operation": "ALTER",
                }
            ]
        },
        {"revision": 0},
        {"revision": "1"},
        {"registry_digest": "invalid"},
        {"override": True},
        {"version_id": None},
    ],
)
def test_invalid_policy_publication(
    snapshot: PolicyVersion, registry: ToolRegistry, changes: dict[str, object]
) -> None:
    with pytest.raises(ConfigurationError):
        PolicyVersion.from_json(
            json.dumps({**snapshot.model_dump(mode="json"), **changes}), registry
        )


def test_duplicate_policy_rules(
    snapshot: PolicyVersion, registry: ToolRegistry
) -> None:
    first, second = snapshot.rules
    for duplicate in (
        first,
        first.model_copy(update={"rule_id": UUID(int=8)}),
        second.model_copy(update={"rule_id": first.rule_id}),
    ):
        payload = snapshot.model_dump(mode="json")
        payload["rules"] = [
            first.model_dump(mode="json"),
            duplicate.model_dump(mode="json"),
        ]
        with pytest.raises(ConfigurationError):
            PolicyVersion.from_json(json.dumps(payload), registry)
