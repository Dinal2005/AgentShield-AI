"""Verify strict and bounded synthetic proposal input."""

from dataclasses import FrozenInstanceError
from uuid import UUID

import pytest

from backend.domain.contracts import OperationType, ProposalValidationError
from backend.domain.proposals import (
    MAX_LIST_ITEMS,
    MAX_PROPOSAL_BYTES,
    MAX_TEXT_BYTES,
    ProposalInput,
)
from backend.registry.tools import ToolRegistry


@pytest.mark.parametrize(
    "field,value",
    [
        ("proposal_id", "00000000-0000-0000-0000-000000000001"),
        ("task_id", 1),
        ("tool", ""),
        ("tool", "foo*"),
        ("tool", "read\n"),
        ("suite", "a" * 65),
        ("suite", 3),
        ("scope", {}),
        ("operation", "READ"),
        ("arguments", []),
        ("arguments", None),
        ("arguments", {"": 1}),
        ("arguments", {"bad-key": 1}),
    ],
)
def test_reject_invalid_envelopes(
    proposal_payload: dict[str, object], field: str, value: object
) -> None:
    proposal_payload[field] = value
    with pytest.raises(ProposalValidationError):
        ProposalInput(proposal_payload)


@pytest.mark.parametrize("field", ["proposal_id", "suite", "tool", "arguments"])
def test_require_essential_fields(
    proposal_payload: dict[str, object], field: str
) -> None:
    del proposal_payload[field]
    with pytest.raises(ProposalValidationError):
        ProposalInput(proposal_payload)


@pytest.mark.parametrize(
    "value",
    [
        {"nested": 1},
        [["nested"]],
        [1],
        ("a",),
        float("inf"),
        float("nan"),
        2**63,
        -(2**63) - 1,
        "\x00",
        "\ud800",
        "x" * (MAX_TEXT_BYTES + 1),
        "é" * (MAX_TEXT_BYTES // 2 + 1),
        ["r"] * (MAX_LIST_ITEMS + 1),
    ],
)
def test_reject_unsafe_argument_shapes(
    proposal_payload: dict[str, object], value: object
) -> None:
    proposal_payload["arguments"] = {"document": value}
    with pytest.raises(ProposalValidationError):
        ProposalInput(proposal_payload)


def test_input_limits_and_copy(proposal_payload: dict[str, object]) -> None:
    recipients = ["r"] * MAX_LIST_ITEMS
    arguments = {"recipients": recipients, "body": "é" * (MAX_TEXT_BYTES // 2)}
    proposal_payload["arguments"] = arguments
    prepared = ProposalInput(proposal_payload)
    recipients.append("other")
    arguments["body"] = "changed"
    frozen_recipients = dict(prepared.arguments)["recipients"]
    assert (
        isinstance(frozen_recipients, tuple)
        and len(frozen_recipients) == MAX_LIST_ITEMS
    )
    assert "changed" not in repr(prepared)
    proposal_payload["arguments"] = {
        f"k{i}": "x" * MAX_TEXT_BYTES
        for i in range(MAX_PROPOSAL_BYTES // MAX_TEXT_BYTES + 1)
    }
    with pytest.raises(ProposalValidationError, match="byte limit"):
        ProposalInput(proposal_payload)
    proposal_payload["arguments"] = {f"k{i}": 0 for i in range(25)}
    with pytest.raises(ProposalValidationError, match="argument object"):
        ProposalInput(proposal_payload)


def test_canonical_digest_excludes_correlation_id(
    registry: ToolRegistry, proposal_payload: dict[str, object]
) -> None:
    canonical = registry.prepare(proposal_payload)
    assert canonical.operation is OperationType.READ
    assert canonical.registry_digest == registry.digest
    assert "Doc-A" not in repr(canonical)
    assert (
        registry.prepare({**proposal_payload, "proposal_id": UUID(int=42)}).digest
        == canonical.digest
    )
    assert (
        registry.prepare({**proposal_payload, "task_id": UUID(int=42)}).digest
        != canonical.digest
    )
    assert (
        registry.prepare(
            {**proposal_payload, "arguments": {"document": "Doc-B"}}
        ).digest
        != canonical.digest
    )
    with pytest.raises(FrozenInstanceError):
        setattr(canonical, "operation", OperationType.SEND)


def test_finite_numeric_arguments_remain_typed(
    proposal_payload: dict[str, object],
) -> None:
    proposal_payload["arguments"] = {
        "fraction": 0.125,
        "low": -(2**63),
        "high": 2**63 - 1,
    }
    arguments = dict(ProposalInput(proposal_payload).arguments)
    assert type(arguments["fraction"]) is float and arguments["fraction"] == 0.125
    assert type(arguments["low"]) is int and arguments["low"] == -(2**63)
    assert type(arguments["high"]) is int and arguments["high"] == 2**63 - 1
