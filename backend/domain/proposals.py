"""Bounded proposal input and immutable canonical tool arguments."""

import math
import unicodedata
from dataclasses import dataclass, field
from typing import TypeAlias
from uuid import UUID

from pydantic import ValidationError

from backend.domain.contracts import (
    Contract,
    Identifier,
    OperationType,
    ProposalValidationError,
    configuration_digest,
)

MAX_ARGUMENTS = 24
MAX_LIST_ITEMS = 32
MAX_TEXT_BYTES = 2048
MAX_PROPOSAL_BYTES = 16_384
Argument: TypeAlias = str | int | float | bool | None | tuple[str, ...]


class ProposalEnvelope(Contract):
    """Validate identity fields without granting any authority."""

    proposal_id: UUID
    suite: Identifier
    tool: Identifier
    task_id: UUID | None = None


def _text(value: str) -> str:
    if len(value) > MAX_TEXT_BYTES or any(
        unicodedata.category(char) in {"Cc", "Cs"} and char not in "\t\r\n"
        for char in value
    ):
        raise ProposalValidationError("Invalid argument text.")
    if len(value.encode("utf-8")) > MAX_TEXT_BYTES:
        raise ProposalValidationError("Argument text exceeds the byte limit.")
    return value


def _argument(value: object) -> Argument:
    if type(value) is str:
        return _text(value)
    if value is None or type(value) is bool:
        return value
    if type(value) is int and -(2**63) <= value < 2**63:
        return value
    if type(value) is float and math.isfinite(value):
        return value
    if type(value) is list and len(value) <= MAX_LIST_ITEMS:
        if all(type(item) is str for item in value):
            return tuple(_text(item) for item in value)
    raise ProposalValidationError("Unsupported argument value or limit exceeded.")


@dataclass(frozen=True, slots=True, init=False)
class ProposalInput:
    """Validate untrusted input and copy mutable argument arrays."""

    envelope: ProposalEnvelope
    arguments: tuple[tuple[str, Argument], ...] = field(repr=False)

    def __init__(self, payload: dict[str, object]) -> None:
        """Accept a decoded object with UUID identities supplied by the caller."""
        if type(payload) is not dict or len(payload) > 5:
            raise ProposalValidationError("Invalid proposal envelope.")
        fields = dict(payload)
        arguments = fields.pop("arguments", None)
        if type(arguments) is not dict or len(arguments) > MAX_ARGUMENTS:
            raise ProposalValidationError("Invalid argument object.")
        try:
            envelope = ProposalEnvelope.model_validate(fields)
        except ValidationError:
            raise ProposalValidationError("Invalid proposal envelope.") from None
        entries: list[tuple[str, Argument]] = []
        for key, value in arguments.items():
            if (
                type(key) is not str
                or not 1 <= len(key) <= 64
                or not key.isascii()
                or not key[0].isalpha()
                or not key.replace("_", "").isalnum()
            ):
                raise ProposalValidationError("Invalid argument name.")
            entries.append((key, _argument(value)))

        # Bound cumulative UTF-8 text independently of any HTTP transport limit.
        text_bytes = sum(
            len(text.encode("utf-8"))
            for _, value in entries
            for text in (value if isinstance(value, tuple) else (value,))
            if isinstance(text, str)
        )
        if text_bytes > MAX_PROPOSAL_BYTES:
            raise ProposalValidationError("Proposal text exceeds the byte limit.")
        object.__setattr__(self, "envelope", envelope)
        object.__setattr__(self, "arguments", tuple(sorted(entries)))


@dataclass(frozen=True, slots=True)
class ToolProposal:
    """Canonical proposal assembled by the registry after argument validation."""

    input: ProposalInput = field(repr=False)
    operation: OperationType
    registry_revision: int
    registry_digest: str

    @property
    def digest(self) -> str:
        """Bind canonical arguments to suite, tool, task and registry revision."""
        envelope = self.input.envelope
        return configuration_digest(
            {
                "suite": envelope.suite,
                "tool": envelope.tool,
                "task_id": str(envelope.task_id) if envelope.task_id else None,
                "arguments": dict(self.input.arguments),
                "operation": self.operation.value,
                "registry_revision": self.registry_revision,
                "registry_digest": self.registry_digest,
            }
        )
