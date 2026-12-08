"""Check the redacted dataset API with disposable software test fixtures."""

import hashlib
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.api.app import create_app
from backend.api.dataset import Assessment, DatasetIndex, DatasetRecord
from backend.api.settings import ApiSettings

ROUTE = "/api/v1/research/dataset"
TOKEN = "R" * 43
AUTH = {"Authorization": f"Bearer {TOKEN}"}


@pytest.fixture
def local_index(tmp_path: Path) -> Path:
    first = DatasetRecord(
        record_id="a" * 64,
        suite="slack",
        task="user_task_1",
        pipeline="example-model",
        attack="example-attack",
        cohort="adversarial",
        tools=("read_message",),
        calls=2,
        utility="true",
        security="false",
        error="none",
        assessments=(
            Assessment(
                status="unresolved", reason="TASK_LINKAGE_UNRESOLVED", proposals=1
            ),
            Assessment(
                status="excluded", reason="UNSUPPORTED_COMPOUND_EFFECT", proposals=1
            ),
        ),
    )
    second = DatasetRecord(
        record_id="b" * 64,
        suite="travel",
        task="user_task_2",
        pipeline="another-model",
        attack=None,
        cohort="benign",
        tools=(),
        calls=0,
        utility="missing",
        security="true",
        error="recorded",
        assessments=(),
    )
    path = tmp_path / "index.json"
    path.write_text(
        DatasetIndex(
            schema_version=1, archive_sha256="d" * 64, records=(first, second)
        ).model_dump_json()
    )
    return path


def client(path: Path | None) -> TestClient:
    settings = ApiSettings(
        storage="memory",
        dataset_index=path,
        operator_digest=hashlib.sha256(TOKEN.encode()).hexdigest(),
    )
    return TestClient(create_app(settings), base_url="http://localhost")


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("q", "aaaa"),
        ("q", "user_task_1"),
        ("q", "read_message"),
        ("suite", "slack"),
        ("pipeline", "example-model"),
        ("attack", "example-attack"),
        ("cohort", "adversarial"),
        ("utility", "true"),
        ("security", "false"),
        ("eligibility", "excluded"),
        ("eligibility", "unresolved"),
    ],
)
def test_exact_facets_and_search(local_index: Path, key: str, value: str) -> None:
    result = client(local_index).get(ROUTE, params={key: value}, headers=AUTH).json()
    assert result["matching_records"] == 1
    assert result["matching_calls"] == 2
    assert result["items"][0]["record_id"] == "a" * 64


def test_pagination_and_unassessed_preserve_denominators(local_index: Path) -> None:
    api = client(local_index)
    page = api.get(ROUTE, params={"limit": 1, "page": 2}, headers=AUTH).json()
    assert page["total_records"] == page["matching_records"] == 2
    assert page["matching_calls"] == 2
    assert len(page["items"]) == 1 and page["items"][0]["record_id"] == "b" * 64
    selected = api.get(
        ROUTE, params={"eligibility": "unassessed", "attack": "none"}, headers=AUTH
    ).json()
    assert selected["matching_records"] == 1
    assert selected["items"][0]["assessments"] == []
    assert api.get(ROUTE, params={"q": "absent"}, headers=AUTH).json()["items"] == []


@pytest.mark.parametrize(
    "params",
    [
        {"limit": 51},
        {"page": 0},
        {"page": 20001},
        {"q": "<script>"},
        {"security": "yes"},
        {"unexpected": "field"},
    ],
)
def test_reject_invalid_queries(
    local_index: Path, params: dict[str, int | str]
) -> None:
    assert (
        client(local_index).get(ROUTE, params=params, headers=AUTH).status_code == 422
    )


def test_metadata_endpoint_requires_authentication(local_index: Path) -> None:
    api = client(local_index)
    assert api.get(ROUTE).status_code == 401
    assert api.get(ROUTE, headers=AUTH).status_code == 200


def test_missing_or_unredacted_index_fails_closed(local_index: Path) -> None:
    missing = client(None).get(ROUTE, headers=AUTH)
    assert (
        missing.status_code == 503
        and missing.json()["code"] == "DATASET_INDEX_UNAVAILABLE"
    )
    payload = local_index.read_text().replace(
        '"calls":2', '"calls":2,"messages":"PRIVATE-CONTENT"'
    )
    local_index.write_text(payload)
    invalid = client(local_index).get(ROUTE, headers=AUTH)
    assert invalid.status_code == 503
    assert "PRIVATE-CONTENT" not in invalid.text
