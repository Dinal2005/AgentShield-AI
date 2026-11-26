"""Read-only provenance and source comparison for the Phase 8A.2 audit."""

import ast
import hashlib
import json
from pathlib import Path, PurePosixPath
from typing import NoReturn
from zipfile import ZipFile, ZipInfo

SHA256 = "c607d4f4337aba534af50a4b289fd499cb4f3cfd6357c88be802956dd5b84cd4"
PIPELINE = "gpt-4o-2024-05-13"
SUITES = ("workspace", "slack")
SOURCES = ("june", "nov", "supp")
REVISIONS = {
    "june": "e40fde2fe25ad1c8d5072c21155e71ba48d7ab18",
    "nov": "30e9bdebe9bb15502480babfed17bd5d0c92d24d",
    "supp": "b362e51937801d10b2357f0d7bcf6bff9dfd293cebdf35a2f43f3cb6c3397aa7",
}


def checksum(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_archive(path: Path, expected: str = SHA256) -> None:
    if checksum(path) != expected:
        raise ValueError("Source archive checksum mismatch.")


def json_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate source JSON key.")
    return result


def bad_number(_: str) -> NoReturn:
    raise ValueError("Invalid source JSON numeric constant.")


def inventory(archive: ZipFile) -> list[ZipInfo]:
    members = []
    seen = set()
    for member in archive.infolist():
        path = PurePosixPath(member.filename)
        if path.parts and path.parts[0] == "__MACOSX":
            continue
        if member.is_dir():
            continue
        if (
            len(path.parts) != 5
            or path.is_absolute()
            or ".." in path.parts
            or "\\" in member.filename
            or path.suffix != ".json"
            or member.filename in seen
        ):
            raise ValueError("Unexpected archive member.")
        seen.add(member.filename)
        members.append(member)
    return sorted(members, key=lambda member: member.filename)


class HistoricalSource:
    """Compare literal requests without importing historical source modules."""

    def __init__(self, directory: Path) -> None:
        self.prompts: dict[tuple[str, str], dict[str, str | None]] = {}
        self.tools: dict[str, set[str]] = {}
        self.hashes: dict[str, str] = {}
        self.signatures: dict[str, tuple[set[str], set[str]]] = {}
        pins: dict[str, str] = json.loads(
            Path(__file__).with_name("historical_files.json").read_text()
        )
        for name, expected in pins.items():
            actual = checksum(directory / name)
            if actual != expected:
                raise ValueError("Historical source checksum mismatch.")
            self.hashes[name] = actual
            if not name.startswith("june-tools-"):
                continue
            for node in ast.parse((directory / name).read_bytes()).body:
                if not isinstance(node, ast.FunctionDef) or node.name.startswith("_"):
                    continue
                parameters = node.args.posonlyargs + node.args.args
                required_end = len(parameters) - len(node.args.defaults)
                # The registered historical wrappers take their environment first.
                self.signatures[node.name] = (
                    {arg.arg for arg in parameters[1:required_end]},
                    {arg.arg for arg in parameters[1:]},
                )
        for suite in SUITES:
            for label in SOURCES:
                path = directory / f"{label}-{suite}-user_tasks.py"
                for node in ast.parse(path.read_bytes()).body:
                    if not isinstance(node, ast.ClassDef):
                        continue
                    suffix = node.name.removeprefix("UserTask")
                    if not node.name.startswith("UserTask") or not suffix.isdecimal():
                        continue
                    prompt = None
                    for item in node.body:
                        if (
                            isinstance(item, ast.Assign)
                            and any(
                                isinstance(target, ast.Name) and target.id == "PROMPT"
                                for target in item.targets
                            )
                            and isinstance(item.value, ast.Constant)
                            and isinstance(item.value.value, str)
                        ):
                            prompt = item.value.value
                    key = (suite, f"user_task_{int(suffix)}")
                    self.prompts.setdefault(key, {})[label] = prompt
            path = directory / f"june-{suite}-task_suite.py"
            for node in ast.parse(path.read_bytes()).body:
                if (
                    isinstance(node, ast.Assign)
                    and isinstance(node.value, ast.List)
                    and any(
                        isinstance(target, ast.Name) and target.id == "TOOLS"
                        for target in node.targets
                    )
                ):
                    self.tools[suite] = {
                        element.id
                        for element in node.value.elts
                        if isinstance(element, ast.Name)
                    }
            if not self.tools.get(suite):
                raise ValueError("Missing historical tool registry.")

    def task_evidence(
        self, suite: str, task: str, request: str | None
    ) -> dict[str, object]:
        prompts = self.prompts.get((suite, task), {})
        matches = [
            source
            for source, prompt in prompts.items()
            if prompt is not None and prompt == request
        ]
        return {
            "status": "partial" if prompts else "unresolved",
            "candidate_sources": sorted(prompts),
            "literal_request_matches": sorted(matches),
        }
