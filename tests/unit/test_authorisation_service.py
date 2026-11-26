"""Synthetic verification of the operational service and local adapters."""

from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from threading import Event
from uuid import UUID

import pytest
from pydantic import ValidationError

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
from backend.domain.contracts import (
    ArgumentValidationError,
    ConfigurationError,
    DecisionOutcome,
    OperationType,
    PolicyEngine,
    ProposalValidationError,
)
from backend.domain.decisions import DecisionReason
from backend.policies.configuration import PolicyDefinition, PolicyRule, PolicyVersion
from backend.policies.context_aware import ContextAwarePolicyEngine
from backend.registry.tools import ToolRegistry
from backend.services.authorisation import AuthorisationService
from backend.services.context_provider import (
    ConditionObservation,
    ContextSnapshot,
    InMemoryContextStore,
)
from backend.services.exceptions import AuditError, IdentityError, ProviderError
from backend.services.identity import InMemoryIdentityProvider, VerifiedCaller
from backend.services.journal import InMemoryDecisionJournal, JournalRecord
from backend.services.policy_provider import InMemoryPolicyProvider, OperationalPolicy

NOW = datetime(2026, 11, 26, 12, tzinfo=UTC)
BEFORE = NOW - timedelta(hours=1)
AFTER = NOW + timedelta(hours=1)
HANDLE, OTHER_HANDLE, PRINCIPAL, OTHER_PRINCIPAL, TASK, CONTEXT, SOURCE = (
    UUID(int=i) for i in range(101, 108)
)


@pytest.fixture
def controlled_context() -> TrustedTaskContext:
    return TrustedTaskContext(
        context_id=CONTEXT,
        revision=1,
        task_id=TASK,
        principal_id=PRINCIPAL,
        suite="demo",
        purpose="read_reviewed_document",
        valid_from=BEFORE,
        expires_at=AFTER,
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
            evidence_id=UUID(int=108), reviewer_id=UUID(int=109), reviewed_at=BEFORE
        ),
    )


@pytest.fixture
def observation() -> ConditionObservation:
    return ConditionObservation(
        name="reviewed",
        value=True,
        context_id=CONTEXT,
        revision=1,
        source_id=SOURCE,
        observed_at=NOW,
        expires_at=AFTER,
    )


@pytest.fixture
def runtime_policy(registry: ToolRegistry) -> tuple[ToolRegistry, PolicyVersion]:
    definition = registry.definitions[0].model_copy(update={"effects_complete": True})
    catalogue = ToolRegistry(revision=registry.revision, definitions=(definition,))
    version = PolicyVersion(
        version_id=UUID(int=110),
        revision=1,
        registry_revision=catalogue.revision,
        registry_digest=catalogue.digest,
        definition=PolicyDefinition(
            policy_id=UUID(int=111),
            suite="demo",
            engine=PolicyEngine.CONTEXT_AWARE,
            name="controlled_demo",
        ),
        rules=(
            PolicyRule(
                rule_id=UUID(int=112),
                tool="read_document",
                operation=OperationType.READ,
            ),
        ),
    )
    return catalogue, version


@dataclass
class Setup:
    """Keep administrative setup separate from ordinary service calls."""

    service: AuthorisationService
    store: InMemoryContextStore
    journal: InMemoryDecisionJournal
    payload: dict[str, object]


@pytest.fixture
def setup(runtime_policy: tuple[ToolRegistry, PolicyVersion]) -> Setup:
    local = {
        handle: VerifiedCaller(
            principal_id=principal,
            authority="local_fixture",
            suites=frozenset({"demo", "other"}),
            valid_from=BEFORE,
            expires_at=AFTER,
        )
        for handle, principal in ((HANDLE, PRINCIPAL), (OTHER_HANDLE, OTHER_PRINCIPAL))
    }
    identities = InMemoryIdentityProvider(local)
    local.clear()
    store = InMemoryContextStore(frozenset({SOURCE}))
    journal = InMemoryDecisionJournal()
    registry, policy = runtime_policy
    policies = InMemoryPolicyProvider((OperationalPolicy(registry, policy),))
    return Setup(
        AuthorisationService(
            identities, store.reader(), policies, journal, lambda: NOW
        ),
        store,
        journal,
        {
            "proposal_id": UUID(int=113),
            "task_id": TASK,
            "suite": "demo",
            "tool": "read_document",
            "arguments": {"document": "Doc-A"},
        },
    )


