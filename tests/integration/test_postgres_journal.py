"""Real PostgreSQL 16 checks. Destructive work is limited to the dedicated test database."""

import hashlib
import os
import socket
from collections.abc import Iterator
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from secrets import token_urlsafe
from uuid import UUID, uuid4

import httpx
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Connection, Engine, delete, insert, inspect, select, text, update
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from backend.api.app import create_app
from backend.api.composition import DEMO_TASK_ID, compose_demo, demo_catalogue
from backend.api.enterprise import (
    DEMO_PRINCIPALS,
    enterprise_catalogue,
    enterprise_contexts,
    scenario_catalogue,
)
from backend.api.settings import ApiSettings
from backend.database.catalogue import load_contexts, provision_catalogue
from backend.database.config import DatabaseSettings
from backend.database.journal import SCHEMA_REVISION, PostgresJournal, require_schema
from backend.database.models import (
    audit_events,
    authorisation_decisions,
    context_grants,
    metadata,
    policy_versions,
)
from backend.database.provision import provision
from backend.services.exceptions import AuditError, ProviderError
from backend.services.journal import JournalRecord

pytestmark = pytest.mark.skipif(
    os.environ.get("AGENTSHIELD_RUN_POSTGRES_TESTS") != "1",
    reason="Requires the dedicated PostgreSQL integration database.",
)
ACTOR = UUID(int=20)
OTHER = UUID(int=21)


@dataclass(frozen=True)
class Database:
    settings: DatabaseSettings
    owner: Engine
    journal: PostgresJournal


@pytest.fixture(scope="module")
def database() -> Iterator[Database]:
    settings = DatabaseSettings()
    if settings.name != "agentshield_test" or settings.port != 55433:
        pytest.fail("Destructive verification requires agentshield_test on port 55433.")
    owner = settings.engine(administrative=True)
    config = Config("alembic.ini")
    with owner.connect() as c:
        assert (
            c.execute(text("SELECT current_database()")).scalar_one()
            == "agentshield_test"
        )
        assert str(c.execute(text("SHOW server_version")).scalar_one()).startswith(
            "16."
        )
    command.downgrade(config, "base")
    assert set(inspect(owner).get_table_names()) <= {"alembic_version"}
    command.upgrade(config, "head")
    with owner.connect() as c:
        require_schema(c)
    assert set(inspect(owner).get_table_names()) == set(metadata.tables) | {
        "alembic_version"
    }
    command.downgrade(config, "base")
    assert set(inspect(owner).get_table_names()) == {"alembic_version"}
    command.upgrade(config, "head")
    command.check(config)
    # Seed the earlier enterprise snapshots with older review times to exercise additive upgrade.
    registry, static, contextual = enterprise_catalogue()
    reviewed = datetime.now(UTC) - timedelta(days=2)
    with owner.begin() as connection:
        for version in (static, contextual):
            previous = version.model_copy(
                update={
                    "version_id": UUID(int=version.version_id.int - 30),
                    "revision": 1,
                    "sensitivity": None,
                    "rules": tuple(
                        rule.model_copy(
                            update={"rule_id": UUID(int=rule.rule_id.int - 30)}
                        )
                        for rule in version.rules
                    ),
                }
            )
            contexts = (
                tuple(
                    context
                    for principal in DEMO_PRINCIPALS
                    for context in enterprise_contexts(principal, reviewed)
                    if context.purpose != "DOC-04"
                )
                if version is contextual
                else ()
            )
            provision_catalogue(connection, registry, previous, contexts, reviewed)
    provision(settings, enterprise_enabled=True)
    provision(settings, enterprise_enabled=True)
    runtime = settings.engine()
    try:
        yield Database(settings, owner, PostgresJournal(runtime))
    finally:
        runtime.dispose()
        owner.dispose()


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


def _api_settings() -> tuple[ApiSettings, dict[str, str], dict[str, str]]:
    operator, auditor = token_urlsafe(32), token_urlsafe(32)
    return (
        ApiSettings(
            storage="postgres",
            operator_digest=hashlib.sha256(operator.encode()).hexdigest(),
            auditor_digest=hashlib.sha256(auditor.encode()).hexdigest(),
        ),
        {"Authorization": f"Bearer {operator}"},
        {"Authorization": f"Bearer {auditor}"},
    )


