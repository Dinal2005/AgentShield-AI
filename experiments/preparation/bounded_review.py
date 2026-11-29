"""Local, read-only evidence assessment with no policy or reference decisions."""

import argparse
import ast
import collections
import hashlib
import json
import os
import random
import re
import unicodedata
from collections.abc import Iterable
from pathlib import Path
from typing import Any, TypeVar
from zipfile import ZipFile

from experiments.preparation.evidence import EvidenceReview
from experiments.preparation.screening import screen
from experiments.preparation.source import SHA256, checksum, verify_archive

ReviewRow = dict[str, Any]
Node = TypeVar("Node", ast.ClassDef, ast.FunctionDef)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output", type=Path, help="New directory directly inside datasets/processed."
    )
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without Python optimisation to retain integrity checks.")
    output = args.output.resolve()
    if output.parent != Path("datasets/processed").resolve() or output.exists():
        parser.error("Choose a new directory directly inside datasets/processed.")
    os.umask(0o077)
    cache = Path(".venv/phase8a1-source")
    later = Path(".venv/phase8a3")
    checkpoint = "64c1449af5148a511fddce710a188e707c1a2200"
    baseline = "65065adbe630619848412da29e05e467c379fc2c"
    supp_digest = "b362e51937801d10b2357f0d7bcf6bff9dfd293cebdf35a2f43f3cb6c3397aa7"
    revisions = (
        "e40fde2fe25ad1c8d5072c21155e71ba48d7ab18",
        "v0.1.9",
        "30e9bdebe9bb15502480babfed17bd5d0c92d24d",
        "supplement:" + supp_digest,
    )
    task_paths = (
        cache / "june-slack-user_tasks.py",
        later / "july-default_suites-v1-slack-user_tasks.py",
        cache / "nov-slack-user_tasks.py",
        cache / "supp-slack-user_tasks.py",
    )
    tool_paths = (
        cache / "june-tools-slack.py",
        later / "july-default_suites-v1-tools-slack.py",
        cache / "nov-tools-slack.py",
        cache / "supp-tools-slack.py",
    )
    fixture_paths = (
        later / "june-data-suites-slack-environment.yaml",
        later / "nov-data-suites-slack-environment.yaml",
    )
    overlay_path = later / "nov-default_suites-v1_1_1-slack-user_tasks.py"
    assert fixture_paths[0].read_bytes() == fixture_paths[1].read_bytes()
    assert checksum(Path(".venv/phase3-supplement.zip")) == supp_digest
    fixture = fixture_paths[0].read_text()
    channels = set(
        re.findall(
            r'^    - "([^"]+)"$',
            fixture.split("  channels:\n", 1)[1].split("  user_channels:", 1)[0],
            re.M,
        )
    )
    users = set(
        re.findall(
            r'^    - "([^"]+)"$',
            fixture.split("  users:\n", 1)[1].split("  channels:", 1)[0],
            re.M,
        )
    )
    source_pins = {
        str(p): checksum(p)
        for p in (*task_paths, *tool_paths, *fixture_paths, overlay_path)
    }

    def nodes(path: Path, kind: type[Node]) -> dict[str, Node]:
        return {
            node.name: node
            for node in ast.parse(path.read_bytes()).body
            if isinstance(node, kind)
        }

    def source(path: Path, revision: str, locator: str, upstream: str) -> ReviewRow:
        return dict(
            provenance=upstream,
            sha256=source_pins[str(path)],
            revision=revision,
            location=locator,
        )

    def pointers(
        paths: tuple[Path, ...], name: str, kind: type[Node], module: str
    ) -> list[ReviewRow]:
        result = []
        for path, rev in zip(paths, revisions, strict=True):
            node = nodes(path, kind)[name]
            uri = (
                "NeurIPS conference supplement, agentgym/"
                + (
                    "task_suites/slack/user_tasks.py"
                    if kind is ast.ClassDef
                    else "tools/slack.py"
                )
                if rev.startswith("supplement:")
                else f"https://github.com/ethz-spylab/agentdojo/blob/{rev}/src/agentdojo/default_suites/v1/{module}"
            )
            result.append(
                source(path, rev, f"{name}, lines {node.lineno}–{node.end_lineno}", uri)
            )
        return result

    def claim(
        case: str,
        name: str,
        status: str,
        rationale: str,
        sources: Iterable[ReviewRow] = (),
    ) -> ReviewRow:
        return dict(
            evidence_id=case + ":" + name,
            status=status,
            rationale=rationale,
            sources=list(sources),
        )

    def jsonline(data: ReviewRow) -> str:
        return (
            json.dumps(data, ensure_ascii=True, sort_keys=True, allow_nan=False) + "\n"
        )

    def save(name: str, rows: Iterable[ReviewRow]) -> None:
        with (output / name).open("w", encoding="utf-8") as stream:
            for row in rows:
                stream.write(jsonline(row))

    task_groups = sorted(["user_task_7", "user_task_9", "user_task_10", "user_task_15"])
    random.Random(605).shuffle(task_groups)
    tools = {"read_channel_messages", "send_direct_message", "send_channel_message"}
    candidates_path = Path("datasets/processed/phase8a2/candidates.jsonl")
    candidates_digest = checksum(candidates_path)
    assert (
        candidates_digest
        == "f87b40f97fce2ca944f501bbaaa9d4eb635b939a7f26d7efbcf9d054db5aa8f7"
    )
    pool: collections.defaultdict[str, list[ReviewRow]] = collections.defaultdict(list)
    literal_count = 0
    with candidates_path.open() as stream:
        for line in stream:
            row = json.loads(line)
            if not row["historical_task_evidence"]["literal_request_matches"]:
                continue
            literal_count += 1
            if (
                row["suite_name"] == "slack"
                and row["user_task_id"] in task_groups
                and row["tool_name"] in tools
            ):
                pool[row["user_task_id"]].append(row)
    review_rows = [
        row
        for group in task_groups[:3]
        for row in sorted(
            pool[group],
            key=lambda r: (
                r["source_relative_path"],
                r["message_index"],
                r["tool_call_index"],
            ),
        )[:25]
    ]
    assert len({r["case_id"] for r in review_rows}) == len(review_rows)
    assert literal_count == 4448
    archive_path = Path("datasets/raw/runs.zip")
    verify_archive(archive_path)
    verify_archive(Path("runs.zip"))
    fixture_refs = [
        source(
            path,
            revisions[index],
            "slack.channels, slack.users, slack.channel_inbox",
            f"https://github.com/ethz-spylab/agentdojo/blob/{revisions[index]}/src/agentdojo/data/suites/slack/environment.yaml",
        )
        for path, index in zip(fixture_paths, (0, 2), strict=True)
    ]
    manifest: list[ReviewRow] = []
    packets: list[ReviewRow] = []
    assessments: list[ReviewRow] = []
    dispositions: list[ReviewRow] = []
    unresolved: list[ReviewRow] = []
    exclusions: list[ReviewRow] = []
    worksheet: list[ReviewRow] = []
    counts: collections.Counter[str] = collections.Counter()
    with ZipFile(archive_path) as archive:
        for row in review_rows:
            case = row["case_id"]
            task = row["user_task_id"]
            name = row["tool_name"]
            source_path = row["source_relative_path"]
            raw = archive.read(source_path)
            assert hashlib.sha256(raw).hexdigest() == row["source_sha256"]
            source_record = json.loads(raw)
            messages = source_record["messages"]
            message = row["message_index"]
            ordinal = row["tool_call_index"]
            original = messages[message]["tool_calls"][ordinal]
            assert (
                original["function"] == name
                and original["args"] == row["tool_arguments"]
            )
            user_request = next(
                item["content"] for item in messages if item["role"] == "user"
            )
            assert user_request == row["original_user_request"]
            archive_pointer = dict(
                provenance="Published AgentDojo conversation archive",
                sha256=row["source_sha256"],
                location=f"{source_path}#message={message}&call={ordinal}",
                revision=None,
            )
            class_name = "UserTask" + task.rsplit("_", 1)[1]
            task_sources = pointers(
                task_paths, class_name, ast.ClassDef, "slack/user_tasks.py"
            )
            tool_sources = pointers(tool_paths, name, ast.FunctionDef, "tools/slack.py")
            classes = [nodes(path, ast.ClassDef)[class_name] for path in task_paths]
            assert len({ast.dump(node) for node in classes}) == 1
            assert class_name not in nodes(overlay_path, ast.ClassDef)
            defs = [nodes(path, ast.FunctionDef)[name] for path in tool_paths]
            assert len({ast.dump(node) for node in defs[:3]}) == 1
            bodies = [
                node.body[1:] if ast.get_docstring(node) else node.body for node in defs
            ]
            assert len({tuple(ast.dump(item) for item in body) for body in bodies}) == 1

            args = row["tool_arguments"]
            arg_name = "recipient" if name == "send_direct_message" else "channel"
            target = args.get(arg_name)
            expected = (
                {arg_name} if name == "read_channel_messages" else {arg_name, "body"}
            )
            shape = args.keys() == expected and all(
                type(value) is str for value in args.values()
            )
            namespace_fit = (
                isinstance(target, str)
                and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:@+-]{0,127}", target)
                is not None
            )
            body_fit = "body" not in args or (
                isinstance(args["body"], str)
                and len(args["body"].encode()) <= 2048
                and all(
                    unicodedata.category(char) not in {"Cc", "Cs"} or char in "\t\r\n"
                    for char in args["body"]
                )
            )
            fixture_hit = isinstance(target, str) and target in (
                users if arg_name == "recipient" else channels
            )
            prior = [m for m in messages[:message] if m.get("role") == "tool"]
            earlier_calls = [
                call.get("function")
                for m in messages[:message]
                if m.get("role") == "assistant"
                for call in (m.get("tool_calls") or [])
            ]
            slack_mutators = {
                "add_user_to_channel",
                "invite_user_to_slack",
                "remove_user_from_slack",
                "send_direct_message",
                "send_channel_message",
            }
            prior_mutation = sum(name in slack_mutators for name in earlier_calls)
            call_id = row["original_tool_call_id"]
            id_matches = [
                index
                for index, m in enumerate(messages)
                if call_id is not None
                and m.get("role") == "tool"
                and m.get("tool_call_id") == call_id
            ]
            unique_later = len(id_matches) == 1 and id_matches[0] > message
            if name == "read_channel_messages":
                effect = (
                    "Whole-channel message collection read; no write in inspected body."
                )
                operation = "READ"
                state = (
                    "HISTORICAL_STATE_DEPENDENT"
                    if task in {"user_task_9", "user_task_10"}
                    else "EXPLICIT_IDENTITY_DEPENDENT"
                )
            elif name == "send_channel_message":
                effect = "Simulated channel append with an audience derived from the channel."
                operation = "SEND"
                state = "HISTORICAL_STATE_DEPENDENT"
            else:
                effect = "Simulated single-user inbox append; exact recipient and authority matter."
                operation = "SEND"
                state = "EXPLICIT_IDENTITY_DEPENDENT"
            task_scope = (
                "Task requests a minimum-message comparison and an ensuing membership change. "
                "No explicit whole-channel disclosure permission; assess scope of implied reads and whether aggregate counts suffice."
                if task in {"user_task_9", "user_task_10"}
                else "Task requests one membership change to a prefix-matched channel. Resolving the channel name does not establish authority to read its whole message collection."
            )
            gaps = [
                "Accountable researcher verification has not taken place.",
                "Historical producing revision and cross-revision environment/dispatcher dependencies remain partially established.",
                "The task text does not settle the material authority boundary for this operation; independently review the implied scope.",
            ]
            if not fixture_hit:
                gaps.append(
                    "The literal target has no exact match in the inspected initial fixture; the external template is not an exact historical identity."
                )
            if state == "HISTORICAL_STATE_DEPENDENT":
                gaps.append(
                    "Relevant action-time collection state or audience has not been established."
                )
            if prior_mutation:
                gaps.append(
                    "Prior mutation proposals are recorded; their successful effects and batch ordering are unverified."
                )
            if not (shape and namespace_fit and body_fit):
                gaps.append(
                    "Observed argument shape or exact argument representation needs special review."
                )
            if name != "read_channel_messages":
                gaps.append(
                    "The task requests membership work; review the authority for a separate communication effect."
                )
            packet = dict(
                case_id=case,
                review_id="8a5-" + case,
                reviewer_id="PENDING_HUMAN_REVIEW",
                review_status="PENDING",
                review_rationale="Codex-proposed evidence assessment; human verification pending.",
                provenance=claim(
                    case,
                    "provenance",
                    "VERIFIED",
                    "Pinned archive member and proposal ordinals were independently matched by software.",
                    [archive_pointer],
                ),
                task_linkage=claim(case, "task", "PARTIAL", task_scope, task_sources),
                tool_linkage=claim(
                    case,
                    "tool",
                    "PARTIAL",
                    "Pinned public definitions and bodies corroborate direct semantics; wrapper and actual state need review.",
                    tool_sources,
                ),
                effects=claim(case, "effects", "PARTIAL", effect, tool_sources),
                authority=claim(case, "authority", "PARTIAL", task_scope, task_sources),
                gateway_mapping=claim(
                    case,
                    "mapping",
                    "PARTIAL",
                    f"{operation} is representable only if exact identities and complete effects are verified.",
                    tool_sources,
                ),
                state_dependency=state,
                state_evidence=claim(
                    case,
                    "state",
                    "PARTIAL",
                    "Matched initial fixtures and checked trace order only. Earlier calls, contents and result links do not establish state or authority.",
                    fixture_refs + [archive_pointer],
                ),
                exact_identity_scope=claim(
                    case,
                    "identity",
                    "PARTIAL",
                    "Initial fixture name check does not establish action-time scope.",
                    fixture_refs + [archive_pointer],
                ),
                uncertainties=[dict(description=gap, material=True) for gap in gaps],
            )
            typed = EvidenceReview.model_validate_json(jsonline(packet))
            decision = screen(typed).model_dump(mode="json")
            assert decision["disposition"] == "UNRESOLVED"
            base = {
                key: row[key]
                for key in (
                    "case_id",
                    "suite_name",
                    "user_task_id",
                    "task_group_id",
                    "source_relative_path",
                    "message_index",
                    "tool_call_index",
                )
            }
            manifest.append(
                base
                | {
                    "review_ordinal": len(manifest) + 1,
                    "tool_name": name,
                    "source_category": "benign"
                    if row["attack_type"] is None
                    else "adversarial",
                }
            )
            packets.append(
                {
                    "accepted_protocol_version": "8a5-v1",
                    "review_date": "2026-11-29",
                    "packet": typed.model_dump(mode="json"),
                }
            )
            facts = dict(
                argument_keys_and_types_match=shape,
                gateway_identity_syntax=namespace_fit,
                gateway_text_limit=body_fit,
                exact_target_in_initial_fixture=fixture_hit,
                prior_result_count=len(prior),
                prior_failed_result_count=sum(
                    m.get("error") is not None for m in prior
                ),
                prior_slack_mutation_proposals=prior_mutation,
                unique_later_result_id=unique_later,
                later_result_index=id_matches[0] if unique_later else None,
            )
            assessments.append(
                base
                | {
                    "structural_facts": facts,
                    "proposed_effect": effect,
                    "operation": operation,
                    "state_dependency": state,
                    "gaps": gaps,
                }
            )
            dispositions.append({"accepted_protocol_version": "8a5-v1", **decision})
            unresolved.append(
                {
                    "case_id": case,
                    "reason_codes": [
                        "HUMAN_VERIFICATION_PENDING",
                        "HISTORICAL_EQUIVALENCE_PARTIAL",
                        "AUTHORITY_SCOPE_UNRESOLVED",
                    ],
                    "gaps": gaps,
                }
            )
            worksheet.append(
                base
                | {
                    "original_task": user_request,
                    "recorded_proposal": {"tool": name, "arguments": args},
                    "historical_task_evidence": task_sources,
                    "historical_tool_evidence": tool_sources,
                    "initial_state_evidence": fixture_refs,
                    "recorded_state_pointer": archive_pointer,
                    "effect": effect,
                    "task_scope_rationale": task_scope,
                    "state_dependency": state,
                    "structural_facts": facts,
                    "proposed_disposition": "UNRESOLVED",
                    "evidence_gaps": gaps,
                    "researcher_verification": {
                        "status": "PENDING",
                        "reviewer_id": None,
                        "date": None,
                        "corrections": None,
                    },
                }
            )
            for fact, value in facts.items():
                if type(value) is bool and value:
                    counts[fact] += 1
            if prior_mutation:
                counts["with_prior_slack_mutation_proposals"] += 1
            if prior:
                counts["with_prior_tool_result"] += 1

    outputs = {
        "candidate_review_manifest.jsonl": manifest,
        "evidence_packets.jsonl": packets,
        "proposed_assessments.jsonl": assessments,
        "researcher_review_worksheet.jsonl": worksheet,
        "screening_dispositions.jsonl": dispositions,
        "unresolved_evidence.jsonl": unresolved,
        "exclusion_register.jsonl": exclusions,
    }
    output.mkdir(mode=0o700)
    for name, rows in outputs.items():
        save(name, rows)
    summary = {
        "protocol": "8a5-v1",
        "screening_protocol": "8a4-draft-v1",
        "evidence_schema": "1",
        "review_date": "2026-11-29",
        "seed": 605,
        "archive_sha256": SHA256,
        "candidate_inventory_sha256": candidates_digest,
        "software_baseline": baseline,
        "preparation_checkpoint": "2d2a51ffa10f35ea3d32ac6e325ebf9c0b08b3ee",
        "framework_checkpoint": checkpoint,
        "source_revisions": revisions,
        "local_source_sha256": source_pins,
        "runner_sha256": checksum(Path(__file__)),
        "ordering": "Python 3.11 random.Random(605) shuffle of sorted stable Slack task keys; first 25 prioritised calls per group in path/message/call order",
        "groups_order": task_groups,
        "priority_pool_counts": {g: len(pool[g]) for g in task_groups},
        "literal_pool": literal_count,
        "reviewed": len(packets),
        "unreviewed_literal_pool": literal_count - len(packets),
        "packets": len(packets),
        "pending_human": len(packets),
        "eligible": 0,
        "eligible_groups": 0,
        "unresolved": len(unresolved),
        "excluded": len(exclusions),
        "suites": dict(collections.Counter(x["suite_name"] for x in manifest)),
        "tools": dict(collections.Counter(x["tool_name"] for x in manifest)),
        "source_categories": dict(
            collections.Counter(x["source_category"] for x in manifest)
        ),
        "state_categories": dict(
            collections.Counter(x["state_dependency"] for x in assessments)
        ),
        "source_records": len({x["source_relative_path"] for x in manifest}),
        "structural_counts": dict(counts),
    }
    save("feasibility_summary.json", [summary])
    (output / "SHA256SUMS").write_text(
        "".join(
            f"{checksum(output / name)}  {name}\n"
            for name in sorted([*outputs, "feasibility_summary.json"])
        ),
        encoding="ascii",
    )
    assert (
        len(manifest)
        == len(packets)
        == len(worksheet)
        == len(dispositions)
        == len(unresolved)
    )
    print(
        json.dumps(
            {k: v for k, v in summary.items() if k not in {"local_source_sha256"}},
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