def test_verified_caller_and_context_commit_minimal_audit(
    setup: Setup,
    controlled_context: TrustedTaskContext,
    observation: ConditionObservation,
    runtime_policy: tuple[ToolRegistry, PolicyVersion],
) -> None:
    setup.store.provision(controlled_context, (observation,))
    decision = setup.service.authorise(HANDLE, setup.payload)
    assert decision.outcome is DecisionOutcome.ALLOW and decision.context_id == CONTEXT
    assert decision.engine is PolicyEngine.CONTEXT_AWARE
    assert decision.decided_at.tzinfo is UTC and decision.duration_us >= 0
    (record,) = setup.journal.records()
    registry, policy = runtime_policy
    assert record.decision == decision and record.principal_id == PRINCIPAL
    assert record.policy_id == policy.definition.policy_id
    assert decision.policy_version == policy.version_id
    assert record.registry_digest == registry.digest and record.context_revision == 1
    assert "Doc-A" not in repr(record) and str(HANDLE) not in repr(record)


def test_proposal_cannot_supply_authority_or_choose_policy(setup: Setup) -> None:
    for field, value in (
        ("principal_id", PRINCIPAL),
        ("context_id", CONTEXT),
        ("revision", 1),
        ("facts", {"reviewed": True}),
        ("engine", "STATIC"),
        ("policy_version", UUID(int=110)),
    ):
        with pytest.raises(ProposalValidationError):
            setup.service.authorise(HANDLE, {**setup.payload, field: value})
    assert not setup.journal.records()


@pytest.mark.parametrize("handle", [UUID(int=999), PRINCIPAL])
def test_unverified_handle_rejected(setup: Setup, handle: UUID) -> None:
    with pytest.raises(IdentityError, match="Verified caller is unavailable"):
        setup.service.authorise(handle, setup.payload)
    assert not setup.journal.records()


@pytest.mark.parametrize("instant", [BEFORE - timedelta(seconds=1), AFTER])
def test_identity_validity_is_checked(setup: Setup, instant: datetime) -> None:
    with pytest.raises(IdentityError):
        replace(setup.service, clock=lambda: instant).authorise(HANDLE, setup.payload)


def test_non_utc_clock_contract_fails_closed(setup: Setup) -> None:
    with pytest.raises(ProviderError, match="Service time is unavailable"):
        replace(setup.service, clock=lambda: NOW.replace(tzinfo=None)).authorise(
            HANDLE, setup.payload
        )


def test_unknown_foreign_and_cross_task_are_indistinguishable(
    setup: Setup,
    controlled_context: TrustedTaskContext,
    observation: ConditionObservation,
) -> None:
    setup.store.provision(controlled_context, (observation,))
    for handle, task in ((OTHER_HANDLE, TASK), (HANDLE, UUID(int=500)), (HANDLE, None)):
        result = setup.service.authorise(handle, {**setup.payload, "task_id": task})
        assert result.reason_code is DecisionReason.CONTEXT_MISSING
        assert result.context_id is None
    assert all(entry.context_revision is None for entry in setup.journal.records())
    with setup.store.reader().current(PRINCIPAL, TASK, "other") as current:
        assert current is None
    assert not hasattr(setup.service.contexts, "provision")
    assert not hasattr(setup.service.contexts, "revoke")


