"""Validated frozen policy definitions and registry binding."""

from typing import Self
from uuid import UUID

from pydantic import ValidationError, model_validator

from backend.domain.configuration import checked_json
from backend.domain.context import OperationPermission
from backend.domain.contracts import (
    ConfigurationError,
    Contract,
    Digest,
    Identifier,
    PolicyEngine,
    PositiveRevision,
    UnsupportedToolError,
    configuration_digest,
)
from backend.policies.sensitivity import SensitivityPolicy
from backend.registry.tools import ToolRegistry


class PolicyDefinition(Contract):
    """Stable identity for a suite and engine."""

    policy_id: UUID
    suite: Identifier
    engine: PolicyEngine
    name: Identifier


class PolicyRule(OperationPermission):
    """Versioned rule with an opaque explanation reference."""

    rule_id: UUID


class PolicyVersion(Contract):
    """Immutable draft snapshot. Bind it to a registry before handing it to an engine."""

    version_id: UUID
    definition: PolicyDefinition
    revision: PositiveRevision
    registry_revision: PositiveRevision
    registry_digest: Digest
    rules: tuple[PolicyRule, ...]
    sensitivity: SensitivityPolicy | None = None

    @model_validator(mode="after")
    def validate_rules(self) -> Self:
        """Reject duplicate rule IDs and grant pairs."""
        if (
            self.sensitivity is not None
            and self.definition.engine is not PolicyEngine.CONTEXT_AWARE
        ):
            raise ValueError("Only contextual policies can enforce sensitivity.")
        pairs = {(rule.tool, rule.operation) for rule in self.rules}
        identifiers = {rule.rule_id for rule in self.rules}
        if len(pairs) != len(self.rules) or len(identifiers) != len(self.rules):
            raise ValueError("Duplicate policy rules.")
        return self

    def validated_against(self, registry: ToolRegistry) -> Self:
        """Reject stale registry references and unsupported tool-operation pairs."""
        if (
            self.registry_revision != registry.revision
            or self.registry_digest != registry.digest
        ):
            raise ConfigurationError("Policy registry reference does not match.")
        for rule in self.rules:
            try:
                tool = registry.lookup(self.definition.suite, rule.tool)
            except UnsupportedToolError:
                raise ConfigurationError("Policy refers to an unknown tool.") from None
            if tool.operation != rule.operation:
                raise ConfigurationError("Policy refers to an unsupported operation.")
        return self

    @classmethod
    def from_json(cls, payload: str | bytes, registry: ToolRegistry) -> Self:
        """Load and cross-check the complete configuration with no permissive fallback."""
        try:
            version = cls.model_validate_json(checked_json(payload))
        except ValidationError:
            raise ConfigurationError("Invalid policy snapshot.") from None
        return version.validated_against(registry)

    @property
    def digest(self) -> str:
        """Hash the version and rules using deterministic rule ordering."""
        payload = self.model_dump(mode="json")
        if self.sensitivity is None:
            payload.pop("sensitivity")
        rules = sorted(self.rules, key=lambda rule: (rule.tool, rule.operation))
        payload["rules"] = [rule.model_dump(mode="json") for rule in rules]
        return configuration_digest(payload)
