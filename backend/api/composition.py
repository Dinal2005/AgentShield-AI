"""Construct a fictional, process-local demonstrator using existing services."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import UUID

from backend.api.enterprise import (
    DEMO_PRINCIPALS,
    enterprise_catalogue,
    enterprise_contexts,
)
from backend.api.local_demo import LOCAL_GRANT, LOCAL_PRINCIPAL, LocalDemoSessions
from backend.api.schemas import PolicyMetadata, ToolMetadata
from backend.api.security import BearerStore, CredentialGrant
from backend.api.settings import ApiSettings
from backend.domain.context import (
    ContextProvenance,
    DestinationScope,
    OperationPermission,
    RecipientScope,
    ResourceScope,
    ScopedIdentity,
    TrustedTaskContext,
)
from backend.domain.contracts import OperationType, PolicyEngine
from backend.policies.configuration import PolicyDefinition, PolicyRule, PolicyVersion
from backend.registry.tools import (
    ArgumentKind,
    ArgumentSpec,
    EffectBinding,
    ToolDefinition,
    ToolRegistry,
)
from backend.services.authorisation import AuthorisationService
from backend.services.context_provider import InMemoryContextStore
from backend.services.identity import InMemoryIdentityProvider, VerifiedCaller
from backend.services.journal import InMemoryDecisionJournal, ReadableJournal
from backend.services.policy_provider import InMemoryPolicyProvider, OperationalPolicy

DEMO_TASK_ID = UUID(int=17)


@dataclass(frozen=True, slots=True)
class Runtime:
    """Controlled application dependencies shared by route handlers."""

    service: AuthorisationService
    credentials: BearerStore
    journal: ReadableJournal
    tools: tuple[ToolMetadata, ...]
    policies: tuple[PolicyMetadata, ...]
    enterprise_enabled: bool = False
    demo_comparison_enabled: bool = False
    demo_simulation_enabled: bool = False
    local_demo: LocalDemoSessions | None = None


def demo_catalogue() -> tuple[ToolRegistry, PolicyVersion]:
    """Build the reviewed fictional registry and policy snapshot."""
    tool = ToolDefinition(
        tool_id=UUID(int=11),
        registry_revision=1,
        suite="demo",
        name="read_document",
        description="Review a fictional document.",
        operation=OperationType.READ,
        arguments=(ArgumentSpec(name="document", kind=ArgumentKind.IDENTITY),),
        resources=(EffectBinding(argument="document", namespace="documents"),),
        effects_complete=True,
    )
    registry = ToolRegistry(revision=1, definitions=(tool,))
    version = PolicyVersion(
        version_id=UUID(int=12),
        revision=1,
        registry_revision=registry.revision,
        registry_digest=registry.digest,
        definition=PolicyDefinition(
            policy_id=UUID(int=13),
            suite="demo",
            engine=PolicyEngine.CONTEXT_AWARE,
            name="local_demonstration",
        ),
        rules=(
            PolicyRule(rule_id=UUID(int=14), tool=tool.name, operation=tool.operation),
        ),
    )
    return registry, version


def demo_context(
    index: int, now: datetime, expires: datetime, *, local: bool = False
) -> TrustedTaskContext:
    """Build one fictional principal's reviewed context."""
    principal = LOCAL_PRINCIPAL if local else DEMO_PRINCIPALS[index]
    return TrustedTaskContext(
        context_id=UUID(int=40 + index),
        revision=1,
        task_id=DEMO_TASK_ID,
        principal_id=principal,
        suite="demo",
        purpose="review_fictional_document",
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
        conditions=(),
        provenance=ContextProvenance(
            evidence_id=UUID(int=15), reviewer_id=UUID(int=16), reviewed_at=now
        ),
        valid_from=now,
        expires_at=expires,
    )


def compose_demo(
    settings: ApiSettings,
    *,
    journal: ReadableJournal | None = None,
    snapshots: tuple[TrustedTaskContext, ...] | None = None,
) -> Runtime:
    """Provision local identities and load frozen demonstration context."""
    now = datetime.now(UTC)
    expires = now + timedelta(hours=8)
    catalogues = [demo_catalogue()]
    if settings.enterprise_enabled:
        registry, _, contextual = enterprise_catalogue()
        catalogues.append((registry, contextual))
    suites = frozenset(version.definition.suite for _, version in catalogues)
    contexts = InMemoryContextStore(frozenset())
    identities: dict[UUID, VerifiedCaller] = {}
    entries: list[tuple[str, CredentialGrant]] = []
    for index, digest in enumerate((settings.operator_digest, settings.auditor_digest)):
        if digest is None:
            continue
        principal, handle = DEMO_PRINCIPALS[index], UUID(int=30 + index)
        identities[handle] = VerifiedCaller(
            principal_id=principal,
            authority="local_demo",
            suites=suites,
            valid_from=now,
            expires_at=expires,
        )
        entries.append((digest, CredentialGrant(handle, audit=index == 1)))
        if snapshots is None:
            contexts.provision(demo_context(index, now, expires))
            if settings.enterprise_enabled:
                for snapshot in enterprise_contexts(principal, now):
                    contexts.provision(snapshot)
    local_demo = None
    if settings.local_demo_enabled:
        local_demo = LocalDemoSessions(settings.local_demo_origin)
        identities[LOCAL_GRANT.handle] = VerifiedCaller(
            principal_id=LOCAL_PRINCIPAL,
            authority="local_assessor",
            suites=suites,
            valid_from=now,
            expires_at=expires,
        )
        contexts.provision(demo_context(2, now, expires, local=True))
        if settings.enterprise_enabled:
            for snapshot in enterprise_contexts(LOCAL_PRINCIPAL, now):
                contexts.provision(snapshot)
    if snapshots is not None:
        for snapshot in snapshots:
            contexts.provision(snapshot)
    journal = journal if journal is not None else InMemoryDecisionJournal()
    service = AuthorisationService(
        InMemoryIdentityProvider(identities),
        contexts.reader(),
        InMemoryPolicyProvider(
            tuple(
                OperationalPolicy(registry, version) for registry, version in catalogues
            )
        ),
        journal,
    )
    return Runtime(
        service,
        BearerStore(tuple(entries)),
        journal,
        tuple(
            ToolMetadata(
                tool=tool.name, suite=tool.suite, registry_revision=registry.revision
            )
            for registry, _ in catalogues
            for tool in registry.definitions
        ),
        tuple(
            PolicyMetadata(
                policy_id=version.definition.policy_id,
                suite=version.definition.suite,
                engine=version.definition.engine,
                policy_version=version.version_id,
                revision=version.revision,
                active=True,
                configuration_digest=version.digest,
            )
            for _, version in catalogues
        ),
        settings.enterprise_enabled,
        settings.demo_comparison_enabled,
        settings.demo_simulation_enabled,
        local_demo,
    )
