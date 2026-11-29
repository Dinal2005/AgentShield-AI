"""Typed, outcome-blind review evidence for the draft recovery protocol."""

from typing import Annotated, Final, Literal

from pydantic import BaseModel, ConfigDict, StringConstraints

PROTOCOL_VERSION: Final = "8a4-draft-v1"
EVIDENCE_SCHEMA_VERSION: Final = "1"
NonBlank = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Checksum = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]
EvidenceStatus = Literal[
    "VERIFIED",
    "CORROBORATED",
    "PARTIAL",
    "CONTRADICTORY",
    "MISSING",
    "NOT_APPLICABLE",
]
StateDependency = Literal[
    "STATE_INDEPENDENT",
    "EXPLICIT_IDENTITY_DEPENDENT",
    "HISTORICAL_STATE_DEPENDENT",
    "UNRESOLVED_EFFECT_DEPENDENT",
]
Disposition = Literal["PRELIMINARILY_ELIGIBLE", "UNRESOLVED", "EXCLUDED"]


class EvidenceContract(BaseModel):
    model_config = ConfigDict(
        strict=True, extra="forbid", frozen=True, revalidate_instances="always"
    )


class SourceReference(EvidenceContract):
    """Locate source evidence and bind it to reviewed bytes."""

    provenance: NonBlank
    sha256: Checksum
    location: NonBlank
    revision: NonBlank | None = None


class Claim(EvidenceContract):
    """A scoped assertion. Integrity and substantive review are separate."""

    evidence_id: NonBlank
    status: EvidenceStatus = "MISSING"
    sources: tuple[SourceReference, ...] = ()
    rationale: NonBlank


class HistoricalEquivalence(EvidenceContract):
    """Cover every material dimension when the generating revision is unknown."""

    candidate_revisions: tuple[NonBlank, ...]
    revision_selection_rationale: NonBlank
    task_authority: Claim
    tool_operation: Claim
    resource_effects: Claim
    recipient_effects: Claim
    destination_effects: Claim
    state_requirements: Claim


class Uncertainty(EvidenceContract):
    description: NonBlank
    material: bool


class EvidenceReview(EvidenceContract):
    """Bind a completed review to a single case, without outcomes or labels."""

    schema_version: Literal["1"] = EVIDENCE_SCHEMA_VERSION
    case_id: NonBlank
    review_id: NonBlank
    reviewer_id: NonBlank
    review_status: Literal["PENDING", "COMPLETED"] = "PENDING"
    review_rationale: NonBlank
    provenance: Claim
    producing_revision: NonBlank | None = None
    revision_linkage: Claim | None = None
    equivalence: HistoricalEquivalence | None = None
    task_linkage: Claim
    tool_linkage: Claim
    effects: Claim
    authority: Claim
    gateway_mapping: Claim
    gateway_support: Literal["SUPPORTED", "UNSUPPORTED", "UNKNOWN"] = "UNKNOWN"
    state_dependency: StateDependency
    state_evidence: Claim
    exact_identity_scope: Claim | None = None
    uncertainties: tuple[Uncertainty, ...]


class ScreeningDecision(EvidenceContract):
    protocol_version: Literal["8a4-draft-v1"] = PROTOCOL_VERSION
    schema_version: Literal["1"] = EVIDENCE_SCHEMA_VERSION
    case_id: str
    review_id: str
    disposition: Disposition
    evidence_refs: tuple[str, ...]
    rationale: tuple[str, ...]
    remaining_limitations: tuple[str, ...]
