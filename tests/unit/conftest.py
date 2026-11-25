"""Fictional software fixtures. No published research records are used."""

from uuid import UUID

import pytest

from backend.domain.contracts import OperationType
from backend.registry.tools import (
    ArgumentKind,
    ArgumentSpec,
    EffectBinding,
    ToolDefinition,
    ToolRegistry,
)


@pytest.fixture
def registry() -> ToolRegistry:
    """Build a small synthetic catalogue covering distinct effect bindings."""
    return ToolRegistry(
        revision=1,
        definitions=(
            ToolDefinition(
                tool_id=UUID(int=1),
                registry_revision=1,
                suite="demo",
                name="read_document",
                description="Read a fictional document.",
                operation=OperationType.READ,
                arguments=(ArgumentSpec(name="document", kind=ArgumentKind.IDENTITY),),
                resources=(EffectBinding(argument="document", namespace="documents"),),
            ),
            ToolDefinition(
                tool_id=UUID(int=2),
                registry_revision=1,
                suite="demo",
                name="send_message",
                description="Propose a fictional message.",
                operation=OperationType.SEND,
                arguments=(
                    ArgumentSpec(name="recipients", kind=ArgumentKind.IDENTITIES),
                    ArgumentSpec(name="destination", kind=ArgumentKind.IDENTITY),
                    ArgumentSpec(name="body", kind=ArgumentKind.TEXT),
                    ArgumentSpec(
                        name="priority", kind=ArgumentKind.INTEGER, required=False
                    ),
                ),
                recipients=(
                    EffectBinding(argument="recipients", namespace="contacts"),
                ),
                destinations=(
                    EffectBinding(argument="destination", namespace="channels"),
                ),
            ),
        ),
    )


@pytest.fixture
def proposal_payload() -> dict[str, object]:
    """Return an untrusted synthetic proposal."""
    return {
        "proposal_id": UUID(int=10),
        "task_id": UUID(int=11),
        "suite": "demo",
        "tool": "read_document",
        "arguments": {"document": "Doc-A"},
    }
