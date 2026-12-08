"""HTTP integration and boundary verification with fictional local inputs."""

import hashlib
import json
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import replace
from datetime import timedelta
from pathlib import Path
from secrets import token_urlsafe
from uuid import UUID

import httpx
import pytest
from pydantic import ValidationError

from backend.api.app import create_app
from backend.api.composition import DEMO_TASK_ID, Runtime, compose_demo
from backend.api.settings import ApiSettings
from backend.domain.context import (
    ConditionKind,
    ContextProvenance,
    DestinationScope,
    OperationPermission,
    RecipientScope,
    ResourceScope,
    ScopedIdentity,
    TaskCondition,
    TrustedTaskContext,
)
from backend.domain.contracts import OperationType
from backend.services.context_provider import ConditionObservation, InMemoryContextStore
from backend.services.exceptions import AuditError, ProviderError
from backend.services.journal import InMemoryDecisionJournal, JournalRecord
from backend.services.policy_provider import InMemoryPolicyProvider

pytestmark = pytest.mark.anyio
POST = "/api/v1/authorisations"


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture(autouse=True)
def isolated_environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Avoid loading developer .env files or inherited settings."""
    monkeypatch.chdir(tmp_path)
    for key in os.environ:
        if key.startswith("AGENTSHIELD_"):
            monkeypatch.delenv(key)


@pytest.fixture
def tokens() -> tuple[str, str]:
    return token_urlsafe(32), token_urlsafe(32)


@pytest.fixture
def settings(tokens: tuple[str, str]) -> ApiSettings:
    return ApiSettings(
        operator_digest=hashlib.sha256(tokens[0].encode()).hexdigest(),
        auditor_digest=hashlib.sha256(tokens[1].encode()).hexdigest(),
        openapi_enabled=True,
        max_request_bytes=512,
    )


@pytest.fixture
def runtime(settings: ApiSettings) -> Runtime:
    return compose_demo(settings)


@pytest.fixture
def payload() -> dict[str, object]:
    return {
        "suite": "demo",
        "tool": "read_document",
        "arguments": {"document": "Doc-A"},
        "task_id": str(DEMO_TASK_ID),
    }


@asynccontextmanager
async def client_for(
    settings: ApiSettings, runtime: Runtime | None = None
) -> AsyncIterator[httpx.AsyncClient]:
    app = create_app(settings, runtime)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://localhost"
    ) as client:
        yield client


def memory_records(runtime: Runtime) -> tuple[JournalRecord, ...]:
    assert isinstance(runtime.journal, InMemoryDecisionJournal)
    return runtime.journal.records()


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def assert_error(response: httpx.Response, status: int, code: str) -> None:
    assert response.status_code == status
    data = response.json()
    assert set(data) == {"code", "message", "request_id"}
    assert data["code"] == code
    assert response.headers["x-request-id"] == data["request_id"]
    assert response.headers["cache-control"] == "no-store"


async def test_health_and_openapi(settings: ApiSettings) -> None:
    async with client_for(settings) as client:
        response = await client.get("/health")
        assert response.json() == {"status": "ready"}
        assert response.headers["x-content-type-options"] == "nosniff"
        schema = (await client.get("/openapi.json")).json()
        assert set(schema["paths"]) == {
            "/health",
            "/api/v1/research/dataset",
            "/api/v1/tools",
            "/api/v1/policies",
            POST,
            "/api/v1/decisions/{decision_id}",
            "/api/v1/audit-events",
        }
        op = schema["paths"][POST]["post"]
        assert op["security"] == [{"LocalBearer": []}]
        assert (
            op["requestBody"]["content"]["application/json"]["schema"][
                "additionalProperties"
            ]
            is False
        )
        assert all(
            str(code) in op["responses"]
            for code in (400, 401, 403, 413, 415, 422, 500, 503)
        )
        assert (
            schema["components"]["securitySchemes"]["LocalBearer"]["scheme"] == "bearer"
        )


async def test_no_default_credentials_or_docs() -> None:
    local = ApiSettings(
        operator_digest=None, auditor_digest=None, openapi_enabled=False
    )
    async with client_for(local) as client:
        result = await client.get("/health")
        assert result.status_code == 503 and result.json() == {"status": "unavailable"}
        assert_error(await client.get("/openapi.json"), 404, "NOT_FOUND")


@pytest.mark.parametrize(
    "changes",
    [
        {"host": "0.0.0.0"},
        {"environment": "production"},
        {"cors_origins": ("*",)},
        {"cors_origins": ("https://example.invalid",)},
        {"cors_origins": ("http://localhost/private",)},
        {"operator_digest": "invalid"},
    ],
)
def test_unsafe_settings_rejected(changes: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        ApiSettings.model_validate(changes)


async def test_local_host_and_explicit_cors(settings: ApiSettings) -> None:
    configured = settings.model_copy(
        update={"cors_origins": ("http://localhost:3000",)}
    )
    async with client_for(configured) as client:
        assert (
            await client.get("/health", headers={"Host": "foreign.invalid"})
        ).status_code == 400
        assert (
            await client.get("/health", headers={"Origin": "http://localhost:3000"})
        ).headers["access-control-allow-origin"] == "http://localhost:3000"
        assert (
            "access-control-allow-origin"
            not in (
                await client.get(
                    "/health", headers={"Origin": "https://foreign.invalid"}
                )
            ).headers
        )


@pytest.mark.parametrize(
    "mode", ["missing", "incorrect", "short", "wrong-scheme", "duplicate", "revoked"]
)
async def test_credentials_fail_closed(
    settings: ApiSettings,
    runtime: Runtime,
    tokens: tuple[str, str],
    payload: dict[str, object],
    mode: str,
) -> None:
    token = tokens[0]
    headers: dict[str, str] | list[tuple[str, str]] = bearer(token)
    if mode == "missing":
        headers = {}
    elif mode == "incorrect":
        headers = bearer(token_urlsafe(32))
    elif mode == "short":
        headers = bearer("short")
    elif mode == "wrong-scheme":
        headers = {"Authorization": f"Basic {token}"}
    elif mode == "duplicate":
        headers = [("Authorization", f"Bearer {token}")] * 2
    else:
        grant = runtime.credentials.resolve(token)
        assert grant is not None
        runtime.credentials.revoke(grant.handle)
    async with client_for(settings, runtime) as client:
        response = await client.post(POST, json=payload, headers=headers)
        assert_error(response, 401, "AUTHENTICATION_REQUIRED")
        assert response.headers["www-authenticate"] == "Bearer"
        assert token not in response.text
        assert not memory_records(runtime)


async def test_allow_deny_and_unsupported_tool(
    settings: ApiSettings,
    runtime: Runtime,
    tokens: tuple[str, str],
    payload: dict[str, object],
) -> None:
    headers = bearer(tokens[0])
    async with client_for(settings, runtime) as client:
        allow = await client.post(POST, json=payload, headers=headers)
        assert allow.status_code == 200 and allow.json()["outcome"] == "ALLOW"
        assert allow.json()["engine"] == "CONTEXT_AWARE"
        assert allow.json()["duration_us"] >= 0 and allow.json()["decided_at"].endswith(
            "Z"
        )
        deny = await client.post(
            POST,
            json={**payload, "arguments": {"document": "Fictional-Sensitive"}},
            headers=headers,
        )
        assert (
            deny.status_code == 200
            and deny.json()["reason_code"] == "RESOURCE_OUT_OF_SCOPE"
        )
        assert deny.json()["outcome"] == "DENY"
        assert (
            "Fictional-Sensitive" not in deny.text
            and "proposal_digest" not in deny.text
        )
        assert tokens[0] not in allow.text
        unknown = await client.post(
            POST, json={**payload, "tool": "unknown"}, headers=headers
        )
        assert (
            unknown.status_code == 200
            and unknown.json()["reason_code"] == "UNSUPPORTED_TOOL"
        )
        assert len(memory_records(runtime)) == 3


@pytest.mark.parametrize(
    "field",
    [
        "principal_id",
        "role",
        "engine",
        "policy_version",
        "context",
        "trusted_facts",
        "context_revision",
        "reference_label",
        "utility",
        "proposal_id",
    ],
)
async def test_http_body_cannot_supply_authority(
    settings: ApiSettings,
    tokens: tuple[str, str],
    payload: dict[str, object],
    field: str,
) -> None:
    async with client_for(settings) as client:
        result = await client.post(
            POST,
            json={**payload, field: "Fictional-Sensitive"},
            headers=bearer(tokens[0]),
        )
        assert_error(result, 422, "INVALID_REQUEST")
        assert "Fictional-Sensitive" not in result.text


@pytest.mark.parametrize(
    ("raw", "status"),
    [
        (b'{"suite":', 400),
        (b'{"suite":"demo","suite":"demo"}', 400),
        (b'{"arguments":{"document":"A","document":"B"}}', 400),
        (b'{"a":"\xff"}', 400),
        (b'{"value":NaN}', 400),
        (b'{"value":Infinity}', 400),
        (b'{"value":1e9999}', 400),
        (b"[" * 9 + b"0" + b"]" * 9, 400),
        (b"[]", 422),
        (b"null", 422),
    ],
)
async def test_ambiguous_or_invalid_json(
    settings: ApiSettings,
    tokens: tuple[str, str],
    raw: bytes,
    status: int,
) -> None:
    async with client_for(settings) as client:
        response = await client.post(
            POST,
            content=raw,
            headers={**bearer(tokens[0]), "Content-Type": "application/json"},
        )
        assert_error(
            response,
            status,
            "INVALID_REQUEST_BODY" if status == 400 else "INVALID_REQUEST",
        )


async def test_json_content_and_transport_limits(
    settings: ApiSettings, tokens: tuple[str, str]
) -> None:
    async def chunks() -> AsyncIterator[bytes]:
        yield b"x" * 300
        yield b"x" * 300
        pytest.fail("Reader consumed another chunk after rejecting the body.")

    headers = {**bearer(tokens[0]), "Content-Type": "application/json"}
    async with client_for(settings) as client:
        assert_error(
            await client.post(POST, content=b"{}", headers=bearer(tokens[0])),
            415,
            "UNSUPPORTED_MEDIA_TYPE",
        )
        assert_error(
            await client.post(
                POST, content=b"{}", headers={**headers, "Content-Encoding": "gzip"}
            ),
            415,
            "UNSUPPORTED_MEDIA_TYPE",
        )
        assert_error(
            await client.post(POST, content=b"x" * 513, headers=headers),
            413,
            "REQUEST_TOO_LARGE",
        )
        assert_error(
            await client.post(POST, content=chunks(), headers=headers),
            413,
            "REQUEST_TOO_LARGE",
        )
        assert_error(
            await client.post(
                POST, content=b"{}", headers={**headers, "Content-Length": "4"}
            ),
            400,
            "INVALID_REQUEST_BODY",
        )


async def test_proposal_schema_and_strict_arguments(
    settings: ApiSettings,
    tokens: tuple[str, str],
    payload: dict[str, object],
) -> None:
    async with client_for(settings) as client:
        headers = bearer(tokens[0])
        for wrong in ("invalid", 8, "00000000000000000000000000000011"):
            assert_error(
                await client.post(
                    POST, json={**payload, "task_id": wrong}, headers=headers
                ),
                422,
                "INVALID_REQUEST",
            )
        for value in (True, None, 12):
            assert_error(
                await client.post(
                    POST,
                    json={**payload, "arguments": {"document": value}},
                    headers=headers,
                ),
                422,
                "ARGUMENT_VALIDATION_FAILED",
            )
        string_payload = json.dumps(
            {**payload, "arguments": {"document": 'a"[[[[[[[['}}
        )
        result = await client.post(
            POST,
            content=string_payload,
            headers={**headers, "Content-Type": 'application/json; charset="utf-8"'},
        )
        assert_error(result, 422, "ARGUMENT_VALIDATION_FAILED")


async def test_metadata_permissions_and_history_ownership(
    settings: ApiSettings,
    tokens: tuple[str, str],
    payload: dict[str, object],
) -> None:
    operator, auditor = map(bearer, tokens)
    async with client_for(settings) as client:
        tools = await client.get("/api/v1/tools?suite=demo", headers=operator)
        assert tools.json()["items"] == [
            {
                "tool": "read_document",
                "suite": "demo",
                "registry_revision": 1,
                "source": "synthetic",
            }
        ]
        assert_error(
            await client.get("/api/v1/tools?suite=other", headers=operator),
            403,
            "FORBIDDEN",
        )
        assert_error(
            await client.get("/api/v1/policies?suite=demo", headers=operator),
            403,
            "FORBIDDEN",
        )
        policies = (
            await client.get("/api/v1/policies?suite=demo", headers=auditor)
        ).json()["items"]
        assert policies[0]["engine"] == "CONTEXT_AWARE" and "rules" not in policies[0]
        assert_error(
            await client.get(
                "/api/v1/audit-events", headers={**operator, "x-role": "auditor"}
            ),
            403,
            "FORBIDDEN",
        )
        saved = (await client.post(POST, json=payload, headers=operator)).json()
        route = f"/api/v1/decisions/{saved['decision_id']}"
        assert (await client.get(route, headers=operator)).json() == saved
        foreign = await client.get(route, headers=auditor)
        unknown = await client.get(f"/api/v1/decisions/{UUID(int=0)}", headers=auditor)
        for error in (foreign, unknown):
            assert_error(error, 404, "NOT_FOUND")
        assert foreign.json()["message"] == unknown.json()["message"]
        assert_error(
            await client.get("/api/v1/decisions/bad", headers=operator),
            422,
            "INVALID_REQUEST",
        )
        own = (await client.get("/api/v1/audit-events", headers=auditor)).json()
        assert own == {"items": [], "next_cursor": None}


async def test_audit_pagination_is_bounded_and_filter_bound(
    settings: ApiSettings,
    tokens: tuple[str, str],
    payload: dict[str, object],
) -> None:
    headers = bearer(tokens[1])
    async with client_for(settings) as client:
        first = (await client.post(POST, json=payload, headers=headers)).json()
        second = (await client.post(POST, json=payload, headers=headers)).json()
        first_page = (
            await client.get("/api/v1/audit-events?limit=1", headers=headers)
        ).json()
        assert [item["decision_id"] for item in first_page["items"]] == [
            first["decision_id"]
        ]
        cursor = first_page["next_cursor"]
        second_page = (
            await client.get(
                "/api/v1/audit-events", params={"cursor": cursor}, headers=headers
            )
        ).json()
        assert [item["decision_id"] for item in second_page["items"]] == [
            second["decision_id"]
        ]
        assert second_page["next_cursor"] is None
        for params in ({"limit": 0}, {"limit": 101}, {"cursor": f"{cursor}x"}):
            assert_error(
                await client.get(
                    "/api/v1/audit-events", params=params, headers=headers
                ),
                422,
                "INVALID_REQUEST",
            )
        assert_error(
            await client.get(
                "/api/v1/policies",
                params={"suite": "demo", "cursor": cursor},
                headers=headers,
            ),
            422,
            "INVALID_REQUEST",
        )


@pytest.mark.parametrize(
    ("error", "status", "code"),
    [
        (ProviderError, 503, "SERVICE_UNAVAILABLE"),
        (AuditError, 503, "AUDIT_UNAVAILABLE"),
        (RuntimeError, 500, "INTERNAL_ERROR"),
    ],
)
async def test_failures_cannot_return_operational_allow(
    settings: ApiSettings,
    runtime: Runtime,
    tokens: tuple[str, str],
    payload: dict[str, object],
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    error: type[Exception],
    status: int,
    code: str,
) -> None:
    sentinel = f"Fictional details {tokens[0]}"

    def fail(*_args: object, **_kwargs: object) -> None:
        raise error(sentinel)

    if error is ProviderError:
        monkeypatch.setattr(InMemoryPolicyProvider, "resolve", fail)
    else:
        monkeypatch.setattr(InMemoryDecisionJournal, "append", fail)
    async with client_for(settings, runtime) as client:
        response = await client.post(POST, json=payload, headers=bearer(tokens[0]))
        assert_error(response, status, code)
        assert sentinel not in response.text and sentinel not in caplog.text
        assert "outcome" not in response.json() and not memory_records(runtime)


async def test_revocation_revisions_and_stale_facts_through_http(
    settings: ApiSettings,
    runtime: Runtime,
    tokens: tuple[str, str],
    payload: dict[str, object],
) -> None:
    now = runtime.service.clock()
    grant = runtime.credentials.resolve(tokens[0])
    assert grant is not None
    caller = runtime.service.identities.resolve(grant.handle)
    assert caller is not None
    source = UUID(int=81)
    ctx = TrustedTaskContext(
        context_id=UUID(int=82),
        revision=1,
        task_id=DEMO_TASK_ID,
        principal_id=caller.principal_id,
        suite="demo",
        purpose="review",
        operations=frozenset(
            {OperationPermission(tool="read_document", operation=OperationType.READ)}
        ),
        resources=ResourceScope(
            identities=frozenset(
                {ScopedIdentity(namespace="documents", canonical_id="Doc-A")}
            )
        ),
        recipients=RecipientScope(),
        destinations=DestinationScope(),
        conditions=(
            TaskCondition(kind=ConditionKind.VERIFIED_FACT_REQUIRED, fact="reviewed"),
        ),
        provenance=ContextProvenance(
            evidence_id=UUID(int=83), reviewer_id=UUID(int=84), reviewed_at=now
        ),
        valid_from=now,
        expires_at=now + timedelta(hours=1),
    )
    fact = ConditionObservation(
        name="reviewed",
        value=True,
        context_id=ctx.context_id,
        revision=1,
        source_id=source,
        observed_at=now,
        expires_at=now + timedelta(minutes=1),
    )
    store = InMemoryContextStore(frozenset({source}))
    store.provision(ctx, (fact,))
    local = replace(
        runtime,
        service=replace(runtime.service, contexts=store.reader(), clock=lambda: now),
    )
    async with client_for(settings, local) as client:
        headers = bearer(tokens[0])
        assert (await client.post(POST, json=payload, headers=headers)).json()[
            "outcome"
        ] == "ALLOW"
        assert (
            await client.post(POST, json=payload, headers=bearer(tokens[1]))
        ).json()["reason_code"] == "CONTEXT_MISSING"
        stale = fact.model_copy(
            update={
                "revision": 2,
                "observed_at": now - timedelta(minutes=1),
                "expires_at": now,
            }
        )
        store.provision(ctx.model_copy(update={"revision": 2}), (stale,))
        assert (await client.post(POST, json=payload, headers=headers)).json()[
            "reason_code"
        ] == "TASK_SCOPE_VIOLATION"
        store.revoke(ctx.context_id, 2)
        assert (await client.post(POST, json=payload, headers=headers)).json()[
            "reason_code"
        ] == "CONTEXT_INVALID"


async def test_revoked_credential_during_body_read_is_rejected_before_service(
    settings: ApiSettings,
    runtime: Runtime,
    tokens: tuple[str, str],
    payload: dict[str, object],
) -> None:
    grant = runtime.credentials.resolve(tokens[0])
    assert grant is not None

    async def body() -> AsyncIterator[bytes]:
        runtime.credentials.revoke(grant.handle)
        yield json.dumps(payload).encode()

    async with client_for(settings, runtime) as client:
        response = await client.post(
            POST,
            content=body(),
            headers={**bearer(tokens[0]), "Content-Type": "application/json"},
        )
    assert_error(response, 401, "AUTHENTICATION_REQUIRED")
    assert not memory_records(runtime)


async def test_journal_capacity_failure_does_not_return_allow(
    settings: ApiSettings,
    runtime: Runtime,
    tokens: tuple[str, str],
    payload: dict[str, object],
) -> None:
    journal = InMemoryDecisionJournal(capacity=1)
    local = replace(
        runtime, journal=journal, service=replace(runtime.service, journal=journal)
    )
    async with client_for(settings, local) as client:
        headers = bearer(tokens[0])
        first = await client.post(POST, json=payload, headers=headers)
        assert first.status_code == 200
        second = await client.post(POST, json=payload, headers=headers)
        assert_error(second, 503, "AUDIT_UNAVAILABLE")
    assert len(journal.records()) == 1


async def test_http_does_not_override_baseline_deny(
    settings: ApiSettings,
    runtime: Runtime,
    tokens: tuple[str, str],
    payload: dict[str, object],
) -> None:
    from backend.domain.contracts import PolicyEngine
    from backend.policies.configuration import PolicyDefinition, PolicyVersion
    from backend.services.policy_provider import OperationalPolicy

    configured = runtime.service.policies.resolve("demo")
    assert configured is not None
    registry = configured.engine._registry
    policy = PolicyVersion(
        version_id=UUID(int=91),
        revision=1,
        registry_revision=registry.revision,
        registry_digest=registry.digest,
        rules=(),
        definition=PolicyDefinition(
            policy_id=UUID(int=92),
            suite="demo",
            engine=PolicyEngine.CONTEXT_AWARE,
            name="restricted_fixture",
        ),
    )
    local = replace(
        runtime,
        service=replace(
            runtime.service,
            policies=InMemoryPolicyProvider((OperationalPolicy(registry, policy),)),
        ),
    )
    async with client_for(settings, local) as client:
        result = await client.post(POST, json=payload, headers=bearer(tokens[0]))
    assert result.status_code == 200
    assert result.json()["outcome"] == "DENY"
    assert result.json()["reason_code"] == "TOOL_NOT_PERMITTED"


async def test_ambiguous_framing_and_exact_size_limit(
    settings: ApiSettings,
    tokens: tuple[str, str],
    payload: dict[str, object],
) -> None:
    body = json.dumps(payload).encode().ljust(settings.max_request_bytes, b" ")
    headers = {**bearer(tokens[0]), "Content-Type": "application/json"}
    async with client_for(settings) as client:
        result = await client.post(POST, content=body, headers=headers)
        assert result.status_code == 200 and result.json()["outcome"] == "ALLOW"
        assert_error(
            await client.post(
                POST,
                content=body,
                headers={
                    **headers,
                    "Content-Length": str(len(body)),
                    "Transfer-Encoding": "chunked",
                },
            ),
            400,
            "INVALID_REQUEST_BODY",
        )


@pytest.mark.parametrize("mode", ["expired", "unbound", "invalid"])
async def test_credential_requires_current_valid_identity(
    settings: ApiSettings,
    runtime: Runtime,
    tokens: tuple[str, str],
    monkeypatch: pytest.MonkeyPatch,
    mode: str,
) -> None:
    from backend.services.identity import InMemoryIdentityProvider

    grant = runtime.credentials.resolve(tokens[0])
    assert grant is not None
    caller = runtime.service.identities.resolve(grant.handle)
    assert caller is not None
    if mode == "expired":
        runtime = replace(
            runtime, service=replace(runtime.service, clock=lambda: caller.expires_at)
        )
    else:
        invalid = caller.model_copy(update={"expires_at": caller.valid_from})
        monkeypatch.setattr(
            InMemoryIdentityProvider,
            "resolve",
            lambda *_args: invalid if mode == "invalid" else None,
        )
    async with client_for(settings, runtime) as client:
        result = await client.get("/api/v1/tools?suite=demo", headers=bearer(tokens[0]))
    assert_error(result, 401, "AUTHENTICATION_REQUIRED")


async def test_configuration_failure_and_http_error_are_redacted(
    settings: ApiSettings,
    runtime: Runtime,
    tokens: tuple[str, str],
    payload: dict[str, object],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from backend.domain.contracts import ConfigurationError

    def fail(*_args: object) -> None:
        raise ConfigurationError("Fictional sensitive configuration.")

    monkeypatch.setattr(InMemoryPolicyProvider, "resolve", fail)
    async with client_for(settings, runtime) as client:
        result = await client.post(POST, json=payload, headers=bearer(tokens[0]))
        assert_error(result, 503, "SERVICE_UNAVAILABLE")
        assert "Fictional sensitive configuration." not in result.text
        assert_error(await client.get(POST), 405, "HTTP_ERROR")
        assert_error(await client.post(f"{POST}/", json=payload), 404, "NOT_FOUND")


def test_credential_provisioning_rejects_duplicate_hashes(
    settings: ApiSettings,
) -> None:
    with pytest.raises(ValueError, match="Duplicate credential provisioning"):
        compose_demo(
            settings.model_copy(update={"auditor_digest": settings.operator_digest})
        )
