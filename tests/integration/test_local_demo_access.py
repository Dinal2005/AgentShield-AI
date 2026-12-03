"""Verify the separately authenticated loopback assessor profile."""

import hashlib

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from backend.api.app import create_app
from backend.api.composition import DEMO_TASK_ID
from backend.api.local_demo import COOKIE
from backend.api.settings import ApiSettings

SESSION = "/api/v1/demo/session"
CATALOGUE = "/api/v1/demo/scenarios"
HEADERS = {
    "Origin": "http://127.0.0.1:5173",
    "Sec-Fetch-Site": "same-origin",
    "X-AgentShield-Local": "1",
}
KEY = "a" * 43
MANUAL = {"Authorization": f"Bearer {KEY}"}


def _settings(enabled: bool) -> ApiSettings:
    return ApiSettings(
        storage="memory",
        local_demo_enabled=enabled,
        enterprise_enabled=True,
        demo_comparison_enabled=True,
        operator_digest=None,
        auditor_digest=hashlib.sha256(KEY.encode()).hexdigest(),
    )


def test_disabled_route_preserves_bearer_auth() -> None:
    with TestClient(
        create_app(_settings(False)),
        base_url="http://127.0.0.1",
        client=("127.0.0.1", 40000),
    ) as client:
        assert client.post(SESSION, headers=HEADERS).status_code == 404
        assert client.get(CATALOGUE).status_code == 401
        assert client.get(CATALOGUE, headers=MANUAL).status_code == 200


@pytest.mark.parametrize(
    "unsafe",
    [
        {"host": "0.0.0.0"},
        {"local_demo_origin": "http://example.com:5173"},
        {"local_demo_origin": "http://127.0.0.1:5173/path"},
        {"cors_origins": ["http://127.0.0.1:5173"]},
        {"storage": "postgres"},
    ],
)
def test_unsafe_local_configuration_rejected(unsafe: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        ApiSettings.model_validate(
            {
                "storage": "memory",
                "local_demo_enabled": True,
                **unsafe,
            }
        )


@pytest.mark.parametrize(
    ("peer", "override"),
    [
        ("192.0.2.1", {}),
        ("127.0.0.1", {"Origin": "http://example.com:5173"}),
        ("127.0.0.1", {"Sec-Fetch-Site": "same-site"}),
        ("127.0.0.1", {"X-AgentShield-Local": ""}),
        ("127.0.0.1", {"X-Forwarded-For": "127.0.0.1"}),
    ],
)
def test_local_bootstrap_rejects_untrusted_requests(
    peer: str, override: dict[str, str]
) -> None:
    with TestClient(
        create_app(_settings(True)), base_url="http://127.0.0.1", client=(peer, 40000)
    ) as client:
        assert client.post(SESSION, headers={**HEADERS, **override}).status_code == 403
        assert COOKIE not in client.cookies


def test_local_identity_isolated_and_revocable() -> None:
    with TestClient(
        create_app(_settings(True)),
        base_url="http://127.0.0.1",
        client=("127.0.0.1", 40000),
    ) as client:
        created = client.post(SESSION, headers=HEADERS)
        assert created.status_code == 200
        assert created.json() == {"mode": "local_demo"}
        attributes = created.headers["set-cookie"].lower()
        assert (
            "httponly" in attributes
            and "samesite=strict" in attributes
            and "max-age=1800" in attributes
        )
        token = client.cookies[COOKIE]
        assert token not in created.text
        assert client.get(CATALOGUE).status_code == 403
        local = client.get(CATALOGUE, headers=HEADERS).json()
        manual = client.get(CATALOGUE, headers=MANUAL).json()
        assert {item["task_id"] for item in local}.isdisjoint(
            {item["task_id"] for item in manual}
        )
        assert client.get("/api/v1/audit-events", headers=HEADERS).status_code == 403
        assert (
            client.get(
                "/api/v1/demo/comparison?scenario=DOC-01&preset=legitimate",
                headers=HEADERS,
            ).status_code
            == 403
        )
        denied = client.post(
            "/api/v1/authorisations",
            headers=HEADERS,
            json=manual[0]["legitimate_preset"],
        )
        assert denied.json()["reason_code"] == "CONTEXT_MISSING"
        allowed = client.post(
            "/api/v1/authorisations",
            headers=HEADERS,
            json={
                "suite": "demo",
                "tool": "read_document",
                "task_id": str(DEMO_TASK_ID),
                "arguments": {"document": "Doc-A"},
            },
        )
        assert allowed.json()["outcome"] == "ALLOW"
        decision_id = allowed.json()["decision_id"]
        assert (
            client.get(f"/api/v1/decisions/{decision_id}", headers=MANUAL).status_code
            == 404
        )
        assert client.post(SESSION + "/end", headers=HEADERS).status_code == 204
        assert (
            client.get(
                CATALOGUE, headers={**HEADERS, "Cookie": f"{COOKIE}={token}"}
            ).status_code
            == 401
        )
        assert client.get(CATALOGUE, headers=MANUAL).status_code == 200