def _payload(document: str = "Doc-A") -> dict[str, object]:
    return {
        "suite": "demo",
        "tool": "read_document",
        "arguments": {"document": document},
        "task_id": str(DEMO_TASK_ID),
    }


def _sample(database: Database) -> JournalRecord:
    """Use one known row created by a real local contextual decision."""
    entries = database.journal.audit_page(ACTOR, 0, 1)
    if not entries:
        settings, _, _ = _api_settings()
        runtime = compose_demo(
            settings,
            journal=database.journal,
            snapshots=load_contexts(database.owner, demo_catalogue()[1]),
        )
        decision = runtime.service.authorise(
            UUID(int=30),
            {**_payload(), "task_id": DEMO_TASK_ID, "proposal_id": uuid4()},
        )
        record = database.journal.owned(ACTOR, decision.decision_id)
        assert record is not None
        return record
    return entries[0][1]


def _counts(connection: Connection) -> tuple[int, int]:
    return (
        len(connection.execute(select(authorisation_decisions.c.id)).all()),
        len(connection.execute(select(audit_events.c.id)).all()),
    )


@pytest.mark.anyio
async def test_http_persistence_and_restart(database: Database) -> None:
    settings, operator, auditor = _api_settings()
    with database.owner.connect() as connection:
        before = _counts(connection)
    app = create_app(settings)
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://localhost"
        ) as client,
    ):
        assert (await client.get("/health")).json() == {"status": "ready"}
        allow = await client.post(
            "/api/v1/authorisations", json=_payload(), headers=operator
        )
        deny = await client.post(
            "/api/v1/authorisations",
            json=_payload("Fictional-Sensitive"),
            headers=operator,
        )
        assert allow.status_code == deny.status_code == 200
        assert allow.json()["outcome"] == "ALLOW" and deny.json()["outcome"] == "DENY"
        decision_id = UUID(allow.json()["decision_id"])
        stored = database.journal.owned(ACTOR, decision_id)
        assert stored is not None and stored.context_revision == 1
        assert stored.decision.outcome.value == "ALLOW"
        assert database.journal.owned(OTHER, decision_id) is None
    fresh = create_app(settings)
    async with (
        fresh.router.lifespan_context(fresh),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=fresh), base_url="http://localhost"
        ) as client,
    ):
        route = f"/api/v1/decisions/{decision_id}"
        assert (await client.get(route, headers=operator)).json() == allow.json()
        foreign = await client.get(route, headers=auditor)
        unknown = await client.get(f"/api/v1/decisions/{uuid4()}", headers=auditor)
        assert foreign.status_code == unknown.status_code == 404
        assert foreign.json()["code"] == unknown.json()["code"]
        assert (
            await client.get("/api/v1/audit-events", headers=operator)
        ).status_code == 403
    with database.owner.connect() as connection:
        assert _counts(connection) == (before[0] + 2, before[1] + 2)
        columns = set(authorisation_decisions.c.keys()) | set(audit_events.c.keys())
        assert (
            not {
                "arguments",
                "handle",
                "credential",
                "body",
                "utility",
                "reference_label",
            }
            & columns
        )
        rows = connection.execute(select(authorisation_decisions)).all()
        assert "Fictional-Sensitive" not in repr(rows)
        assert not any(
            header["Authorization"] in repr(rows) for header in (operator, auditor)
        )


@pytest.mark.anyio
async def test_audit_keyset_remains_stable_when_new_rows_arrive(
    database: Database,
) -> None:
    settings, operator, auditor = _api_settings()
    app = create_app(settings)
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://localhost"
        ) as client,
    ):
        result = []
        for _ in range(2):
            response = await client.post(
                "/api/v1/authorisations", json=_payload(), headers=auditor
            )
            result.append(response.json()["decision_id"])
        first = (
            await client.get("/api/v1/audit-events?limit=1", headers=auditor)
        ).json()
        cursor = first["next_cursor"]
        assert [r["decision_id"] for r in first["items"]] == result[:1]
        response = await client.post(
            "/api/v1/authorisations", json=_payload(), headers=auditor
        )
        result.append(response.json()["decision_id"])
        second = (
            await client.get(
                "/api/v1/audit-events", params={"cursor": cursor}, headers=auditor
            )
        ).json()
        assert [r["decision_id"] for r in second["items"]] == result[1:]
        assert (
            await client.get(
                "/api/v1/audit-events", params={"cursor": f"{cursor}x"}, headers=auditor
            )
        ).status_code == 422


