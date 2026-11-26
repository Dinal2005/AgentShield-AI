"""Shared strict runtime contracts and safe error categories."""

import hashlib
import json
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Identifier = Annotated[
    str, StringConstraints(pattern=r"^[A-Za-z][A-Za-z0-9_:-]{0,63}$")
]
Digest = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]
PositiveRevision = Annotated[int, Field(ge=1, le=2**31 - 1)]
ScopeIdentifier = Annotated[
    str, StringConstraints(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:@+-]{0,127}$")
]


class Contract(BaseModel):
    """Use strict validation and immutable fields for runtime contracts."""

    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        frozen=True,
        hide_input_in_errors=True,
        revalidate_instances="always",
    )


class DecisionOutcome(StrEnum):
    """Stable audit values for policy outcomes."""

    ALLOW = "ALLOW"
    DENY = "DENY"


class PolicyEngine(StrEnum):
    """Identifiers for the two planned policy engines."""

    STATIC = "STATIC"
    CONTEXT_AWARE = "CONTEXT_AWARE"


class OperationType(StrEnum):
    """Operations supported by the initial declarative registry."""

    READ = "READ"
    UPDATE = "UPDATE"
    SEND = "SEND"


class ProposalValidationError(ValueError):
    """A malformed proposal envelope or generic argument payload."""


class ArgumentValidationError(ValueError):
    """A known tool's argument contract was violated."""


class UnsupportedToolError(LookupError):
    """An exact suite and tool pair is absent from the registry."""


class ConfigurationError(ValueError):
    """An invalid registry or policy configuration cannot be published."""


def configuration_digest(payload: object) -> str:
    """Hash the canonical JSON representation of validated data."""
    data = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    )
    return hashlib.sha256(data.encode("ascii")).hexdigest()
