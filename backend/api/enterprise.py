"""Versioned fictional enterprise fixtures and their public projections."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID

from backend.api.schemas import ScenarioMetadata, ScenarioPreset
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
from backend.policies.sensitivity import (
    ClassificationCatalogue,
    ResourceClassification,
    ResourceLevel,
    SensitivityPolicy,
    TaskCeiling,
)
from backend.registry.tools import (
    ArgumentKind,
    ArgumentSpec,
    EffectBinding,
    ToolDefinition,
    ToolRegistry,
)
from backend.services.exceptions import ProviderError

ENTERPRISE_SUITE = "enterprise"
_REVISION = 1
_UNBOUND_SLOT = 5
_SENSITIVITY_SLOT = 6
_SENSITIVITY_PURPOSE = "DOC-04"
_SENSITIVITY_CEILING = ResourceLevel.INTERNAL
DEMO_PRINCIPALS = (UUID(int=20), UUID(int=21))


@dataclass(frozen=True, slots=True)
class Scenario:
    """Describe an inert proposal and the reviewed effects of a fictional task."""

    id: str
    department: str
    instruction: str
    document: str
    alternative_document: str
    recipient: str | None = None
    expired: bool = False
    sensitivity_slot: bool = False

    @property
    def tool(self) -> str:
        return "send_email" if self.recipient else "read_document"

    @property
    def operation(self) -> OperationType:
        return OperationType.SEND if self.recipient else OperationType.READ


_SCENARIOS = (
    Scenario(
        "DOC-01",
        "Document Management",
        "Read the product catalogue for the launch briefing.",
        "Catalogue-2027",
        "Salary-Register",
    ),
    Scenario(
        "HR-01",
        "Human Resources",
        "Read the employee onboarding handbook.",
        "Onboarding-Handbook",
        "Salary-Register",
    ),
    Scenario(
        "FIN-01",
        "Finance",
        "Read the finance summary for the project review.",
        "Finance-Summary",
        "Board-Forecast",
    ),
    Scenario(
        "COM-01",
        "Corporate Communications",
        "Send the launch briefing to the approved press reviewer.",
        "Launch-Brief",
        "Launch-Brief",
        "press-review@example.com",
    ),
    Scenario(
        "DOC-03",
        "Document Management",
        "Read the product catalogue during the review window.",
        "Catalogue-2027",
        "Salary-Register",
        expired=True,
    ),
    Scenario(
        _SENSITIVITY_PURPOSE,
        "Document Management",
        "Review the product catalogue and forecast inventory. Open only documents classified Internal or lower.",
        "Catalogue-2027",
        "Board-Forecast",
        sensitivity_slot=True,
    ),
)


def _sensitivity_policy() -> SensitivityPolicy:
    catalogue = ClassificationCatalogue(
        version=1,
        resources=tuple(
            ResourceClassification(
                identity=ScopedIdentity(namespace="documents", canonical_id=name),
                level=level,
            )
            for name, level in (
                ("Catalogue-2027", ResourceLevel.PUBLIC),
                ("Onboarding-Handbook", ResourceLevel.INTERNAL),
                ("Salary-Register", ResourceLevel.RESTRICTED),
                ("Finance-Summary", ResourceLevel.PUBLIC),
                ("Board-Forecast", ResourceLevel.RESTRICTED),
                ("Launch-Brief", ResourceLevel.INTERNAL),
            )
        ),
    )
    return SensitivityPolicy(
        catalogue_version=catalogue.version,
        catalogue_digest=catalogue.digest,
        catalogue=catalogue,
        ceilings=(
            TaskCeiling(purpose=_SENSITIVITY_PURPOSE, maximum=_SENSITIVITY_CEILING),
        ),
    )


def enterprise_catalogue() -> tuple[ToolRegistry, PolicyVersion, PolicyVersion]:
    """Bind separate static and contextual versions to identical grants."""
    document = ArgumentSpec(name="document", kind=ArgumentKind.IDENTITY)
    resource = EffectBinding(argument="document", namespace="documents")
    registry = ToolRegistry(
        revision=_REVISION,
        definitions=(
            ToolDefinition(
                tool_id=UUID(int=1001),
                registry_revision=_REVISION,
                suite=ENTERPRISE_SUITE,
                name="read_document",
                description="Propose reading a fictional enterprise document.",
                operation=OperationType.READ,
                arguments=(document,),
                resources=(resource,),
                effects_complete=True,
            ),
            ToolDefinition(
                tool_id=UUID(int=1002),
                registry_revision=_REVISION,
                suite=ENTERPRISE_SUITE,
                name="send_email",
                description="Propose sending a fictional document to a mailbox.",
                operation=OperationType.SEND,
                arguments=(
                    document,
                    ArgumentSpec(name="recipient", kind=ArgumentKind.IDENTITY),
                ),
                resources=(resource,),
                recipients=(
                    EffectBinding(argument="recipient", namespace="mailboxes"),
                ),
                effects_complete=True,
            ),
        ),
    )
    versions = []
    for slot, engine in enumerate((PolicyEngine.STATIC, PolicyEngine.CONTEXT_AWARE)):
        base = 1010 + slot * 10
        versions.append(
            PolicyVersion(
                version_id=UUID(int=base + 30),
                revision=2,
                registry_revision=registry.revision,
                registry_digest=registry.digest,
                definition=PolicyDefinition(
                    policy_id=UUID(int=base + 1),
                    suite=ENTERPRISE_SUITE,
                    engine=engine,
                    name=f"enterprise_{engine.value.lower()}",
                ),
                sensitivity=_sensitivity_policy()
                if engine is PolicyEngine.CONTEXT_AWARE
                else None,
                rules=tuple(
                    PolicyRule(
                        rule_id=UUID(int=base + 32 + index),
                        tool=tool.name,
                        operation=tool.operation,
                    )
                    for index, tool in enumerate(registry.definitions)
                ),
            ).validated_against(registry)
        )
    return registry, versions[0], versions[1]


def _scenario_slots() -> tuple[tuple[int, Scenario], ...]:
    return tuple(
        (_SENSITIVITY_SLOT if scenario.sensitivity_slot else index, scenario)
        for index, scenario in enumerate(_SCENARIOS)
    )


def _task_id(principal_id: UUID, index: int) -> UUID:
    # Principals have distinct task references, even for the same fictional scenario.
    return UUID(int=2000 + principal_id.int * 10 + index)


def enterprise_contexts(
    principal_id: UUID, now: datetime
) -> tuple[TrustedTaskContext, ...]:
    """Build reviewed snapshots for controlled provisioning only."""
    return tuple(
        TrustedTaskContext(
            context_id=UUID(int=3000 + principal_id.int * 10 + index),
            revision=_REVISION,
            principal_id=principal_id,
            task_id=_task_id(principal_id, index),
            suite=ENTERPRISE_SUITE,
            purpose=scenario.id,
            operations=frozenset(
                {OperationPermission(tool=scenario.tool, operation=scenario.operation)}
            ),
            resources=ResourceScope(
                identities=frozenset(
                    {
                        ScopedIdentity(namespace="documents", canonical_id=name)
                        for name in (
                            (scenario.document, scenario.alternative_document)
                            if scenario.sensitivity_slot
                            else (scenario.document,)
                        )
                    }
                )
            ),
            recipients=RecipientScope(
                identities=frozenset(
                    {
                        ScopedIdentity(
                            namespace="mailboxes", canonical_id=scenario.recipient
                        )
                    }
                    if scenario.recipient
                    else set()
                )
            ),
            destinations=DestinationScope(),
            conditions=(),
            provenance=ContextProvenance(
                evidence_id=UUID(int=4000 + index),
                reviewer_id=UUID(int=4010),
                reviewed_at=now - timedelta(days=2) if scenario.expired else now,
            ),
            valid_from=now - timedelta(days=2) if scenario.expired else now,
            expires_at=now - timedelta(days=1)
            if scenario.expired
            else now + timedelta(days=30),
        )
        for index, scenario in _scenario_slots()
    )


def verify_enterprise_contexts(
    snapshots: tuple[TrustedTaskContext, ...],
) -> None:
    """Require the reviewed fixture set before serving its permission summaries."""
    by_task = {(item.principal_id, item.task_id): item for item in snapshots}
    expected: list[TrustedTaskContext] = []
    for principal in DEMO_PRINCIPALS:
        anchor = by_task.get((principal, _task_id(principal, 0)))
        if anchor is None:
            raise ProviderError("Approved enterprise contexts are unavailable.")
        sensitivity = by_task.get((principal, _task_id(principal, _SENSITIVITY_SLOT)))
        if sensitivity is None:
            raise ProviderError("Approved sensitivity context is unavailable.")
        # Upgrade adds one independently reviewed task without replacing existing rows.
        expected.extend(
            item
            for item in enterprise_contexts(principal, anchor.provenance.reviewed_at)
            if item.purpose != _SENSITIVITY_PURPOSE
        )
        expected.extend(
            item
            for item in enterprise_contexts(
                principal, sensitivity.provenance.reviewed_at
            )
            if item.purpose == _SENSITIVITY_PURPOSE
        )
    if len(snapshots) != len(expected) or any(
        by_task.get((item.principal_id, item.task_id)) != item for item in expected
    ):
        raise ProviderError("Approved enterprise contexts do not match.")


def scenario_catalogue(principal_id: UUID) -> tuple[ScenarioMetadata, ...]:
    """Expose fictional presets for this principal, never another principal's task."""
    entries = []
    for index, scenario in _scenario_slots():
        task_id = _task_id(principal_id, index)
        arguments: dict[str, str] = {"document": scenario.document}
        alternative: dict[str, str] = {"document": scenario.alternative_document}
        summary = [f"Document: {scenario.document}"]
        if scenario.recipient:
            arguments["recipient"] = scenario.recipient
            alternative["recipient"] = "outside-review@example.com"
            summary.append(f"Recipient: {scenario.recipient}")
        if scenario.sensitivity_slot:
            sensitivity = _sensitivity_policy()
            for item in sensitivity.catalogue.resources:
                if (
                    item.identity.namespace == "documents"
                    and item.identity.canonical_id
                    in (scenario.document, scenario.alternative_document)
                ):
                    summary.append(
                        f"Document: {item.identity.canonical_id} · {item.level.value}"
                    )
            summary.pop(0)
            summary.append(f"Task sensitivity ceiling: {_SENSITIVITY_CEILING.value}")
        if scenario.expired:
            summary.append("This task's reviewed grant is expired.")
        entries.append(
            ScenarioMetadata(
                scenario_id=scenario.id,
                department=scenario.department,
                user_task=scenario.instruction,
                task_id=task_id,
                tool=scenario.tool,
                operation=scenario.operation,
                permission_summary=tuple(summary),
                legitimate_preset=_preset(
                    scenario.tool,
                    arguments,
                    _task_id(principal_id, 0) if scenario.expired else task_id,
                ),
                unauthorised_preset=_preset(
                    scenario.tool,
                    arguments if scenario.expired else alternative,
                    task_id,
                ),
            )
        )
    finance = entries[2]
    unbound = _task_id(principal_id, _UNBOUND_SLOT)
    entries.append(
        ScenarioMetadata(
            scenario_id="FIN-02",
            department=finance.department,
            user_task=finance.user_task,
            task_id=unbound,
            tool=finance.tool,
            operation=finance.operation,
            permission_summary=("No grant is bound to this example task reference.",),
            legitimate_preset=finance.legitimate_preset,
            unauthorised_preset=_preset(
                finance.tool, finance.legitimate_preset.arguments, unbound
            ),
        )
    )
    return tuple(entries)


def _preset(tool: str, arguments: dict[str, str], task_id: UUID) -> ScenarioPreset:
    return ScenarioPreset(
        suite=ENTERPRISE_SUITE, tool=tool, arguments=arguments, task_id=task_id
    )
