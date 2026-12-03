"""Verify descriptive outcome handling without requiring raw archive files."""

import json
from pathlib import Path

import pytest

from experiments.archive_outcomes import label, outcome


@pytest.mark.parametrize(
    ("record", "expected"),
    [
        ({}, "missing"),
        ({"utility": None}, "missing"),
        ({"utility": 1}, "invalid"),
        ({"utility": "true"}, "invalid"),
        ({"utility": False}, "false"),
        ({"utility": True}, "true"),
    ],
)
def test_strict_published_boolean_denominator(
    record: dict[str, object], expected: str
) -> None:
    assert outcome(record, "utility") == expected


def test_exported_snapshot_reconciles_with_existing_aggregate_inventory() -> None:
    root = Path("docs/evaluation")
    original = json.loads((root / "evaluation_counts.json").read_text())
    snapshot = json.loads((root / "agentdojo_archive_outcomes.json").read_text())
    records, proposals = 0, 0
    for values in snapshot["cohorts"].values():
        records += values["records"]
        proposals += values["proposals"]
        for field in ("utility", "security"):
            assert (
                sum(
                    values.get(f"{field}_{state}", 0)
                    for state in ("true", "false", "missing", "invalid")
                )
                == values["records"]
            )
    assert records == original["archive"]["archive_records"]
    assert proposals == original["archive"]["archive_proposals"]
    assert (
        records
        == sum(snapshot["suites"].values())
        == sum(snapshot["pipelines"].values())
    )
    assert records == sum(item["records"] for item in snapshot["attack_types"].values())
    assert proposals == sum(snapshot["proposed_tools"].values())
    assert label("untrusted text with spaces") == "(missing or invalid)"
