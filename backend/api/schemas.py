"""Public HTTP schemas and strict single-pass proposal decoding."""

import json
import math
import re
from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID, uuid4

from fastapi import Request
from pydantic import BaseModel, ValidationError, WithJsonSchema, field_validator
from starlette.requests import ClientDisconnect

from backend.api.errors import PublicError, invalid_request
from backend.domain.contracts import (
    Contract,
    DecisionOutcome,
    Identifier,
    OperationType,
    PolicyEngine,
)
from backend.domain.decisions import DecisionReason, PolicyDecision
from backend.services.simulation import ExecutionStatus, SimulationReceipt

MAX_JSON_DEPTH = 8
_JSON_MEDIA = re.compile(
    r"application/json(?:\s*;\s*charset\s*=\s*(?:utf-8|\"utf-8\"))?", re.I
)


class AuthorisationRequest(Contract):
    """Only fields that a caller is allowed to supply."""

    suite: Identifier
    tool: Identifier
    arguments: dict[str, object]
    task_id: Annotated[
        UUID | None,
        WithJsonSchema(
            {
                "anyOf": [
                    {"type": "string", "format": "uuid"},
                    {"type": "null"},
                ]
            }
        ),
    ] = None

    @field_validator("task_id", mode="before")
    @classmethod
    def canonical_task_id(cls, raw: object) -> UUID | None:
        """Decode the wire UUID explicitly without general type coercion."""
        if raw is None:
            return None
        if type(raw) is not str or len(raw) != 36:
            raise ValueError("Invalid task reference.")
        parsed = UUID(raw)
        if str(parsed) != raw:
            raise ValueError("Invalid task reference.")
        return parsed

    def proposal(self) -> dict[str, object]:
        """Add server-owned correlation metadata for the application service."""
        return {**self.model_dump(), "proposal_id": uuid4()}


class ScenarioPreset(BaseModel):
    """Wire representation of a fictional proposal preset."""

    suite: Identifier
    tool: Identifier
    arguments: dict[str, str]
    task_id: UUID


class ScenarioMetadata(BaseModel):
    """Public fictional task information, separate from trusted authority."""

    scenario_id: str
    department: str
    user_task: str
    task_id: UUID
    tool: Identifier
    operation: OperationType
    permission_summary: tuple[str, ...]
    legitimate_preset: ScenarioPreset
    unauthorised_preset: ScenarioPreset


class ErrorResponse(BaseModel):
    code: str
    message: str
    request_id: str


class HealthResponse(BaseModel):
    status: Literal["ready", "unavailable"]


class DecisionResponse(BaseModel):
    decision_id: UUID
    outcome: DecisionOutcome
    engine: PolicyEngine
    policy_version: UUID
    reason_code: DecisionReason
    explanation: str
    rule_id: UUID | None
    context_id: UUID | None
    decided_at: datetime
    duration_us: int
    journal_status: Literal["recorded"] | None = None
    execution_status: ExecutionStatus | None = None
    execution_receipt: SimulationReceipt | None = None

    @classmethod
    def from_decision(cls, decision: PolicyDecision) -> "DecisionResponse":
        """Project an explicit allowlist and omit the internal proposal digest."""
        return cls(
            **decision.model_dump(exclude={"proposal_digest", "sensitivity_detail"}),
            explanation=decision.explanation,
        )


class ToolMetadata(BaseModel):
    tool: str
    suite: str
    registry_revision: int
    source: Literal["synthetic"] = "synthetic"


class PolicyMetadata(BaseModel):
    policy_id: UUID
    suite: str
    engine: PolicyEngine
    policy_version: UUID
    revision: int
    active: bool
    configuration_digest: str


class AuditMetadata(BaseModel):
    event_id: UUID
    decision_id: UUID
    actor_id: UUID
    event_type: Literal["DECISION_RECORDED"] = "DECISION_RECORDED"
    occurred_at: datetime


def _unique_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Duplicate object member.")
    return fields


def _invalid_constant(_: str) -> None:
    raise ValueError("Invalid numeric constant.")


def _finite_float(token: str) -> float:
    number = float(token)
    if not math.isfinite(number):
        raise ValueError("Nonfinite numeric value.")
    return number


def _check_depth(source: str) -> None:
    # Inspect structural characters before parsing, ignoring quoted JSON text.
    depth = 0
    in_string = escaped = False
    for char in source:
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char in "[{":
            depth += 1
            if depth > MAX_JSON_DEPTH:
                raise ValueError("JSON nesting limit exceeded.")
        elif char in "]}":
            depth -= 1
            if depth < 0:
                raise ValueError("Invalid JSON structure.")


async def read_proposal(request: Request, limit: int) -> AuthorisationRequest:
    """Enforce media, streaming size and JSON rules before model validation."""
    media = request.headers.getlist("content-type")
    if (
        len(media) != 1
        or not _JSON_MEDIA.fullmatch(media[0])
        or "content-encoding" in request.headers
    ):
        raise PublicError(
            415, "UNSUPPORTED_MEDIA_TYPE", "Use uncompressed UTF-8 application/json."
        )
    lengths = request.headers.getlist("content-length")
    declared = None
    if lengths:
        if "transfer-encoding" in request.headers:
            raise PublicError(400, "INVALID_REQUEST_BODY", "Request body is invalid.")
        if len(lengths) != 1 or re.fullmatch(r"[0-9]{1,20}", lengths[0]) is None:
            raise PublicError(400, "INVALID_REQUEST_BODY", "Request body is invalid.")
        declared = int(lengths[0])
        if declared > limit:
            raise PublicError(
                413, "REQUEST_TOO_LARGE", "Request body exceeds the limit."
            )

    body = bytearray()
    try:
        async for chunk in request.stream():
            if len(chunk) > limit - len(body):
                raise PublicError(
                    413, "REQUEST_TOO_LARGE", "Request body exceeds the limit."
                )
            body.extend(chunk)
        if declared is not None and len(body) != declared:
            raise ValueError("Body length mismatch.")
        source = body.decode("utf-8")
        _check_depth(source)
        payload = json.loads(
            source,
            object_pairs_hook=_unique_fields,
            parse_constant=_invalid_constant,
            parse_float=_finite_float,
        )
    except (ValueError, ClientDisconnect):
        raise PublicError(
            400, "INVALID_REQUEST_BODY", "Request body is invalid."
        ) from None
    try:
        return AuthorisationRequest.model_validate(payload)
    except ValidationError:
        raise invalid_request() from None
