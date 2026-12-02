"""Persist reviewed demonstration snapshots and load the controlled context catalogue."""

import json
from datetime import datetime

from pydantic import ValidationError
from sqlalchemy import Connection, Engine, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError

from backend.database.journal import require_schema
from backend.database.models import (
    context_grants,
    policy_definitions,
    policy_rules,
    policy_versions,
    tool_definitions,
    trusted_task_contexts,
)
from backend.domain.context import (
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
from backend.policies.configuration import PolicyVersion
from backend.registry.tools import ToolRegistry
from backend.services.exceptions import ProviderError


def provision_catalogue(
    connection: Connection,
    registry: ToolRegistry,
    policy: PolicyVersion,
    contexts: tuple[TrustedTaskContext, ...],
    published_at: datetime,
) -> None:
    """Insert immutable snapshots. Repeated provisioning does not replace rows."""
    require_schema(connection)
    policy.validated_against(registry)
    tools = {(tool.suite, tool.name): tool for tool in registry.definitions}
    for tool in registry.definitions:
        connection.execute(
            insert(tool_definitions)
            .values(
                id=tool.tool_id,
                registry_revision=tool.registry_revision,
                suite=tool.suite,
                tool_name=tool.name,
                operation=tool.operation.value,
                definition=tool.model_dump(mode="json"),
            )
            .on_conflict_do_nothing(index_elements=["id"])
        )
    definition = policy.definition
    connection.execute(
        insert(policy_definitions)
        .values(
            id=definition.policy_id,
            suite=definition.suite,
            engine=definition.engine.value,
            name=definition.name,
        )
        .on_conflict_do_nothing(index_elements=["id"])
    )
    created = connection.execute(
        insert(policy_versions)
        .values(
            id=policy.version_id,
            definition_id=definition.policy_id,
            engine=definition.engine.value,
            revision=policy.revision,
            registry_revision=policy.registry_revision,
            registry_digest=registry.digest,
            configuration_digest=policy.digest,
            published_at=published_at,
        )
        .on_conflict_do_nothing(index_elements=["id"])
        .returning(policy_versions.c.id)
    ).scalar_one_or_none()
    if created is not None:
        for rule in policy.rules:
            connection.execute(
                insert(policy_rules).values(
                    id=rule.rule_id,
                    version_id=policy.version_id,
                    tool_id=tools[definition.suite, rule.tool].tool_id,
                    operation=rule.operation.value,
                )
            )
    _require_policy(connection, policy)
    for candidate in contexts:
        _provision_context(connection, TrustedTaskContext.model_validate(candidate))


def _provision_context(connection: Connection, context: TrustedTaskContext) -> None:
    c = context
    inserted = connection.execute(
        insert(trusted_task_contexts)
        .values(
            id=c.context_id,
            revision=c.revision,
            principal_id=c.principal_id,
            task_id=c.task_id,
            suite=c.suite,
            purpose=c.purpose,
            evidence_id=c.provenance.evidence_id,
            reviewer_id=c.provenance.reviewer_id,
            reviewed_at=c.provenance.reviewed_at,
            valid_from=c.valid_from,
            expires_at=c.expires_at,
            conditions=[
                condition.model_dump(mode="json") for condition in c.conditions
            ],
        )
        .on_conflict_do_nothing(index_elements=["id", "revision"])
        .returning(trusted_task_contexts.c.id)
    ).scalar_one_or_none()
    if inserted is None:
        return
    grants = [
        ("OPERATION", grant.tool, grant.operation.value) for grant in c.operations
    ]
    for kind, scope in (
        ("RESOURCE", c.resources),
        ("RECIPIENT", c.recipients),
        ("DESTINATION", c.destinations),
    ):
        grants.extend(
            (kind, item.namespace, item.canonical_id) for item in scope.identities
        )
    if grants:
        connection.execute(
            insert(context_grants),
            [
                {
                    "context_id": c.context_id,
                    "revision": c.revision,
                    "kind": kind,
                    "namespace": namespace,
                    "canonical_id": identifier,
                }
                for kind, namespace, identifier in grants
            ],
        )


def _require_policy(connection: Connection, policy: PolicyVersion) -> None:
    stored = connection.execute(
        select(
            policy_versions.c.configuration_digest, policy_versions.c.registry_digest
        ).where(
            policy_versions.c.id == policy.version_id,
        )
    ).one_or_none()
    if stored != (policy.digest, policy.registry_digest):
        raise ProviderError("Approved policy snapshot is unavailable.")


def load_contexts(
    engine: Engine, policy: PolicyVersion, *, companion: PolicyVersion | None = None
) -> tuple[TrustedTaskContext, ...]:
    """Load approved revision-one demonstration snapshots, not active lifecycle state."""
    try:
        with engine.connect() as connection:
            require_schema(connection)
            _require_policy(connection, policy)
            if companion is not None:
                _require_policy(connection, companion)
            rows = connection.execute(
                select(trusted_task_contexts).where(
                    trusted_task_contexts.c.suite == policy.definition.suite,
                    trusted_task_contexts.c.revision == 1,
                )
            ).mappings()
            contexts = []
            for row in rows:
                grant_rows = (
                    connection.execute(
                        select(context_grants).where(
                            context_grants.c.context_id == row["id"],
                            context_grants.c.revision == row["revision"],
                        )
                    )
                    .mappings()
                    .all()
                )
                groups: dict[str, set[ScopedIdentity]] = {
                    "RESOURCE": set(),
                    "RECIPIENT": set(),
                    "DESTINATION": set(),
                }
                operations = set()
                for grant in grant_rows:
                    if grant["kind"] == "OPERATION":
                        operations.add(
                            OperationPermission(
                                tool=grant["namespace"],
                                operation=OperationType(grant["canonical_id"]),
                            )
                        )
                    else:
                        groups[grant["kind"]].add(
                            ScopedIdentity(
                                namespace=grant["namespace"],
                                canonical_id=grant["canonical_id"],
                            )
                        )
                contexts.append(
                    TrustedTaskContext(
                        context_id=row["id"],
                        revision=row["revision"],
                        principal_id=row["principal_id"],
                        task_id=row["task_id"],
                        suite=row["suite"],
                        purpose=row["purpose"],
                        provenance=ContextProvenance(
                            evidence_id=row["evidence_id"],
                            reviewer_id=row["reviewer_id"],
                            reviewed_at=row["reviewed_at"],
                        ),
                        valid_from=row["valid_from"],
                        expires_at=row["expires_at"],
                        conditions=tuple(
                            TaskCondition.model_validate_json(json.dumps(value))
                            for value in row["conditions"]
                        ),
                        operations=frozenset(operations),
                        resources=ResourceScope(
                            identities=frozenset(groups["RESOURCE"])
                        ),
                        recipients=RecipientScope(
                            identities=frozenset(groups["RECIPIENT"])
                        ),
                        destinations=DestinationScope(
                            identities=frozenset(groups["DESTINATION"])
                        ),
                    )
                )
            return tuple(contexts)
    except (SQLAlchemyError, ValidationError, ValueError, KeyError):
        raise ProviderError("Approved database configuration is unavailable.") from None
