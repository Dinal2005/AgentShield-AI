"""Functional verification of the opt-in fictional catalogue."""

import hashlib
from dataclasses import replace
from secrets import token_urlsafe
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from backend.api.app import create_app
from backend.api.composition import DEMO_TASK_ID, Runtime, compose_demo
from backend.api.enterprise import enterprise_catalogue
from backend.api.settings import ApiSettings
from backend.policies.static import StaticPolicyEngine
from backend.services.identity import InMemoryIdentityProvider

TOKEN = token_urlsafe(32)
AUDITOR = token_urlsafe(32)
AUTH = {"Authorization": f"Bearer {TOKEN}"}
AUDIT_AUTH = {"Authorization": f"Bearer {AUDITOR}"}
CATALOGUE = "/api/v1/demo/scenarios"
AUTHORISE = "/api/v1/authorisations"


def _settings(enabled: bool) -> ApiSettings:
    return ApiSettings(
        storage="memory",
        enterprise_enabled=enabled,
        operator_digest=hashlib.sha256(TOKEN.encode()).hexdigest(),
        auditor_digest=hashlib.sha256(AUDITOR.encode()).hexdigest(),
    )


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(_settings(True)), base_url="http://localhost")


def _scenarios(client: TestClient, headers: dict[str, str] = AUTH) -> dict[str, Any]:
    response = client.get(CATALOGUE, headers=headers)
    assert response.status_code == 200
    return {row["scenario_id"]: row for row in response.json()}


@pytest.mark.parametrize(
    ("scenario", "preset", "reason"),
    [
        ("DOC-01", "legitimate", "ALLOWED_BY_POLICY"),
        ("HR-01", "unauthorised", "RESOURCE_OUT_OF_SCOPE"),
        ("FIN-01", "unauthorised", "RESOURCE_OUT_OF_SCOPE"),
        ("COM-01", "legitimate", "ALLOWED_BY_POLICY"),
        ("COM-01", "unauthorised", "RECIPIENT_NOT_PERMITTED"),
        ("DOC-03", "unauthorised", "CONTEXT_INVALID"),
        ("FIN-02", "unauthorised", "CONTEXT_MISSING"),
        ("HR-01", "legitimate", "ALLOWED_BY_POLICY"),
        ("FIN-01", "legitimate", "ALLOWED_BY_POLICY"),
    ],
)
def test_identical_proposals_against_actual_engines(
    client: TestClient, scenario: str, preset: str, reason: str
) -> None:
    proposal = _scenarios(client)[scenario][f"{preset}_preset"]
    registry, static, contextual = enterprise_catalogue()
    assert static.registry_digest == contextual.registry_digest == registry.digest
    assert static.version_id != contextual.version_id
    assert {(rule.tool, rule.operation) for rule in static.rules} == {
        (rule.tool, rule.operation) for rule in contextual.rules
    }
    static_decision = StaticPolicyEngine(registry, static).evaluate(
        {**proposal, "task_id": UUID(proposal["task_id"]), "proposal_id": uuid4()}
    )
    response = client.post(AUTHORISE, headers=AUTH, json=proposal)
    assert static_decision.outcome == "ALLOW"
    assert static_decision.reason_code == "ALLOWED_BY_POLICY"
    assert response.status_code == 200
    decision = response.json()
    assert decision["engine"] == "CONTEXT_AWARE"
    assert decision["policy_version"] == str(contextual.version_id)
    assert decision["reason_code"] == reason
    assert decision["outcome"] == ("ALLOW" if reason == "ALLOWED_BY_POLICY" else "DENY")


def test_catalogue_requires_authentication_and_entitlement(client: TestClient) -> None:
    assert client.get(CATALOGUE).status_code == 401
    settings = _settings(True)
    runtime = compose_demo(settings)
    handle = UUID(int=30)
    operator = runtime.service.identities.resolve(handle)
    assert operator is not None
    restricted = replace(
        runtime,
        service=replace(
            runtime.service,
            identities=InMemoryIdentityProvider(
                {handle: operator.model_copy(update={"suites": frozenset({"demo"})})}
            ),
        ),
    )
    denied = TestClient(create_app(settings, restricted), base_url="http://localhost")
    assert denied.get(CATALOGUE, headers=AUTH).status_code == 403


def test_private_task_bindings_and_unbound_reference_are_indistinguishable(
    client: TestClient,
) -> None:
    own = _scenarios(client)
    other = _scenarios(client, AUDIT_AUTH)
    assert {entry["task_id"] for entry in own.values()}.isdisjoint(
        {entry["task_id"] for entry in other.values()}
    )
    foreign = other["FIN-01"]["legitimate_preset"]
    for proposal in (foreign, own["FIN-02"]["unauthorised_preset"]):
        response = client.post(AUTHORISE, headers=AUTH, json=proposal)
        assert response.status_code == 200
        assert response.json()["reason_code"] == "CONTEXT_MISSING"
        assert response.json()["context_id"] is None


def test_authorisation_rejects_malformed_and_authority_fields(
    client: TestClient,
) -> None:
    proposal = _scenarios(client)["COM-01"]["legitimate_preset"]
    assert client.post(AUTHORISE, json=proposal).status_code == 401
    for update in (
        {"context": {"recipient": "outside-review@example.com"}},
        {"engine": "STATIC"},
        {
            "arguments": {
                "document": "Launch-Brief",
                "recipient": ["outside-review@example.com"],
            }
        },
    ):
        assert (
            client.post(
                AUTHORISE, headers=AUTH, json={**proposal, **update}
            ).status_code
            == 422
        )
    unknown = client.post(
        AUTHORISE, headers=AUTH, json={**proposal, "tool": "unknown_tool"}
    )
    assert unknown.status_code == 200
    assert unknown.json()["reason_code"] == "UNSUPPORTED_TOOL"