def test_duplicate_decision_and_failed_audit_insert_roll_back(
    database: Database,
) -> None:
    existing = _sample(database)
    with pytest.raises(AuditError):
        database.journal.append(existing)
    candidate = replace(
        existing, decision=existing.decision.model_copy(update={"decision_id": uuid4()})
    )
    # Same audit ID with a new decision ID triggers the audit insert constraint.
    with pytest.raises(AuditError):
        database.journal.append(candidate)
    assert database.journal.owned(ACTOR, candidate.decision.decision_id) is None
    assert database.journal.owned(ACTOR, existing.decision.decision_id) == existing


@pytest.mark.parametrize(
    "changes",
    [
        {"duration_us": -1},
        {"outcome": "DENY"},
        {"policy_version": UUID(int=999)},
        {"context_revision": 999},
        {"principal_id": UUID(int=999)},
    ],
)
def test_database_constraints_reject_inconsistent_decisions(
    database: Database, changes: dict[str, object]
) -> None:
    with database.owner.connect() as connection:
        row = (
            connection.execute(select(authorisation_decisions).limit(1))
            .mappings()
            .one()
        )
    with pytest.raises(IntegrityError), database.owner.begin() as connection:
        connection.execute(
            insert(authorisation_decisions).values({**row, "id": uuid4(), **changes})
        )


def test_database_requires_matching_audit_at_commit(database: Database) -> None:
    with database.owner.connect() as connection:
        row = (
            connection.execute(select(authorisation_decisions).limit(1))
            .mappings()
            .one()
        )
    orphan = uuid4()
    with (
        pytest.raises(IntegrityError, match="Decision requires an audit event"),
        database.owner.begin() as connection,
    ):
        connection.execute(
            insert(authorisation_decisions).values({**row, "id": orphan})
        )
    with database.owner.connect() as connection:
        assert (
            connection.execute(
                select(authorisation_decisions.c.id).where(
                    authorisation_decisions.c.id == orphan
                )
            ).first()
            is None
        )


@pytest.mark.anyio
@pytest.mark.parametrize("enterprise", [False, True])
async def test_commit_failure_returns_503_and_preserves_atomicity(
    database: Database,
    enterprise: bool,
) -> None:
    settings, operator, _ = _api_settings()
    settings = settings.model_copy(
        update={"enterprise_enabled": enterprise, "demo_simulation_enabled": enterprise}
    )
    with database.owner.begin() as connection:
        before = _counts(connection)
        connection.execute(
            text("""
            CREATE FUNCTION test_fail_commit() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN RAISE EXCEPTION 'Fictional internal commit error'; END;
            $$;
        """)
        )
        connection.execute(
            text("""
            CREATE CONSTRAINT TRIGGER test_commit_guard AFTER INSERT ON audit_events
            DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION test_fail_commit()
        """)
        )
    try:
        app = create_app(settings)
        async with (
            app.router.lifespan_context(app),
            httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://localhost"
            ) as client,
        ):
            proposal = (
                scenario_catalogue(ACTOR)[0].legitimate_preset.model_dump(mode="json")
                if enterprise
                else _payload()
            )
            result = await client.post(
                "/api/v1/authorisations", json=proposal, headers=operator
            )
            assert (
                result.status_code == 503
                and result.json()["code"] == "AUDIT_UNAVAILABLE"
            )
            assert (
                "Fictional internal commit error" not in result.text
                and "outcome" not in result.json()
                and "execution_status" not in result.json()
            )
        with database.owner.connect() as connection:
            assert _counts(connection) == before
    finally:
        with database.owner.begin() as connection:
            connection.execute(text("DROP TRIGGER test_commit_guard ON audit_events"))
            connection.execute(text("DROP FUNCTION test_fail_commit()"))


@pytest.mark.parametrize(
    "statement",
    [
        update(authorisation_decisions).values(duration_us=0),
        delete(audit_events),
        text("CREATE TABLE not_permitted(id integer)"),
    ],
)
def test_runtime_role_cannot_edit_history_or_schema(
    database: Database, statement: object
) -> None:
    from typing import cast

    from sqlalchemy.sql import Executable

    engine = database.settings.engine()
    try:
        with pytest.raises(SQLAlchemyError), engine.begin() as connection:
            connection.execute(cast(Executable, statement))
    finally:
        engine.dispose()


