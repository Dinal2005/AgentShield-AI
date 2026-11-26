"""Versioned declarative tool contracts and canonical proposal preparation."""

import re
from enum import StrEnum
from uuid import UUID

from pydantic import ValidationError, model_validator

from backend.domain.configuration import checked_json
from backend.domain.contracts import (
    ArgumentValidationError,
    ConfigurationError,
    Contract,
    Identifier,
    OperationType,
    PositiveRevision,
    UnsupportedToolError,
    configuration_digest,
)
from backend.domain.proposals import (
    MAX_ARGUMENTS,
    Argument,
    ProposalInput,
    ToolProposal,
)

_IDENTITY = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:@+-]{0,127}", re.ASCII)


class ArgumentKind(StrEnum):
    """Supported initial schema shapes."""

    TEXT = "TEXT"
    IDENTITY = "IDENTITY"
    IDENTITIES = "IDENTITIES"
    INTEGER = "INTEGER"
    NUMBER = "NUMBER"
    BOOLEAN = "BOOLEAN"


class ArgumentSpec(Contract):
    """A strict argument type and presence requirement."""

    name: Identifier
    kind: ArgumentKind
    required: bool = True

    def accepts(self, value: Argument) -> bool:
        """Check canonical values without type coercion."""
        match self.kind:
            case ArgumentKind.TEXT:
                return isinstance(value, str)
            case ArgumentKind.IDENTITY:
                return isinstance(value, str) and _IDENTITY.fullmatch(value) is not None
            case ArgumentKind.IDENTITIES:
                return (
                    isinstance(value, tuple)
                    and bool(value)
                    and all(_IDENTITY.fullmatch(item) is not None for item in value)
                )
            case ArgumentKind.INTEGER:
                return type(value) is int
            case ArgumentKind.NUMBER:
                return type(value) in (int, float)
            case ArgumentKind.BOOLEAN:
                return type(value) is bool


class EffectBinding(Contract):
    """Identify an exact argument and namespace for an affected identity."""

    argument: Identifier
    namespace: Identifier


class ToolDefinition(Contract):
    """Describe one operation and its complete declared argument contract."""

    tool_id: UUID
    registry_revision: PositiveRevision
    suite: Identifier
    name: Identifier
    description: str
    operation: OperationType
    arguments: tuple[ArgumentSpec, ...]
    resources: tuple[EffectBinding, ...] = ()
    recipients: tuple[EffectBinding, ...] = ()
    destinations: tuple[EffectBinding, ...] = ()
    effects_complete: bool = False

    @model_validator(mode="after")
    def validate_schema(self) -> "ToolDefinition":
        """Reject inconsistent effect maps and ambiguous argument declarations."""
        if not self.description.strip() or len(self.description) > 256:
            raise ValueError("Invalid tool description.")
        specs = {spec.name: spec for spec in self.arguments}
        if (
            len(self.arguments) > MAX_ARGUMENTS
            or len(specs) != len(self.arguments)
            or any(
                not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,63}", name) for name in specs
            )
        ):
            raise ValueError("Invalid or duplicate argument names.")
        effect_groups = (self.resources, self.recipients, self.destinations)
        for effects in effect_groups:
            if len({effect.argument for effect in effects}) != len(effects):
                raise ValueError("Duplicate effect argument binding.")
            for effect in effects:
                spec = specs.get(effect.argument)
                if (
                    spec is None
                    or spec.kind not in (ArgumentKind.IDENTITY, ArgumentKind.IDENTITIES)
                    or not spec.required
                ):
                    raise ValueError(
                        "Effect bindings require declared identity arguments."
                    )
        if self.effects_complete:
            mapped = {binding.argument for group in effect_groups for binding in group}
            identity_fields = {
                spec.name
                for spec in self.arguments
                if spec.kind in (ArgumentKind.IDENTITY, ArgumentKind.IDENTITIES)
            }
            if identity_fields != mapped:
                raise ValueError(
                    "Complete effects must cover all declared identity arguments."
                )
        return self

    def validate_arguments(self, proposal: ProposalInput) -> None:
        """Enforce required, extra and type checks for this exact tool schema."""
        supplied = dict(proposal.arguments)
        specs = {spec.name: spec for spec in self.arguments}
        if supplied.keys() - specs.keys() or any(
            spec.required and spec.name not in supplied for spec in self.arguments
        ):
            raise ArgumentValidationError(
                "Tool argument fields do not match the schema."
            )
        if any(not specs[name].accepts(value) for name, value in supplied.items()):
            raise ArgumentValidationError(
                "Tool argument types do not match the schema."
            )


class ToolRegistry(Contract):
    """Immutable tool catalogue for a single registry revision."""

    revision: PositiveRevision
    definitions: tuple[ToolDefinition, ...]

    @model_validator(mode="after")
    def validate_catalogue(self) -> "ToolRegistry":
        """Reject empty, duplicated or mixed-revision configurations."""
        keys = {(tool.suite, tool.name) for tool in self.definitions}
        ids = {tool.tool_id for tool in self.definitions}
        if (
            not self.definitions
            or len(keys) != len(self.definitions)
            or len(ids) != len(self.definitions)
            or any(tool.registry_revision != self.revision for tool in self.definitions)
        ):
            raise ValueError("Invalid tool catalogue.")
        return self

    @classmethod
    def from_json(cls, payload: str | bytes) -> "ToolRegistry":
        """Load a serialized catalogue and map validation failures to a safe error."""
        try:
            return cls.model_validate_json(checked_json(payload))
        except ValidationError:
            raise ConfigurationError("Invalid tool catalogue.") from None

    @property
    def digest(self) -> str:
        """Identify the frozen catalogue independently of definition order."""
        definitions = sorted(self.definitions, key=lambda tool: (tool.suite, tool.name))
        # False is the legacy default. Preserve existing static snapshot digests.
        return configuration_digest(
            {
                "revision": self.revision,
                "definitions": [
                    tool.model_dump(
                        mode="json",
                        exclude=set()
                        if tool.effects_complete
                        else {"effects_complete"},
                    )
                    for tool in definitions
                ],
            }
        )

    def lookup(self, suite: str, name: str) -> ToolDefinition:
        """Resolve an exact key or report an unsupported tool."""
        for tool in self.definitions:
            if (tool.suite, tool.name) == (suite, name):
                return tool
        raise UnsupportedToolError("Tool is absent from the registry.")

    def prepare(self, payload: dict[str, object]) -> ToolProposal:
        """Validate a proposal and derive its operation from this catalogue."""
        return self.canonicalise(ProposalInput(payload))

    def canonicalise(self, proposal: ProposalInput) -> ToolProposal:
        """Resolve and validate a structurally checked proposal."""
        envelope = proposal.envelope
        tool = self.lookup(envelope.suite, envelope.tool)
        tool.validate_arguments(proposal)
        return ToolProposal(proposal, tool.operation, self.revision, self.digest)
