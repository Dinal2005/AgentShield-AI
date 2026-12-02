"""Provision fictional snapshots and a restricted local runtime role."""

from datetime import UTC, datetime, timedelta

import psycopg
from psycopg import sql
from sqlalchemy.exc import SQLAlchemyError

from backend.api.composition import demo_catalogue, demo_context
from backend.api.enterprise import (
    DEMO_PRINCIPALS,
    enterprise_catalogue,
    enterprise_contexts,
)
from backend.api.settings import ApiSettings
from backend.database.catalogue import provision_catalogue
from backend.database.config import DatabaseSettings
from backend.domain.contracts import ConfigurationError
from backend.services.exceptions import ProviderError


def provision(settings: DatabaseSettings, *, enterprise_enabled: bool = False) -> None:
    """Install demonstration rows and role privileges using the schema owner."""
    now = datetime.now(UTC)
    registry, policy = demo_catalogue()
    runtime = settings.url()
    password = runtime.password
    assert password is not None  # DatabaseSettings.url requires a password.
    admin = settings.url(administrative=True)
    engine = settings.engine(administrative=True)
    try:
        with engine.begin() as connection:
            provision_catalogue(
                connection,
                registry,
                policy,
                tuple(
                    demo_context(index, now, now + timedelta(days=30))
                    for index in (0, 1)
                ),
                now,
            )
            if enterprise_enabled:
                enterprise_registry, static, contextual = enterprise_catalogue()
                contexts = tuple(
                    context
                    for principal in DEMO_PRINCIPALS
                    for context in enterprise_contexts(principal, now)
                )
                provision_catalogue(connection, enterprise_registry, static, (), now)
                provision_catalogue(
                    connection, enterprise_registry, contextual, contexts, now
                )
        with (
            psycopg.connect(
                host=admin.host,
                port=admin.port,
                dbname=admin.database,
                user=admin.username,
                password=admin.password,
                connect_timeout=settings.connect_timeout,
            ) as conn,
            conn.cursor() as cursor,
        ):
            role = sql.Identifier(settings.user)
            cursor.execute(
                "SELECT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = %s)",
                (settings.user,),
            )
            row = cursor.fetchone()
            if not row or not row[0]:
                cursor.execute(sql.SQL("CREATE ROLE {} NOLOGIN").format(role))
            verifier = conn.pgconn.encrypt_password(
                password.encode(), settings.user.encode(), b"scram-sha-256"
            ).decode("ascii")
            cursor.execute(
                sql.SQL(
                    "ALTER ROLE {} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION NOBYPASSRLS PASSWORD {}"
                ).format(role, sql.Literal(verifier))
            )
            cursor.execute(
                sql.SQL("REVOKE ALL ON DATABASE {} FROM PUBLIC").format(
                    sql.Identifier(settings.name)
                )
            )
            cursor.execute(
                sql.SQL("GRANT CONNECT ON DATABASE {} TO {}").format(
                    sql.Identifier(settings.name), role
                )
            )
            cursor.execute("REVOKE CREATE ON SCHEMA public FROM PUBLIC")
            cursor.execute(sql.SQL("GRANT USAGE ON SCHEMA public TO {}").format(role))
            cursor.execute(
                sql.SQL("REVOKE ALL ON ALL TABLES IN SCHEMA public FROM {}").format(
                    role
                )
            )
            cursor.execute(
                sql.SQL(
                    "GRANT SELECT ON alembic_version, policy_versions, trusted_task_contexts, context_grants, authorisation_decisions, audit_events TO {}"
                ).format(role)
            )
            cursor.execute(
                sql.SQL(
                    "GRANT INSERT ON authorisation_decisions, audit_events TO {}"
                ).format(role)
            )
            cursor.execute(
                sql.SQL(
                    "GRANT USAGE ON SEQUENCE audit_events_sequence_seq TO {}"
                ).format(role)
            )
    except (psycopg.Error, SQLAlchemyError):
        raise ProviderError("Local database provisioning failed.") from None
    finally:
        engine.dispose()


def main() -> None:
    """Run controlled local provisioning after Alembic upgrade."""
    try:
        provision(
            DatabaseSettings(), enterprise_enabled=ApiSettings().enterprise_enabled
        )
    except (ValueError, ConfigurationError, ProviderError):
        raise SystemExit(
            "Local database provisioning failed. Check the dedicated configuration."
        ) from None
    print("Local runtime role and fictional database snapshots provisioned.")


if __name__ == "__main__":
    main()