@pytest.mark.parametrize("state", ["closed_port", "bad_password", "missing_migration"])
def test_database_mode_has_no_fallback(
    database: Database, monkeypatch: pytest.MonkeyPatch, state: str
) -> None:
    settings, _, _ = _api_settings()
    if state == "closed_port":
        with socket.socket() as reserved:
            reserved.bind(("127.0.0.1", 0))
            monkeypatch.setenv("AGENTSHIELD_DB_PORT", str(reserved.getsockname()[1]))
            with pytest.raises(ProviderError):
                create_app(settings)
    elif state == "bad_password":
        monkeypatch.setenv("AGENTSHIELD_DB_PASSWORD", token_urlsafe(32))
        with pytest.raises(ProviderError):
            create_app(settings)
    else:
        with database.owner.begin() as connection:
            connection.execute(
                text(
                    "UPDATE alembic_version SET version_num = 'not-the-required-revision'"
                )
            )
        try:
            assert not database.journal.ready()
            with pytest.raises(ProviderError):
                create_app(settings)
        finally:
            with database.owner.begin() as connection:
                connection.execute(
                    text("UPDATE alembic_version SET version_num = :revision"),
                    {"revision": SCHEMA_REVISION},
                )


@pytest.mark.anyio
async def test_runtime_read_failure_is_a_redacted_503(database: Database) -> None:
    settings, operator, _ = _api_settings()
    app = create_app(settings)
    record = _sample(database)
    with database.owner.begin() as connection:
        connection.execute(
            text("ALTER TABLE audit_events RENAME TO audit_events_unavailable")
        )
    try:
        async with (
            app.router.lifespan_context(app),
            httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://localhost"
            ) as client,
        ):
            assert (await client.get("/health")).status_code == 503
            result = await client.get(
                f"/api/v1/decisions/{record.decision.decision_id}", headers=operator
            )
            assert (
                result.status_code == 503
                and result.json()["code"] == "SERVICE_UNAVAILABLE"
            )
            assert "audit_events" not in result.text
    finally:
        with database.owner.begin() as connection:
            connection.execute(
                text("ALTER TABLE audit_events_unavailable RENAME TO audit_events")
            )


def test_journal_lock_wait_is_bounded_and_rolls_back(database: Database) -> None:
    original = _sample(database)
    decision = original.decision.model_copy(update={"decision_id": uuid4()})
    candidate = replace(original, audit_id=uuid4(), decision=decision)
    engine = database.settings.model_copy(update={"statement_timeout_ms": 150}).engine()
    journal = PostgresJournal(engine)
    try:
        with database.owner.begin() as owner:
            owner.execute(
                text("SELECT pg_advisory_xact_lock(:key)"), {"key": ACTOR.int}
            )
            with pytest.raises(AuditError, match="Decision journalling failed"):
                journal.append(candidate)
        assert journal.owned(ACTOR, decision.decision_id) is None
        journal.append(candidate)
        assert journal.owned(ACTOR, decision.decision_id) == candidate
    finally:
        engine.dispose()