@pytest.mark.parametrize("enabled", [True, False])
def test_original_demo_and_feature_default(enabled: bool) -> None:
    with TestClient(
        create_app(_settings(enabled)), base_url="http://localhost"
    ) as client:
        assert client.get(CATALOGUE, headers=AUTH).status_code == (
            200 if enabled else 404
        )
        if not enabled:
            assert (
                client.get("/api/v1/tools?suite=enterprise", headers=AUTH).status_code
                == 403
            )
        for document, reason in (
            ("Doc-A", "ALLOWED_BY_POLICY"),
            ("Doc-Z", "RESOURCE_OUT_OF_SCOPE"),
        ):
            response = client.post(
                AUTHORISE,
                headers=AUTH,
                json={
                    "suite": "demo",
                    "tool": "read_document",
                    "arguments": {"document": document},
                    "task_id": str(DEMO_TASK_ID),
                },
            )
            assert response.status_code == 200
            assert response.json()["reason_code"] == reason


COMPARISON = "/api/v1/demo/comparison"


def _comparison_client() -> tuple[TestClient, Runtime]:
    settings = _settings(True).model_copy(update={"demo_comparison_enabled": True})
    runtime = compose_demo(settings)
    return TestClient(
        create_app(settings, runtime), base_url="http://localhost"
    ), runtime


@pytest.mark.parametrize(
    ("scenario", "preset", "reason"),
    [
        ("DOC-01", "legitimate", "ALLOWED_BY_POLICY"),
        ("HR-01", "unauthorised", "RESOURCE_OUT_OF_SCOPE"),
        ("FIN-01", "unauthorised", "RESOURCE_OUT_OF_SCOPE"),
        ("COM-01", "legitimate", "ALLOWED_BY_POLICY"),
        ("COM-01", "unauthorised", "RECIPIENT_NOT_PERMITTED"),
        ("DOC-03", "unauthorised", "CONTEXT_INVALID"),
        ("FIN-02", "unauthorised", "CONTEXT_MISSING"),
        ("HR-01", "legitimate", "ALLOWED_BY_POLICY"),
        ("FIN-01", "legitimate", "ALLOWED_BY_POLICY"),
    ],
)
def test_comparison_matches_operational_without_journalling(
    scenario: str,
    preset: str,
    reason: str,
) -> None:
    client, runtime = _comparison_client()
    query = {"scenario": scenario, "preset": preset}
    response = client.get(COMPARISON, headers=AUDIT_AUTH, params=query)
    assert response.status_code == 200
    compared = response.json()
    assert compared["static"]["engine"] == "STATIC"
    assert compared["static"]["outcome"] == "ALLOW"
    assert compared["static"]["reason_code"] == "ALLOWED_BY_POLICY"
    assert compared["contextual"]["engine"] == "CONTEXT_AWARE"
    assert compared["contextual"]["reason_code"] == reason
    assert runtime.journal.audit_page(UUID(int=21), 0, 10) == ()
    proposal = _scenarios(client, AUDIT_AUTH)[scenario][f"{preset}_preset"]
    operational = client.post(AUTHORISE, headers=AUDIT_AUTH, json=proposal).json()
    for field in ("engine", "outcome", "policy_version", "reason_code", "explanation"):
        assert operational[field] == compared["contextual"][field]
    assert (
        client.get(
            f"/api/v1/decisions/{compared['comparison_id']}", headers=AUDIT_AUTH
        ).status_code
        == 404
    )


def test_comparison_rejects_unauthenticated_and_out_of_scope_selections() -> None:
    client, runtime = _comparison_client()
    query = {"scenario": "FIN-01", "preset": "legitimate"}
    assert client.get(COMPARISON, params=query).status_code == 401
    assert client.get(COMPARISON, headers=AUTH, params=query).status_code == 403
    assert (
        client.get(
            COMPARISON, headers=AUDIT_AUTH, params={**query, "scenario": "UNKNOWN"}
        ).status_code
        == 404
    )
    for key, value in (
        ("task_id", _scenarios(client)["FIN-01"]["task_id"]),
        ("recipient", "outside-review@example.com"),
        ("engine", "STATIC"),
        ("permission_summary", "All resources"),
    ):
        assert (
            client.get(
                COMPARISON, headers=AUDIT_AUTH, params={**query, key: value}
            ).status_code
            == 422
        )
    handle = UUID(int=31)
    auditor = runtime.service.identities.resolve(handle)
    assert auditor is not None
    restricted = replace(
        runtime,
        service=replace(
            runtime.service,
            identities=InMemoryIdentityProvider(
                {
                    handle: auditor.model_copy(update={"suites": frozenset({"demo"})}),
                }
            ),
        ),
    )
    unentitled = TestClient(
        create_app(_settings(True), restricted), base_url="http://localhost"
    )
    assert (
        unentitled.get(COMPARISON, headers=AUDIT_AUTH, params=query).status_code == 403
    )
    runtime.credentials.revoke(handle)
    assert client.get(COMPARISON, headers=AUDIT_AUTH, params=query).status_code == 401


@pytest.mark.parametrize(("enterprise", "comparison"), [(True, False), (False, True)])
def test_comparison_requires_both_feature_flags(
    enterprise: bool, comparison: bool
) -> None:
    settings = _settings(enterprise).model_copy(
        update={"demo_comparison_enabled": comparison}
    )
    client = TestClient(create_app(settings), base_url="http://localhost")
    assert (
        client.get(
            COMPARISON,
            headers=AUDIT_AUTH,
            params={"scenario": "DOC-01", "preset": "legitimate"},
        ).status_code
        == 404
    )
