"""Verify redacted runtime decisions and strict metadata validation."""

from datetime import UTC, datetime, timedelta, timezone
from uuid import UUID

import pytest
from pydantic import ValidationError

from backend.domain.contracts import DecisionOutcome, PolicyEngine
from backend.domain.decisions import DecisionReason, PolicyDecision


@pytest.fixture
def fields() -> dict[str, object]:
    return {
        "decision_id": UUID(int=1),
        "outcome": DecisionOutcome.ALLOW,
        "engine": PolicyEngine.STATIC,
        "policy_version": UUID(int=2),
        "proposal_digest": "0" * 64,
        "reason_code": DecisionReason.ALLOWED_BY_POLICY,
        "decided_at": datetime(2026, 11, 25, 12, tzinfo=timezone(timedelta(hours=2))),
        "duration_us": 0,
    }


def test_utc_and_redacted_explanation(fields: dict[str, object]) -> None:
    decision = PolicyDecision.model_validate(fields)
    assert decision.decided_at == datetime(2026, 11, 25, 10, tzinfo=UTC)
    assert decision.decided_at.tzinfo is UTC
    assert decision.explanation == "The proposal meets the applicable policy rules."
    assert (
        "proposal_digest" in decision.model_dump()
    )  # Internal contract, not API output.


@pytest.mark.parametrize("reason", list(DecisionReason))
def test_all_reasons_have_fixed_explanations(
    fields: dict[str, object], reason: DecisionReason
) -> None:
    outcome = (
        DecisionOutcome.ALLOW
        if reason is DecisionReason.ALLOWED_BY_POLICY
        else DecisionOutcome.DENY
    )
    decision = PolicyDecision.model_validate(
        {
            **fields,
            "engine": PolicyEngine.CONTEXT_AWARE,
            "outcome": outcome,
            "reason_code": reason,
        }
    )
    assert decision.explanation and "synthetic raw text" not in decision.explanation


@pytest.mark.parametrize(
    "changes",
    [
        {"duration_us": -1},
        {"duration_us": True},
        {"duration_us": 1.25},
        {"duration_us": 2**63},
        {"decided_at": datetime(2026, 11, 25)},
        {"decided_at": "2026-11-25T12:00:00"},
        {"outcome": DecisionOutcome.DENY},
        {"engine": "STATIC"},
        {"context_id": UUID(int=7)},
        {"proposal_digest": "bad"},
        {"explanation": "synthetic raw text"},
        {
            "outcome": DecisionOutcome.DENY,
            "reason_code": DecisionReason.CONTEXT_MISSING,
        },
    ],
)
def test_invalid_decisions(
    fields: dict[str, object], changes: dict[str, object]
) -> None:
    with pytest.raises(ValidationError) as error:
        PolicyDecision.model_validate({**fields, **changes})
    assert "synthetic raw text" not in str(error.value)
