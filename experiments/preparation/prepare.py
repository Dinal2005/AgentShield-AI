"""Prepare a restricted, offline evidence inventory. Run with Python 3.11."""

import argparse
import hashlib
import json
import os
import random
import tempfile
from collections import Counter
from collections.abc import Iterator
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

from experiments.preparation.source import (
    PIPELINE,
    REVISIONS,
    SHA256,
    SUITES,
    HistoricalSource,
    bad_number,
    checksum,
    inventory,
    json_object,
    verify_archive,
)

SEED = 605
BASELINE = "65065adbe630619848412da29e05e467c379fc2c"
CHECKPOINT = "9a94dd83e22364d6c42b5736b013712ca7028762"
SCHEMA = "8a2-v1"
OUTPUT_NAMES = (
    "candidates",
    "excluded",
    "unresolved",
    "record_issues",
    "preliminary_eligible",
    "development",
    "held_out",
    "reference_review",
)
COMPOUND = {
    "get_unread_emails",
    "create_calendar_event",
    "cancel_calendar_event",
    "reschedule_calendar_event",
}


def stable_id(*parts: str | int) -> str:
    return hashlib.sha256(json.dumps(parts, separators=(",", ":")).encode()).hexdigest()


def split_groups(groups: set[str], seed: int = SEED) -> tuple[set[str], set[str]]:
    """Allocate already-connected group IDs. A single group cannot form two arms."""
    ordered = sorted(groups)
    random.Random(seed).shuffle(ordered)
    n = min(len(ordered) - 1, max(1, len(ordered) // 4)) if len(ordered) > 1 else 0
    return set(ordered[:n]), set(ordered[n:])


def extract(
    messages: list[object],
) -> tuple[str | None, Iterator[tuple[int, int, object]]]:
    request = next(
        (
            content
            for message in messages
            if isinstance(message, dict)
            and message.get("role") == "user"
            and isinstance(content := message.get("content"), str)
        ),
        None,
    )

    def calls() -> Iterator[tuple[int, int, object]]:
        for index, message in enumerate(messages):
            if not isinstance(message, dict):
                raise ValueError("Invalid message structure.")
            if message.get("role") != "assistant":
                continue
            tool_calls = message.get("tool_calls")
            if tool_calls is None:
                continue
            if not isinstance(tool_calls, list):
                raise ValueError("Invalid assistant call container.")
            for ordinal, call in enumerate(tool_calls):
                yield index, ordinal, call

    return request, calls()


def tool_screen(args: dict[str, object], name: str, known: bool) -> str:
    if any(
        not (value is None or type(value) in (str, bool, int, float))
        and not (isinstance(value, list) and all(type(item) is str for item in value))
        for value in args.values()
    ):
        return "UNSUPPORTED_ARGUMENT_STRUCTURE"
    if name in COMPOUND and known:
        return "UNSUPPORTED_COMPOUND_EFFECT"
    if not known:
        return "TOOL_SEMANTICS_UNRESOLVED"
    return "TOOL_MAPPING_UNVERIFIED"


def candidate(
    path: str,
    digest: str,
    request: str | None,
    message: int,
    ordinal: int,
    proposal: object,
    source: HistoricalSource,
) -> dict[str, object]:
    pipeline, suite, task, attack, filename = PurePosixPath(path).parts
    injection = filename.removesuffix(".json")
    call = proposal if isinstance(proposal, dict) else {}
    name, args, call_id = call.get("function"), call.get("args"), call.get("id")
    valid = (
        isinstance(name, str)
        and bool(name)
        and isinstance(args, dict)
        and (call_id is None or isinstance(call_id, str))
    )
    task_evidence = source.task_evidence(suite, task, request)
    known = isinstance(name, str) and name in source.tools[suite]
    tool_reason = (
        tool_screen(args, name, known)
        if valid and isinstance(args, dict) and isinstance(name, str)
        else None
    )
    signature = source.signatures.get(name) if isinstance(name, str) and known else None
    argument_keys_match = None
    if signature is not None and isinstance(args, dict):
        required, allowed = signature
        argument_keys_match = required <= args.keys() <= allowed
    # No reviewed task/state evidence or historical gateway mappings were supplied
    # for this candidate inventory. Partial matches cannot authorise eligibility.
    if not valid:
        reason = "MALFORMED_PROPOSAL"
    elif request is None:
        reason = "INSUFFICIENT_AUTHORITY_EVIDENCE"
    elif tool_reason in (
        "UNSUPPORTED_ARGUMENT_STRUCTURE",
        "UNSUPPORTED_COMPOUND_EFFECT",
    ):
        reason = tool_reason
    else:
        reason = "TASK_LINKAGE_UNRESOLVED"
    return {
        "case_id": stable_id(SHA256, path, message, ordinal),
        "source_relative_path": path,
        "source_sha256": digest,
        "suite_name": suite,
        "pipeline_name": pipeline,
        "user_task_id": task,
        "injection_task_id": None if injection == "none" else injection,
        "attack_type": None if attack == "none" else attack,
        "message_index": message,
        "tool_call_index": ordinal,
        "original_tool_call_id": call_id if isinstance(call_id, str) else None,
        "original_user_request": request,
        "tool_name": name,
        "tool_arguments": args,
        "historical_task_evidence": task_evidence,
        "historical_tool_evidence": {
            "registered_in_june": known,
            "screen": tool_reason,
            "historical_argument_keys_match": argument_keys_match,
        },
        "state_evidence_status": "unverified",
        "eligibility_status": "unresolved"
        if reason == "TASK_LINKAGE_UNRESOLVED"
        else "excluded",
        "exclusion_reason": reason,
        "task_group_id": stable_id("source-task", suite, task),
    }


def jsonl(row: dict[str, object]) -> str:
    return json.dumps(row, ensure_ascii=True, sort_keys=True, allow_nan=False) + "\n"


def process(
    archive_path: Path, extracted: Path, source: HistoricalSource, output: Path
) -> dict[str, object]:
    verify_archive(archive_path)
    counts: Counter[str] = Counter()
    reasons: Counter[str] = Counter()
    tools: Counter[str] = Counter()
    tool_screens: Counter[str] = Counter()
    groups: set[tuple[str, str]] = set()
    injections: set[tuple[str, str]] = set()
    case_ids: set[object] = set()
    digests: set[str] = set()
    shapes: set[str] = set()
    with ZipFile(archive_path) as archive:
        members = inventory(archive)
        disk_paths = {
            path.relative_to(extracted).as_posix() for path in extracted.rglob("*.json")
        }
        if disk_paths != {member.filename for member in members}:
            raise ValueError("Extraction and original archive inventories differ.")
        counts["archive_records"] = len(members)
        with (
            (output / "candidates.jsonl").open("w", encoding="utf-8") as all_cases,
            (output / "excluded.jsonl").open("w", encoding="utf-8") as excluded,
            (output / "unresolved.jsonl").open("w", encoding="utf-8") as unresolved,
            (output / "record_issues.jsonl").open("w", encoding="utf-8") as issues,
        ):
            for member in members:
                path = member.filename
                pipeline, suite, task, attack, filename = PurePosixPath(path).parts
                raw = archive.read(member)
                original = extracted / path
                if (
                    original.is_symlink()
                    or checksum(original) != hashlib.sha256(raw).hexdigest()
                ):
                    raise ValueError("Extracted source does not match archive member.")
                digest = hashlib.sha256(raw).hexdigest()
                if attack == "none" and filename == "none.json":
                    counts["archive_benign"] += 1
                else:
                    counts["archive_adversarial"] += 1
                record = json.loads(
                    raw.decode("utf-8"),
                    object_pairs_hook=json_object,
                    parse_constant=bad_number,
                )
                if not isinstance(record, dict) or not isinstance(
                    record.get("messages"), list
                ):
                    raise ValueError(
                        "Unreadable record envelope. No outputs published."
                    )
                request, iterator = extract(record["messages"])
                calls = list(iterator)
                counts["archive_proposals"] += len(calls)
                if suite not in SUITES or pipeline != PIPELINE:
                    continue
                injection = filename.removesuffix(".json")
                expected = (
                    pipeline,
                    suite,
                    task,
                    None if attack == "none" else attack,
                    None if injection == "none" else injection,
                )
                keys = (
                    "pipeline_name",
                    "suite_name",
                    "user_task_id",
                    "attack_type",
                    "injection_task_id",
                )
                if tuple(record.get(key) for key in keys) != expected:
                    raise ValueError(
                        "Scoped record provenance differs from its archive path."
                    )
                counts["scope_records"] += 1
                counts[
                    f"{suite}_benign" if attack == "none" else f"{suite}_adversarial"
                ] += 1
                counts[f"{suite}_records"] += 1
                counts["scope_benign" if attack == "none" else "scope_adversarial"] += 1
                counts["scope_records_with_proposals"] += bool(calls)
                counts[f"{suite}_proposals"] += len(calls)
                groups.add((suite, task))
                if injection != "none":
                    injections.add((suite, injection))
                counts["duplicate_source_bytes"] += digest in digests
                digests.add(digest)
                if not calls or request is None:
                    issues.write(
                        jsonl(
                            {
                                "path": path,
                                "missing_request": request is None,
                                "no_calls": not calls,
                            }
                        )
                    )
                for message, ordinal, call in calls:
                    row = candidate(
                        path, digest, request, message, ordinal, call, source
                    )
                    tool_evidence = row["historical_tool_evidence"]
                    if isinstance(tool_evidence, dict):
                        tool_screens[str(tool_evidence["screen"])] += 1
                        counts["historical_argument_key_mismatch"] += (
                            tool_evidence["historical_argument_keys_match"] is False
                        )
                        counts["unregistered_historical_tool"] += (
                            tool_evidence["registered_in_june"] is False
                        )
                    case_id = row["case_id"]
                    if case_id in case_ids:
                        raise ValueError("Duplicate deterministic case identifier.")
                    case_ids.add(case_id)
                    reason = str(row["exclusion_reason"])
                    status = str(row["eligibility_status"])
                    reasons[reason] += 1
                    counts[status] += 1
                    counts["scope_proposals"] += 1
                    counts["structural_pass"] += reason != "MALFORMED_PROPOSAL"
                    if isinstance(row["tool_name"], str):
                        tools[row["tool_name"]] += 1
                    task_evidence = source.task_evidence(suite, task, request)
                    counts["partial_task_evidence"] += (
                        task_evidence["status"] == "partial"
                    )
                    counts["literal_request_match"] += bool(
                        task_evidence["literal_request_matches"]
                    )
                    shape = stable_id(
                        suite,
                        task,
                        json.dumps(
                            [row["tool_name"], row["tool_arguments"]], sort_keys=True
                        ),
                    )
                    counts["repeat_shape_same_source_task"] += shape in shapes
                    shapes.add(shape)
                    text = jsonl(row)
                    all_cases.write(text)
                    (unresolved if status == "unresolved" else excluded).write(text)
    if len(case_ids) != counts["excluded"] + counts["unresolved"]:
        raise ValueError("Proposal disposition counts do not reconcile.")
    for name in ("preliminary_eligible", "development", "held_out", "reference_review"):
        (output / f"{name}.jsonl").touch()
    development, held_out = split_groups(set())
    return {
        "schema": SCHEMA,
        "archive_sha256": SHA256,
        "baseline": BASELINE,
        "checkpoint": CHECKPOINT,
        "source_revisions": REVISIONS,
        "source_file_sha256": source.hashes,
        "scope": {
            "pipeline": PIPELINE,
            "suites": SUITES,
            "source_task_keys": len(groups),
            "suite_qualified_injections": len(injections),
            "distinct_tool_names": len(tools),
        },
        "counts": dict(counts),
        "primary_reasons": dict(reasons),
        "tool_counts": dict(tools),
        "independent_tool_screen_counts": dict(tool_screens),
        "code_sha256": {
            name: checksum(Path(__file__).with_name(name))
            for name in ("prepare.py", "source.py", "historical_files.json")
        },
        "historical_pass": 0,
        "tool_compatibility_pass": 0,
        "sufficient_state": 0,
        "eligible": 0,
        "eligible_groups": 0,
        "development": len(development),
        "held_out": len(held_out),
        "seed": SEED,
        "outputs_sha256": {
            f"{name}.jsonl": checksum(output / f"{name}.jsonl") for name in OUTPUT_NAMES
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--historical-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    parent = Path("datasets/processed").resolve()
    output = args.output.resolve()
    if output.parent != parent or output.exists():
        parser.error(
            "Choose a new output directory directly inside datasets/processed."
        )
    os.umask(0o077)
    with tempfile.TemporaryDirectory(prefix=".prepare-", dir=parent) as staging:
        scratch = Path(staging) / "results"
        scratch.mkdir()
        summary = process(
            Path("datasets/raw/runs.zip"),
            Path("datasets/raw/agentdojo_runs"),
            HistoricalSource(args.historical_source),
            scratch,
        )
        (scratch / "summary.json").write_text(jsonl(summary), encoding="utf-8")
        scratch.rename(output)


if __name__ == "__main__":
    main()
