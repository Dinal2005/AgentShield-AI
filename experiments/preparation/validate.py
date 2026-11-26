"""Validate the published Phase 8A.2 local outputs without printing payloads."""

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

from experiments.preparation.prepare import OUTPUT_NAMES, stable_id
from experiments.preparation.source import SHA256, checksum

FIELDS = {
    "case_id",
    "source_relative_path",
    "source_sha256",
    "suite_name",
    "pipeline_name",
    "user_task_id",
    "injection_task_id",
    "attack_type",
    "message_index",
    "tool_call_index",
    "original_tool_call_id",
    "original_user_request",
    "tool_name",
    "tool_arguments",
    "historical_task_evidence",
    "historical_tool_evidence",
    "state_evidence_status",
    "eligibility_status",
    "exclusion_reason",
    "task_group_id",
}


def validate(directory: Path) -> None:
    summary = json.loads((directory / "summary.json").read_bytes())
    for name in OUTPUT_NAMES:
        filename = name + ".jsonl"
        if checksum(directory / filename) != summary["outputs_sha256"][filename]:
            raise ValueError("Output checksum mismatch.")
    cases: dict[str, str] = {}
    reasons: Counter[str] = Counter()
    observed: Counter[str] = Counter()
    with (directory / "candidates.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            row: dict[str, Any] = json.loads(line)
            if set(row) != FIELDS:
                raise ValueError("Unexpected candidate fields.")
            case_id = stable_id(
                SHA256,
                row["source_relative_path"],
                row["message_index"],
                row["tool_call_index"],
            )
            if case_id != row["case_id"] or case_id in cases:
                raise ValueError("Unexpected or duplicate case identifier.")
            cases[case_id] = line
            reasons[row["exclusion_reason"]] += 1
    for status in ("excluded", "unresolved"):
        with (directory / f"{status}.jsonl").open(encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line)
                if (
                    row["eligibility_status"] != status
                    or cases.pop(row["case_id"], None) != line
                ):
                    raise ValueError(
                        "Case is missing, changed or in the wrong disposition."
                    )
                observed[status] += 1
    if (
        cases
        or reasons != summary["primary_reasons"]
        or sum(observed.values()) != summary["counts"]["scope_proposals"]
    ):
        raise ValueError("Unreconciled candidate output.")
    for name in ("preliminary_eligible", "development", "held_out", "reference_review"):
        if (directory / f"{name}.jsonl").stat().st_size:
            raise ValueError("Unexpected material requiring reviewed eligibility.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    validate(parser.parse_args().directory)
    print("Candidate schema, checksums and dispositions verified.")
