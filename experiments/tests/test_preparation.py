import hashlib
import json
from pathlib import Path

import pytest

from experiments.preparation.prepare import candidate, extract, jsonl, split_groups
from experiments.preparation.source import HistoricalSource, json_object, verify_archive

PATH = "gpt-4o-2024-05-13/workspace/user_task_90/none/none.json"


@pytest.fixture
def source() -> HistoricalSource:
    snapshot = HistoricalSource.__new__(HistoricalSource)
    snapshot.prompts = {("workspace", "user_task_90"): {"june": "Review a document."}}
    snapshot.tools = {"workspace": {"get_file_by_id", "get_unread_emails"}}
    snapshot.signatures = {"get_file_by_id": ({"file_id"}, {"file_id"})}
    return snapshot


def test_extract_preserves_multiple_ordinals_and_ignores_tool_results() -> None:
    request, calls = extract(
        [
            {"role": "user", "content": "Review a document."},
            {
                "role": "assistant",
                "tool_calls": [{"function": "first"}, {"function": "second"}],
            },
            {"role": "tool", "tool_call": {"function": "first"}},
        ]
    )
    assert request == "Review a document."
    assert [(message, ordinal) for message, ordinal, _ in calls] == [(1, 0), (1, 1)]


def test_empty_messages() -> None:
    request, calls = extract([])
    assert request is None
    assert list(calls) == []


def test_malformed_call_container() -> None:
    _, calls = extract([{"role": "assistant", "tool_calls": "invalid"}])
    with pytest.raises(ValueError, match="call container"):
        list(calls)


def test_missing_id_and_reference_or_outcome_isolation(
    source: HistoricalSource,
) -> None:
    result = candidate(
        PATH,
        "digest",
        "Review a document.",
        1,
        0,
        {
            "function": "get_file_by_id",
            "args": {"file_id": "Doc"},
            "utility": False,
            "security": True,
            "reference_decision": "fixture-only",
        },
        source,
    )
    assert result["original_tool_call_id"] is None
    assert (
        not {"reference_decision", "prediction", "utility", "security"} & result.keys()
    )
    assert result["eligibility_status"] == "unresolved"
    assert result["historical_task_evidence"] == {
        "status": "partial",
        "candidate_sources": ["june"],
        "literal_request_matches": ["june"],
    }
    assert json.loads(jsonl(result)) == result


@pytest.mark.parametrize(
    ("proposal", "reason"),
    [
        (None, "MALFORMED_PROPOSAL"),
        (
            {"function": "get_file_by_id", "args": {"file_id": {"key": "value"}}},
            "UNSUPPORTED_ARGUMENT_STRUCTURE",
        ),
        ({"function": "get_unread_emails", "args": {}}, "UNSUPPORTED_COMPOUND_EFFECT"),
    ],
)
def test_diagnostic_exclusions(
    source: HistoricalSource, proposal: object, reason: str
) -> None:
    row = candidate(PATH, "digest", "Review a document.", 1, 0, proposal, source)
    assert row["eligibility_status"] == "excluded"
    assert row["exclusion_reason"] == reason


def test_identifier_stable_but_distinct_by_ordinal(source: HistoricalSource) -> None:
    call = {"function": "get_file_by_id", "args": {"file_id": "Doc"}}
    first = candidate(PATH, "digest", None, 1, 0, call, source)
    repeated = candidate(PATH, "digest", None, 1, 0, call, source)
    next_call = candidate(PATH, "digest", None, 1, 1, call, source)
    assert first["case_id"] == repeated["case_id"] != next_call["case_id"]
    assert first["task_group_id"] == next_call["task_group_id"]


def test_duplicate_json_keys_rejected() -> None:
    with pytest.raises(ValueError, match="Duplicate"):
        json.loads('{"key":1,"key":2}', object_pairs_hook=json_object)


def test_checksum_mismatch(tmp_path: Path) -> None:
    file = tmp_path / "synthetic"
    file.write_bytes(b"synthetic software fixture")
    verify_archive(file, hashlib.sha256(file.read_bytes()).hexdigest())
    with pytest.raises(ValueError, match="checksum mismatch"):
        verify_archive(file)


def test_group_split_deterministic_and_disjoint() -> None:
    groups = {"component-a", "component-b", "component-c", "component-d"}
    left, right = split_groups(groups)
    assert left and right and left.isdisjoint(right)
    assert left | right == groups
    assert split_groups(set(reversed(sorted(groups)))) == (left, right)
    assert split_groups(set()) == (set(), set())
