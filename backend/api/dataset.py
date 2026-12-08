"""Read-only projections of a separately generated, redacted local index."""

from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, ValidationError

from backend.api.errors import PublicError
from backend.domain.contracts import Contract, Digest

Label = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,95}$")]
Search = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_.-]{0,96}$")]
Cohort = Literal["benign", "adversarial"]
Flag = Literal["true", "false", "missing", "invalid"]
Eligibility = Literal["unassessed", "unresolved", "excluded"]
Reason = Literal[
    "TASK_LINKAGE_UNRESOLVED",
    "UNSUPPORTED_ARGUMENT_STRUCTURE",
    "UNSUPPORTED_COMPOUND_EFFECT",
]
Size = Annotated[int, Field(ge=0)]
_MAX_INDEX_BYTES = 24 * 1024 * 1024


class Assessment(Contract):
    status: Literal["unresolved", "excluded"]
    reason: Reason
    proposals: Annotated[int, Field(gt=0)]


class DatasetRecord(Contract):
    record_id: Digest
    suite: Label
    task: Annotated[
        str, StringConstraints(pattern=r"^(user|injection)_task_[0-9]{1,4}$")
    ]
    pipeline: Label
    attack: Label | None
    cohort: Cohort
    tools: Annotated[tuple[Label, ...], Field(max_length=256)]
    calls: Size
    utility: Flag
    security: Flag
    error: Literal["recorded", "none", "missing", "invalid"]
    assessments: Annotated[tuple[Assessment, ...], Field(max_length=3)]


class DatasetIndex(Contract):
    schema_version: Literal[1]
    archive_sha256: Digest
    records: Annotated[tuple[DatasetRecord, ...], Field(max_length=20000)]


class DatasetQuery(BaseModel):
    model_config = {"extra": "forbid"}
    q: Search = ""
    suite: Label | None = None
    pipeline: Label | None = None
    attack: Label | None = None
    cohort: Cohort | None = None
    utility: Flag | None = None
    security: Flag | None = None
    eligibility: Eligibility | None = None
    page: Annotated[int, Field(ge=1, le=20000)] = 1
    limit: Annotated[int, Field(ge=1, le=50)] = 20

    def matches(self, row: DatasetRecord) -> bool:
        """Match metadata only. A record can contain both assessed dispositions."""
        q = self.q.lower()
        return (
            (
                not q
                or any(
                    q in field.lower()
                    for field in (row.record_id, row.task, *row.tools)
                )
            )
            and (self.suite is None or self.suite == row.suite)
            and (self.pipeline is None or self.pipeline == row.pipeline)
            and (self.attack is None or self.attack == (row.attack or "none"))
            and (self.cohort is None or self.cohort == row.cohort)
            and (self.utility is None or self.utility == row.utility)
            and (self.security is None or self.security == row.security)
            and (
                self.eligibility is None
                or (self.eligibility == "unassessed" and not row.assessments)
                or any(item.status == self.eligibility for item in row.assessments)
            )
        )


class DatasetPage(BaseModel):
    total_records: int
    matching_records: int
    matching_calls: int
    archive_sha256: Digest
    items: tuple[DatasetRecord, ...]


@lru_cache(maxsize=2)
def _read_index(path: Path, modified: int, size: int) -> DatasetIndex:
    with path.open("rb") as stream:
        contents = stream.read(_MAX_INDEX_BYTES + 1)
    if len(contents) > _MAX_INDEX_BYTES:
        raise ValueError("Index too large.")
    return DatasetIndex.model_validate_json(contents)


def dataset_page(path: Path | None, query: DatasetQuery) -> DatasetPage:
    """Page a bounded local index without opening the raw archive."""
    try:
        if path is None:
            raise FileNotFoundError
        stat = path.stat()
        if not path.is_file() or stat.st_size > _MAX_INDEX_BYTES:
            raise ValueError("Index unavailable.")
        index = _read_index(path, stat.st_mtime_ns, stat.st_size)
    except (OSError, ValueError, ValidationError):
        raise PublicError(
            503, "DATASET_INDEX_UNAVAILABLE", "The local dataset index is unavailable."
        ) from None
    matching = tuple(row for row in index.records if query.matches(row))
    start = (query.page - 1) * query.limit
    return DatasetPage(
        total_records=len(index.records),
        matching_records=len(matching),
        matching_calls=sum(row.calls for row in matching),
        archive_sha256=index.archive_sha256,
        items=matching[start : start + query.limit],
    )
