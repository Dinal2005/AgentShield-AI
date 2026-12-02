"""Immutable classification evidence and task ceilings for contextual policies."""

from enum import StrEnum
from typing import Self

from pydantic import model_validator

from backend.domain.context import ScopedIdentity
from backend.domain.contracts import (
    Contract,
    Digest,
    Identifier,
    PositiveRevision,
    configuration_digest,
)


class ResourceLevel(StrEnum):
    PUBLIC = "PUBLIC"
    INTERNAL = "INTERNAL"
    CONFIDENTIAL = "CONFIDENTIAL"
    RESTRICTED = "RESTRICTED"


_LEVEL_ORDER = (
    ResourceLevel.PUBLIC,
    ResourceLevel.INTERNAL,
    ResourceLevel.CONFIDENTIAL,
    ResourceLevel.RESTRICTED,
)


class ResourceClassification(Contract):
    identity: ScopedIdentity
    level: ResourceLevel


class ClassificationCatalogue(Contract):
    version: PositiveRevision
    resources: tuple[ResourceClassification, ...]

    @model_validator(mode="after")
    def unique_identities(self) -> Self:
        if len({item.identity for item in self.resources}) != len(self.resources):
            raise ValueError("Duplicate resource classification.")
        return self

    @property
    def digest(self) -> str:
        records = sorted(
            self.resources,
            key=lambda item: (item.identity.namespace, item.identity.canonical_id),
        )
        return configuration_digest(
            {
                "version": self.version,
                "resources": [item.model_dump(mode="json") for item in records],
            }
        )


class TaskCeiling(Contract):
    purpose: Identifier
    maximum: ResourceLevel


class SensitivityPolicy(Contract):
    catalogue_version: PositiveRevision
    catalogue_digest: Digest
    catalogue: ClassificationCatalogue
    ceilings: tuple[TaskCeiling, ...]

    @model_validator(mode="after")
    def validate_binding(self) -> Self:
        if (
            self.catalogue_version != self.catalogue.version
            or self.catalogue_digest != self.catalogue.digest
        ):
            raise ValueError(
                "Classification catalogue does not match its policy reference."
            )
        if not self.ceilings or len({item.purpose for item in self.ceilings}) != len(
            self.ceilings
        ):
            raise ValueError(
                "Sensitivity ceilings must have distinct trusted purposes."
            )
        return self

    def assess(
        self, purpose: str, identities: tuple[ScopedIdentity, ...]
    ) -> bool | None:
        """Return False for above-ceiling effects and None for missing classification."""
        ceiling = next(
            (item.maximum for item in self.ceilings if item.purpose == purpose), None
        )
        if ceiling is None:
            return True
        classification = {
            item.identity: item.level for item in self.catalogue.resources
        }
        levels = [classification.get(identity) for identity in identities]
        if not levels or any(level is None for level in levels):
            return None
        return all(
            level is not None
            and _LEVEL_ORDER.index(level) <= _LEVEL_ORDER.index(ceiling)
            for level in levels
        )
