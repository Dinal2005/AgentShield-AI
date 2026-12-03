"""Summarise the fixed published archive without exporting trace content."""

import argparse
import json
import re
from collections import Counter
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

from experiments.preparation.prepare import extract
from experiments.preparation.source import (
    SHA256,
    bad_number,
    inventory,
    json_object,
    verify_archive,
)

_LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,95}", re.ASCII)


def label(value: object) -> str:
    """Keep only bounded identifiers, never arbitrary trace text."""
    if isinstance(value, str) and _LABEL.fullmatch(value):
        return value
    return "(missing or invalid)"


def outcome(record: dict[str, object], field: str) -> str:
    value = record.get(field)
    if value is None:
        return "missing"
    if type(value) is not bool:
        return "invalid"
    return "true" if value else "false"


def summarise(path: Path) -> dict[str, object]:
    """Read only the checksum-pinned archive, without extracting or running anything."""
    verify_archive(path)
    groups: dict[str, Counter[str]] = {}
    attack_outcomes: dict[str, Counter[str]] = {}
    suites: Counter[str] = Counter()
    pipelines: Counter[str] = Counter()
    tools: Counter[str] = Counter()
    with ZipFile(path) as archive:
        for member in inventory(archive):
            pipeline, suite, _, path_attack, injection = PurePosixPath(
                member.filename
            ).parts
            row = json.loads(
                archive.read(member),
                object_pairs_hook=json_object,
                parse_constant=bad_number,
            )
            if not isinstance(row, dict) or not isinstance(row.get("messages"), list):
                raise ValueError("Unexpected published record structure.")
            benign = (path_attack, injection) == ("none", "none.json")
            expected_attack = None if benign else path_attack
            if (
                row.get("pipeline_name"),
                row.get("suite_name"),
                row.get("attack_type"),
            ) != (pipeline, suite, expected_attack):
                raise ValueError(
                    "Record metadata differs from the verified archive path."
                )
            suites[label(suite)] += 1
            pipelines[label(pipeline)] += 1
            group = groups.setdefault("benign" if benign else "adversarial", Counter())
            attack = attack_outcomes.setdefault(
                "none (benign)" if benign else label(path_attack), Counter()
            )
            error = row.get("error")
            for counts in (group, attack):
                counts["records"] += 1
                if isinstance(error, str):
                    counts["recorded_errors"] += 1
                elif error is not None:
                    counts["invalid_errors"] += 1
                for field in ("utility", "security"):
                    result = outcome(row, field)
                    counts[f"{field}_{result}"] += 1
                    if error is None:
                        counts[f"without_error_{field}_{result}"] += 1
            _, calls = extract(row["messages"])
            for _, _, call in calls:
                group["proposals"] += 1
                tools[
                    label(call.get("function") if isinstance(call, dict) else None)
                ] += 1
    return {
        "schema_version": 1,
        "archive_sha256": SHA256,
        "cohorts": {category: dict(counts) for category, counts in groups.items()},
        "suites": dict(suites),
        "pipelines": dict(pipelines),
        "attack_types": {
            category: dict(counts) for category, counts in attack_outcomes.items()
        },
        "proposed_tools": dict(tools),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = summarise(args.archive)
    args.output.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
