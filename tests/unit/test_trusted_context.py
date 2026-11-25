"""Verify reviewed context shape and exact immutable permission scopes."""

from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from pydantic import ValidationError

from backend.domain.context import (
    ConditionKind,
    ContextProvenance,
    DestinationScope,
    OperationPermission,
    RecipientScope,
    ResourceScope,
    ScopedIdentity,
    TaskCondition,
    TrustedTaskContext,
)
from backend.domain.contracts import OperationType

START = datetime(2026, 11, 25, tzinfo=UTC)


@pytest.fixture
def context_fields() -> dict[str, object]:
    """Use opaque fictional identifiers and a fixed validity window."""
    return {
        "context_id": UUID(int=1),
        "revision": 1,
        "task_id": UUID(int=2),
        "principal_id": UUID(int=3),
        "suite": "demo",
        "purpose": "document_review",
        "operations": frozenset(
            {OperationPermission(tool="read_document", operation=OperationType.READ)}
        ),
        "resources": ResourceScope(
            identities=frozenset(
                {ScopedIdentity(namespace="docs", canonical_id="Doc-A")}
            )
        ),
        "recipients": RecipientScope(),
        "destinations": DestinationScope(),
        "conditions": (
            TaskCondition(kind=ConditionKind.VERIFIED_FACT_REQUIRED, fact="reviewed"),
        ),
        "provenance": ContextProvenance(
            evidence_id=UUID(int=4), reviewer_id=UUID(int=5), reviewed_at=START
        ),
        "valid_from": START,
        "expires_at": START + timedelta(hours=1),
    }


def test_immutable_exact_scopes_and_validity(context_fields: dict[str, object]) -> None:
    context = TrustedTaskContext.model_validate(context_fields)
    assert context.resources.contains(
        ScopedIdentity(namespace="docs", canonical_id="Doc-A")
    )
    assert not context.resources.contains(
        ScopedIdentity(namespace="docs", canonical_id="doc-a")
    )
    assert not context.resources.contains(
        ScopedIdentity(namespace="docs", canonical_id="Doc")
    )
    assert not context.resources.contains(
        ScopedIdentity(namespace="other", canonical_id="Doc-A")
    )
    assert not context.recipients.contains(
        ScopedIdentity(namespace="docs", canonical_id="Doc-A")
    )
    assert context.valid_at(START)
    assert not context.valid_at(context.expires_at)
    assert not context.valid_at(START - timedelta(seconds=1))
    with pytest.raises(ValueError, match="timezone"):
        context.valid_at(START.replace(tzinfo=None))
    with pytest.raises(ValidationError, match="frozen"):
        setattr(context.resources, "identities", frozenset())


@pytest.mark.parametrize(
    "field,value",
    [
        ("revision", True),
        ("revision", 0),
        ("revision", "1"),
        ("operations", []),
        ("expires_at", START),
        ("valid_from", START.replace(tzinfo=None)),
        ("purpose", ""),
        ("principal_id", "other"),
        ("conditions", []),
        ("raw_text", "untrusted"),
        (
            "provenance",
            ContextProvenance(
                evidence_id=UUID(int=4),
                reviewer_id=UUID(int=5),
                reviewed_at=START + timedelta(seconds=1),
            ),
        ),
    ],
)
def test_invalid_context_metadata(
    context_fields: dict[str, object], field: str, value: object
) -> None:
    with pytest.raises(ValidationError):
        TrustedTaskContext.model_validate({**context_fields, field: value})


def test_duplicate_conditions_and_wildcard(context_fields: dict[str, object]) -> None:
    condition = TaskCondition(
        kind=ConditionKind.VERIFIED_FACT_REQUIRED, fact="reviewed"
    )
    with pytest.raises(ValidationError, match="Duplicate"):
        TrustedTaskContext.model_validate(
            {**context_fields, "conditions": (condition, condition)}
        )
    for identifier in ("*", "doc-*", "invalid/identity", "a\n", "é"):
        with pytest.raises(ValidationError):
            ScopedIdentity(namespace="docs", canonical_id=identifier)


def test_validity_across_repeated_local_hour(context_fields: dict[str, object]) -> None:
    """Different UTC instants can have the same wall-clock time."""
    from zoneinfo import ZoneInfo

    zone = ZoneInfo("Europe/London")
    first = datetime(2026, 10, 25, 1, 30, tzinfo=zone)
    second = first.replace(fold=1)
    provenance = ContextProvenance(
        evidence_id=UUID(int=4), reviewer_id=UUID(int=5), reviewed_at=first
    )
    context = TrustedTaskContext.model_validate(
        {
            **context_fields,
            "valid_from": first,
            "expires_at": second,
            "provenance": provenance,
        }
    )
    assert context.valid_at(first)
    assert not context.valid_at(second)
    assert context.expires_at - context.valid_from == timedelta(hours=1)