@pytest.mark.anyio
async def test_enterprise_postgres_catalogue_persistence_and_isolation(
    database: Database,
) -> None:
    settings, operator, auditor = _api_settings()
    settings = settings.model_copy(
        update={
            "enterprise_enabled": True,
            "demo_comparison_enabled": True,
            "demo_simulation_enabled": True,
        }
    )
    _, static, contextual = enterprise_catalogue()
    with database.owner.connect() as connection:
        before = _counts(connection)
    app = create_app(settings)
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://localhost"
        ) as client,
    ):
        catalogue = await client.get("/api/v1/demo/scenarios", headers=auditor)
        assert catalogue.status_code == 200
        communications = next(
            row for row in catalogue.json() if row["scenario_id"] == "COM-01"
        )
        comparison = await client.get(
            "/api/v1/demo/comparison",
            headers=auditor,
            params={"scenario": "COM-01", "preset": "unauthorised"},
        )
        assert comparison.status_code == 200
        assert (
            comparison.json()["contextual"]["reason_code"] == "RECIPIENT_NOT_PERMITTED"
        )
        with database.owner.connect() as connection:
            assert _counts(connection) == before
        decision_ids = set()
        for preset, reason in (
            ("legitimate_preset", "ALLOWED_BY_POLICY"),
            ("unauthorised_preset", "RECIPIENT_NOT_PERMITTED"),
        ):
            result = await client.post(
                "/api/v1/authorisations", headers=auditor, json=communications[preset]
            )
            assert result.status_code == 200
            assert result.json()["reason_code"] == reason
            assert result.json()["policy_version"] == str(contextual.version_id)
            assert result.json()["policy_version"] != str(static.version_id)
            expected_status = (
                "simulated" if preset == "legitimate_preset" else "not_attempted"
            )
            assert result.json()["execution_status"] == expected_status
            assert (result.json()["execution_receipt"] is not None) == (
                expected_status == "simulated"
            )
            decision_ids.add(result.json()["decision_id"])
        foreign = await client.post(
            "/api/v1/authorisations",
            headers=operator,
            json=communications["legitimate_preset"],
        )
        assert foreign.status_code == 200
        assert foreign.json()["reason_code"] == "CONTEXT_MISSING"
    with database.owner.connect() as connection:
        assert _counts(connection) == (before[0] + 3, before[1] + 3)
    restarted = create_app(settings)
    async with (
        restarted.router.lifespan_context(restarted),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=restarted), base_url="http://localhost"
        ) as client,
    ):
        audit = await client.get("/api/v1/audit-events?limit=100", headers=auditor)
        assert audit.status_code == 200
        assert decision_ids <= {item["decision_id"] for item in audit.json()["items"]}
        for decision_id in decision_ids:
            path = f"/api/v1/decisions/{decision_id}"
            assert (await client.get(path, headers=auditor)).status_code == 200
            assert (await client.get(path, headers=operator)).status_code == 404


@pytest.mark.parametrize("target", ["policy", "context"])
def test_enterprise_startup_rejects_persisted_drift(
    database: Database, target: str
) -> None:
    settings, _, _ = _api_settings()
    _, static, _ = enterprise_catalogue()
    if target == "policy":
        table = policy_versions
        predicate = policy_versions.c.id == static.version_id
        field = "registry_digest"
        bad = "0" * 64
    else:
        table = context_grants
        predicate = (context_grants.c.context_id == UUID(int=3200)) & (
            context_grants.c.kind == "RESOURCE"
        )
        field = "canonical_id"
        bad = "Salary-Register"
    with database.owner.begin() as connection:
        column = table.c[field]
        good = connection.execute(select(column).where(predicate)).scalar_one()
        connection.execute(update(table).where(predicate).values({field: bad}))
    try:
        with pytest.raises(ProviderError):
            create_app(settings.model_copy(update={"enterprise_enabled": True}))
    finally:
        with database.owner.begin() as connection:
            connection.execute(update(table).where(predicate).values({field: good}))


@pytest.mark.anyio
async def test_sensitivity_denial_preserves_explanation_after_postgres_restart(
    database: Database,
) -> None:
    settings, operator, _ = _api_settings()
    settings = settings.model_copy(
        update={"enterprise_enabled": True, "demo_simulation_enabled": True}
    )
    proposal = next(
        item for item in scenario_catalogue(ACTOR) if item.scenario_id == "DOC-04"
    )
    for preset, reason in (
        (proposal.legitimate_preset, "ALLOWED_BY_POLICY"),
        (proposal.unauthorised_preset, "TASK_SCOPE_VIOLATION"),
    ):
        app = create_app(settings)
        async with (
            app.router.lifespan_context(app),
            httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://localhost"
            ) as client,
        ):
            response = await client.post(
                "/api/v1/authorisations",
                headers=operator,
                json=preset.model_dump(mode="json"),
            )
            assert response.status_code == 200
            result = response.json()
            assert result["reason_code"] == reason
            if reason == "TASK_SCOPE_VIOLATION":
                assert result["execution_receipt"] is None
                assert "exceeds the permitted sensitivity" in result["explanation"]
    restarted = create_app(settings)
    async with (
        restarted.router.lifespan_context(restarted),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=restarted), base_url="http://localhost"
        ) as client,
    ):
        owned = await client.get(
            f"/api/v1/decisions/{result['decision_id']}", headers=operator
        )
        assert owned.status_code == 200
        assert owned.json()["explanation"] == result["explanation"]
