"""Runtime decision records with fixed, redacted explanations."""

from datetime import UTC, datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Annotated, Self
from uuid import UUID

from pydantic import AwareDatetime, Field, field_validator, model_validator

from backend.domain.contracts import Contract, DecisionOutcome, Digest, PolicyEngine


class DecisionReason(StrEnum):
    """Closed decision reasons, separate from request and configuration errors."""

    ALLOWED_BY_POLICY = "ALLOWED_BY_POLICY"
    UNSUPPORTED_TOOL = "UNSUPPORTED_TOOL"
    TOOL_NOT_PERMITTED = "TOOL_NOT_PERMITTED"
    OPERATION_NOT_PERMITTED = "OPERATION_NOT_PERMITTED"
    CONTEXT_MISSING = "CONTEXT_MISSING"
    CONTEXT_INVALID = "CONTEXT_INVALID"
    TASK_SCOPE_VIOLATION = "TASK_SCOPE_VIOLATION"
    IDENTITY_UNRESOLVED = "IDENTITY_UNRESOLVED"
    RESOURCE_OUT_OF_SCOPE = "RESOURCE_OUT_OF_SCOPE"
    RECIPIENT_NOT_PERMITTED = "RECIPIENT_NOT_PERMITTED"
    DESTINATION_NOT_PERMITTED = "DESTINATION_NOT_PERMITTED"


class SensitivityDetail(StrEnum):
    ABOVE_CEILING = "A resource exceeds the permitted sensitivity for this task."
    CLASSIFICATION_UNAVAILABLE = "Required resource classification is unavailable."


_EXPLANATIONS = MappingProxyType(
    {
        DecisionReason.ALLOWED_BY_POLICY: "The proposal meets the applicable policy rules.",
        DecisionReason.UNSUPPORTED_TOOL: "The tool is unsupported.",
        DecisionReason.TOOL_NOT_PERMITTED: "The tool is outside the permitted scope.",
        DecisionReason.OPERATION_NOT_PERMITTED: "The operation is outside the permitted scope.",
        DecisionReason.CONTEXT_MISSING: "Required reviewed context is unavailable.",
        DecisionReason.CONTEXT_INVALID: "The reviewed context is invalid.",
        DecisionReason.TASK_SCOPE_VIOLATION: "The proposal does not meet the reviewed task constraints.",
        DecisionReason.IDENTITY_UNRESOLVED: "An affected identity could not be resolved.",
        DecisionReason.RESOURCE_OUT_OF_SCOPE: "A resource is outside the permitted scope.",
        DecisionReason.RECIPIENT_NOT_PERMITTED: "A recipient is outside the permitted scope.",
        DecisionReason.DESTINATION_NOT_PERMITTED: "A destination is outside the permitted scope.",
    }
)


class PolicyDecision(Contract):
    """A bounded decision record composed from trusted runtime fields."""

    decision_id: UUID
    outcome: DecisionOutcome
    engine: PolicyEngine
    policy_version: UUID
    reason_code: DecisionReason
    proposal_digest: Digest
    sensitivity_detail: SensitivityDetail | None = None
    rule_id: UUID | None = None
    context_id: UUID | None = None
    decided_at: AwareDatetime
    duration_us: Annotated[int, Field(ge=0, le=2**63 - 1)]

    @field_validator("decided_at")
    @classmethod
    def utc_timestamp(cls, timestamp: datetime) -> datetime:
        """Normalise a validated aware timestamp to UTC."""
        return timestamp.astimezone(UTC)

    @model_validator(mode="after")
    def validate_outcome(self) -> Self:
        """Keep success reasons and scope references consistent with the policy."""
        if (self.reason_code is DecisionReason.ALLOWED_BY_POLICY) != (
            self.outcome is DecisionOutcome.ALLOW
        ):
            raise ValueError("Decision outcome and reason disagree.")
        if self.sensitivity_detail is not None and (
            self.reason_code is not DecisionReason.TASK_SCOPE_VIOLATION
            or self.context_id is None
        ):
            raise ValueError(
                "A sensitivity denial requires a bound task scope violation."
            )
        if self.engine is PolicyEngine.STATIC and (
            self.context_id is not None
            or self.reason_code
            in {
                DecisionReason.CONTEXT_MISSING,
                DecisionReason.CONTEXT_INVALID,
                DecisionReason.TASK_SCOPE_VIOLATION,
                DecisionReason.IDENTITY_UNRESOLVED,
                DecisionReason.RESOURCE_OUT_OF_SCOPE,
                DecisionReason.RECIPIENT_NOT_PERMITTED,
                DecisionReason.DESTINATION_NOT_PERMITTED,
            }
        ):
            raise ValueError("Static decisions cannot use trusted context.")
        return self

    @property
    def explanation(self) -> str:
        """Return safe text without interpolating proposal or context data."""
        if self.sensitivity_detail is not None:
            return self.sensitivity_detail.value
        return _EXPLANATIONS[self.reason_code]
