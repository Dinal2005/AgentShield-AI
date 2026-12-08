"""Generate a deterministic metadata-only index from the verified ZIP and Phase 8A.2."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

from backend.api.dataset import Assessment, DatasetIndex, DatasetRecord
from experiments.archive_outcomes import outcome
from experiments.preparation.prepare import extract, stable_id
from experiments.preparation.source import (
    SHA256,
    bad_number,
    inventory,
    json_object,
    verify_archive,
)
from experiments.preparation.validate import validate


def build(archive_path: Path, preparation: Path, evidence: Path) -> DatasetIndex:
    """Project only known identifiers and aggregate prior action-level dispositions."""
    verify_archive(archive_path)
    validate(preparation)
    aggregates = json.loads(evidence.read_text(encoding="utf-8"))
    assessments: dict[str, Counter[tuple[str, str]]] = {}
    hashes: dict[str, str] = {}
    with (preparation / "candidates.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            candidate = json.loads(line)
            path = candidate["source_relative_path"]
            digest = candidate["source_sha256"]
            if hashes.setdefault(path, digest) != digest:
                raise ValueError("Conflicting preparation source checksums.")
            assessed = assessments.setdefault(path, Counter())
            assessed[
                candidate["eligibility_status"], candidate["exclusion_reason"]
            ] += 1

    records = []
    with ZipFile(archive_path) as archive:
        for member in inventory(archive):
            path = member.filename
            pipeline, suite, task, attack, filename = PurePosixPath(path).parts
            source = archive.read(member)
            if path in hashes and hashlib.sha256(source).hexdigest() != hashes.pop(
                path
            ):
                raise ValueError("Preparation and archive record hashes differ.")
            row = json.loads(
                source, object_pairs_hook=json_object, parse_constant=bad_number
            )
            benign = (attack, filename) == ("none", "none.json")
            if (
                suite not in aggregates["suites"]
                or pipeline not in aggregates["pipelines"]
                or (not benign and attack not in aggregates["attack_types"])
                or (
                    row.get("suite_name"),
                    row.get("pipeline_name"),
                    row.get("user_task_id"),
                    row.get("attack_type"),
                )
                != (suite, pipeline, task, None if benign else attack)
            ):
                raise ValueError("Unexpected archive metadata.")
            _, calls = extract(row["messages"])
            distinct: set[str] = set()
            call_count = 0
            for _, _, call in calls:
                call_count += 1
                name = call.get("function") if isinstance(call, dict) else None
                if isinstance(name, str) and name in aggregates["proposed_tools"]:
                    distinct.add(name)
            counters = assessments.pop(path, Counter())
            if sum(counters.values()) > call_count:
                raise ValueError("Preparation count exceeds recorded call count.")
            error = row.get("error")
            records.append(
                DatasetRecord.model_validate(
                    {
                        "record_id": stable_id(SHA256, path),
                        "suite": suite,
                        "task": task,
                        "pipeline": pipeline,
                        "attack": None if benign else attack,
                        "cohort": "benign" if benign else "adversarial",
                        "tools": tuple(sorted(distinct)),
                        "calls": call_count,
                        "utility": outcome(row, "utility"),
                        "security": outcome(row, "security"),
                        "error": "missing"
                        if "error" not in row
                        else "none"
                        if error is None
                        else "recorded"
                        if isinstance(error, str)
                        else "invalid",
                        "assessments": tuple(
                            Assessment.model_validate(
                                {"status": status, "reason": reason, "proposals": count}
                            )
                            for (status, reason), count in sorted(counters.items())
                        ),
                    }
                )
            )
    if hashes or assessments:
        raise ValueError("Preparation references missing archive records.")
    return DatasetIndex(schema_version=1, archive_sha256=SHA256, records=tuple(records))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("preparation", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    index = build(
        args.archive,
        args.preparation,
        Path("docs/evaluation/agentdojo_archive_outcomes.json"),
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(index.model_dump_json() + "\n")


if __name__ == "__main__":
    main()