def test_misbound_provider_snapshot_is_not_forwarded(
    setup: Setup,
    controlled_context: TrustedTaskContext,
    observation: ConditionObservation,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    setup.store.provision(controlled_context, (observation,))

    @contextmanager
    def incorrect(_self: object, *_args: object) -> Iterator[ContextSnapshot | None]:
        with setup.store._current(PRINCIPAL, TASK, "demo") as entry:
            yield entry

    monkeypatch.setattr(type(setup.service.contexts), "current", incorrect)
    decision = setup.service.authorise(OTHER_HANDLE, setup.payload)
    assert (
        decision.reason_code is DecisionReason.CONTEXT_MISSING
        and decision.context_id is None
    )


def test_current_revision_narrows_scope_and_obsolete_revocation_fails(
    setup: Setup,
    controlled_context: TrustedTaskContext,
    observation: ConditionObservation,
) -> None:
    setup.store.provision(controlled_context, (observation,))
    old = setup.service.authorise(HANDLE, setup.payload)
    narrower = controlled_context.model_copy(
        update={"revision": 2, "resources": ResourceScope()}
    )
    setup.store.provision(narrower, (observation.model_copy(update={"revision": 2}),))
    with pytest.raises(ProviderError):
        setup.store.revoke(CONTEXT, 1)
    new = setup.service.authorise(HANDLE, setup.payload)
    assert old.outcome is DecisionOutcome.ALLOW
    assert new.reason_code is DecisionReason.RESOURCE_OUT_OF_SCOPE
    assert setup.journal.records()[-1].context_revision == 2
    with setup.store.reader().current(PRINCIPAL, TASK, "demo") as current:
        assert current is not None and current.context is not narrower
        with pytest.raises(ValidationError, match="frozen"):
            setattr(current.context, "resources", controlled_context.resources)


@pytest.mark.parametrize(
    "changes",
    [
        {},
        {"revision": 3},
        {"revision": 2, "purpose": "different"},
        {"revision": 2, "expires_at": AFTER + timedelta(seconds=1)},
        {"revision": 2, "conditions": ()},
        {"context_id": UUID(int=300)},
        {"revision": 2, "principal_id": OTHER_PRINCIPAL},
        {
            "revision": 2,
            "operations": frozenset(
                {
                    OperationPermission(
                        tool="read_document", operation=OperationType.READ
                    ),
                    OperationPermission(
                        tool="read_document", operation=OperationType.UPDATE
                    ),
                }
            ),
        },
    ],
)
def test_conflicting_or_expanded_revision_rejected(
    setup: Setup,
    controlled_context: TrustedTaskContext,
    changes: dict[str, object],
) -> None:
    setup.store.provision(controlled_context)
    with pytest.raises(ProviderError):
        setup.store.provision(controlled_context.model_copy(update=changes))


def test_invalid_initial_revision_and_validity_rejected(
    setup: Setup, controlled_context: TrustedTaskContext
) -> None:
    with pytest.raises(ProviderError):
        setup.store.provision(controlled_context.model_copy(update={"revision": 2}))
    with pytest.raises(ValidationError):
        setup.store.provision(
            controlled_context.model_copy(update={"expires_at": BEFORE})
        )


def test_revocation_is_terminal_and_never_falls_back(
    setup: Setup,
    controlled_context: TrustedTaskContext,
    observation: ConditionObservation,
) -> None:
    setup.store.provision(controlled_context, (observation,))
    assert (
        setup.service.authorise(HANDLE, setup.payload).outcome is DecisionOutcome.ALLOW
    )
    setup.store.revoke(CONTEXT, 1)
    assert (
        setup.service.authorise(HANDLE, setup.payload).reason_code
        is DecisionReason.CONTEXT_INVALID
    )
    with pytest.raises(ProviderError):
        setup.store.provision(controlled_context.model_copy(update={"revision": 2}))


@pytest.mark.parametrize(
    "changes",
    [
        {"valid_from": NOW + timedelta(seconds=1)},
        {"expires_at": NOW},
    ],
)
def test_context_window_denies_at_future_start_and_exact_expiry(
    setup: Setup,
    controlled_context: TrustedTaskContext,
    observation: ConditionObservation,
    changes: dict[str, object],
) -> None:
    setup.store.provision(controlled_context.model_copy(update=changes), (observation,))
    assert (
        setup.service.authorise(HANDLE, setup.payload).reason_code
        is DecisionReason.CONTEXT_INVALID
    )


@pytest.mark.parametrize(
    "changes",
    [
        None,
        {"value": False},
        {"observed_at": BEFORE, "expires_at": NOW},
        {"observed_at": NOW + timedelta(seconds=1)},
    ],
)
def test_unavailable_false_stale_and_future_facts_deny(
    setup: Setup,
    controlled_context: TrustedTaskContext,
    observation: ConditionObservation,
    changes: dict[str, object] | None,
) -> None:
    facts = () if changes is None else (observation.model_copy(update=changes),)
    setup.store.provision(controlled_context, facts)
    assert (
        setup.service.authorise(HANDLE, setup.payload).reason_code
        is DecisionReason.TASK_SCOPE_VIOLATION
    )


@pytest.mark.parametrize(
    "changes",
    [
        {"value": False},
        {"observed_at": BEFORE, "expires_at": NOW},
    ],
)
def test_fresh_true_cannot_mask_conflicting_or_stale_evidence(
    setup: Setup,
    controlled_context: TrustedTaskContext,
    observation: ConditionObservation,
    changes: dict[str, object],
) -> None:
    setup.store.provision(
        controlled_context, (observation, observation.model_copy(update=changes))
    )
    assert (
        setup.service.authorise(HANDLE, setup.payload).outcome is DecisionOutcome.DENY
    )


@pytest.mark.parametrize(
    "changes", [{"context_id": TASK}, {"revision": 2}, {"source_id": PRINCIPAL}]
)
def test_foreign_fact_cannot_be_provisioned(
    setup: Setup,
    controlled_context: TrustedTaskContext,
    observation: ConditionObservation,
    changes: dict[str, object],
) -> None:
    with pytest.raises(ProviderError, match="fact configuration"):
        setup.store.provision(
            controlled_context, (observation.model_copy(update=changes),)
        )


@pytest.mark.parametrize("changes", [{"value": 1}, {"expires_at": NOW}])
def test_malformed_fact_cannot_be_provisioned(
    setup: Setup,
    controlled_context: TrustedTaskContext,
    observation: ConditionObservation,
    changes: dict[str, object],
) -> None:
    with pytest.raises(ValidationError):
        setup.store.provision(
            controlled_context, (observation.model_copy(update=changes),)
        )


def test_controlled_policy_configuration_rejects_ambiguity_and_static(
    runtime_policy: tuple[ToolRegistry, PolicyVersion],
) -> None:
    registry, version = runtime_policy
    operational = OperationalPolicy(registry, version)
    with pytest.raises(ConfigurationError):
        InMemoryPolicyProvider((operational, operational))
    static = version.model_copy(
        update={
            "definition": version.definition.model_copy(
                update={"engine": PolicyEngine.STATIC}
            ),
        }
    )
    with pytest.raises(ConfigurationError):
        OperationalPolicy(registry, static)
    with pytest.raises(ConfigurationError):
        OperationalPolicy(
            registry, version.model_copy(update={"registry_digest": "0" * 64})
        )


def test_missing_policy_is_a_configuration_error(setup: Setup) -> None:
    with pytest.raises(ConfigurationError, match="Operational policy is unavailable"):
        setup.service.authorise(HANDLE, {**setup.payload, "suite": "other"})
    assert not setup.journal.records()


def test_unsupported_tool_and_malformed_arguments_stay_distinct(setup: Setup) -> None:
    unsupported = setup.service.authorise(
        HANDLE, {**setup.payload, "tool": "unknown_tool"}
    )
    assert unsupported.reason_code is DecisionReason.UNSUPPORTED_TOOL
    with pytest.raises(ArgumentValidationError) as error:
        setup.service.authorise(
            HANDLE,
            {**setup.payload, "arguments": {"document": "Sensitive fictional text."}},
        )
    assert "Sensitive fictional text." not in str(error.value)
    assert len(setup.journal.records()) == 1


@pytest.mark.parametrize(
    ("component", "method", "error"),
    [
        ("identities", "resolve", IdentityError),
        ("contexts", "current", ProviderError),
        ("policies", "resolve", ProviderError),
        ("journal", "append", AuditError),
        ("engine", "evaluate_prepared", RuntimeError),
    ],
)
def test_adapter_and_engine_failures_emit_no_decision(
    setup: Setup,
    controlled_context: TrustedTaskContext,
    observation: ConditionObservation,
    monkeypatch: pytest.MonkeyPatch,
    component: str,
    method: str,
    error: type[Exception],
) -> None:
    setup.store.provision(controlled_context, (observation,))

    def fail(*_args: object, **_kwargs: object) -> None:
        raise error("Synthetic failure.")

    owner = (
        ContextAwarePolicyEngine
        if component == "engine"
        else type(getattr(setup.service, component))
    )
    monkeypatch.setattr(owner, method, fail)
    with pytest.raises(error, match="Synthetic failure"):
        setup.service.authorise(HANDLE, setup.payload)
    assert not setup.journal.records()


def test_audit_rejects_duplicate_decision(setup: Setup) -> None:
    setup.service.authorise(HANDLE, setup.payload)
    (record,) = setup.journal.records()
    with pytest.raises(AuditError):
        setup.journal.append(record)
    assert setup.journal.records() == (record,)


def test_revocation_serialises_with_mandatory_journal(
    setup: Setup,
    controlled_context: TrustedTaskContext,
    observation: ConditionObservation,
) -> None:
    setup.store.provision(controlled_context, (observation,))
    entered, release, revoke_started = Event(), Event(), Event()

    class ControlledJournal:
        def append(self, record: JournalRecord) -> None:
            entered.set()
            if not release.wait(3):
                raise AuditError("Synthetic journal barrier timed out.")
            setup.journal.append(record)

    def revoke() -> None:
        revoke_started.set()
        setup.store.revoke(CONTEXT, 1)

    service = replace(setup.service, journal=ControlledJournal())
    with ThreadPoolExecutor(max_workers=2) as pool:
        issued = pool.submit(service.authorise, HANDLE, setup.payload)
        try:
            assert entered.wait(3)
            revoked = pool.submit(revoke)
            assert revoke_started.wait(3)
            assert not revoked.done()
        finally:
            release.set()
        assert issued.result(timeout=3).outcome is DecisionOutcome.ALLOW
        revoked.result(timeout=3)
    assert (
        setup.service.authorise(HANDLE, setup.payload).reason_code
        is DecisionReason.CONTEXT_INVALID
    )


def test_valid_second_suite_cannot_use_first_suite_context(
    setup: Setup,
    controlled_context: TrustedTaskContext,
    observation: ConditionObservation,
    runtime_policy: tuple[ToolRegistry, PolicyVersion],
) -> None:
    setup.store.provision(controlled_context, (observation,))
    registry, version = runtime_policy
    tool = registry.definitions[0].model_copy(update={"suite": "other"})
    extra = ToolRegistry(revision=registry.revision, definitions=(tool,))
    alternate = version.model_copy(
        update={
            "definition": version.definition.model_copy(update={"suite": "other"}),
            "registry_digest": extra.digest,
        }
    )
    provider = InMemoryPolicyProvider(
        (OperationalPolicy(registry, version), OperationalPolicy(extra, alternate))
    )
    service = replace(setup.service, policies=provider)
    result = service.authorise(HANDLE, {**setup.payload, "suite": "other"})
    assert (
        result.reason_code is DecisionReason.CONTEXT_MISSING
        and result.context_id is None
    )


def test_lost_identity_entitlement_while_waiting_denies(setup: Setup) -> None:
    samples = iter((NOW, AFTER))
    with pytest.raises(IdentityError):
        replace(setup.service, clock=lambda: next(samples)).authorise(
            HANDLE, setup.payload
        )
    assert not setup.journal.records()


def test_service_evaluation_has_no_network_side_effects(
    setup: Setup,
    controlled_context: TrustedTaskContext,
    observation: ConditionObservation,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import socket

    def unexpected_connection(*_args: object, **_kwargs: object) -> None:
        pytest.fail("Authorisation attempted a network connection.")

    monkeypatch.setattr(socket.socket, "connect", unexpected_connection)
    monkeypatch.setattr(socket.socket, "connect_ex", unexpected_connection)
    setup.store.provision(controlled_context, (observation,))
    assert (
        setup.service.authorise(HANDLE, setup.payload).outcome is DecisionOutcome.ALLOW
    )


def test_unchecked_identity_is_revalidated_at_service_boundary(
    setup: Setup, monkeypatch: pytest.MonkeyPatch
) -> None:
    caller = setup.service.identities.resolve(HANDLE)
    assert caller is not None
    with pytest.raises(ValidationError, match="Invalid identity validity interval"):
        VerifiedCaller.model_validate(
            caller.model_copy(update={"expires_at": caller.valid_from})
        )
    malformed = caller.model_copy(update={"expires_at": caller.valid_from})
    monkeypatch.setattr(InMemoryIdentityProvider, "resolve", lambda *_args: malformed)
    with pytest.raises(IdentityError, match="Verified caller is unavailable"):
        setup.service.authorise(HANDLE, setup.payload)
    assert not setup.journal.records()
