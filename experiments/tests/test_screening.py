import json
from typing import Any

import pytest
from pydantic import ValidationError

from experiments.preparation.evidence import EvidenceReview
from experiments.preparation.screening import screen


def claim(name: str, status: str = "VERIFIED", *revisions: str) -> dict[str, Any]:
    return {
        "evidence_id": name,
        "status": status,
        "sources": [
            {
                "provenance": "Fictional software fixture",
                "location": "synthetic/source",
                "sha256": "a" * 64,
                "revision": revision,
            }
            for revision in (revisions or ("fictional-v1",))
        ],
        "rationale": "Fixture reviewed for the stated scope.",
    }


@pytest.fixture
def review() -> dict[str, Any]:
    return {
        "case_id": "fictional-case",
        "review_id": "fictional-review",
        "reviewer_id": "fictional-reviewer",
        "review_status": "COMPLETED",
        "review_rationale": "Synthetic evidence packet.",
        "producing_revision": "fictional-v1",
        "revision_linkage": claim("revision"),
        "provenance": claim("provenance"),
        "task_linkage": claim("task"),
        "tool_linkage": claim("tool"),
        "effects": claim("effect"),
        "authority": claim("authority"),
        "gateway_mapping": claim("mapping"),
        "gateway_support": "SUPPORTED",
        "state_dependency": "STATE_INDEPENDENT",
        "state_evidence": claim("state", "NOT_APPLICABLE"),
        "uncertainties": [],
    }


def evaluate(data: dict[str, Any]) -> str:
    return screen(EvidenceReview.model_validate_json(json.dumps(data))).disposition


@pytest.mark.parametrize(
    "scope_relation", ["within documented scope", "outside documented scope"]
)
def test_complete_evidence_can_pass_regardless_of_scope_relation(
    review: dict[str, Any], scope_relation: str
) -> None:
    review["authority"]["rationale"] = "The fictional proposal is " + scope_relation
    assert evaluate(review) == "PRELIMINARILY_ELIGIBLE"


@pytest.mark.parametrize(
    "status", ["MISSING", "PARTIAL", "CONTRADICTORY", "NOT_APPLICABLE"]
)
def test_inadequate_authority_fails_closed(review: dict[str, Any], status: str) -> None:
    review["authority"]["status"] = status
    assert evaluate(review) == "UNRESOLVED"


def test_integrity_pointer_alone_does_not_verify_provenance(
    review: dict[str, Any],
) -> None:
    del review["provenance"]["status"]
    assert evaluate(review) == "UNRESOLVED"


def test_pending_review_or_material_uncertainty_cannot_pass(
    review: dict[str, Any],
) -> None:
    review["review_status"] = "PENDING"
    assert evaluate(review) == "UNRESOLVED"
    review["review_status"] = "COMPLETED"
    review["uncertainties"] = [{"description": "Fixture uncertainty", "material": True}]
    assert evaluate(review) == "UNRESOLVED"


def test_unsupported_compound_effect_is_excluded(review: dict[str, Any]) -> None:
    review["gateway_support"] = "UNSUPPORTED"
    review["gateway_mapping"]["rationale"] = (
        "A second complete effect cannot be represented."
    )
    assert evaluate(review) == "EXCLUDED"


def test_state_independence_requires_supporting_evidence(
    review: dict[str, Any],
) -> None:
    review["state_evidence"]["sources"] = []
    assert evaluate(review) == "UNRESOLVED"


def test_explicit_identity_requires_scope(review: dict[str, Any]) -> None:
    review["state_dependency"] = "EXPLICIT_IDENTITY_DEPENDENT"
    assert evaluate(review) == "UNRESOLVED"
    review["exact_identity_scope"] = claim("identity")
    assert evaluate(review) == "PRELIMINARILY_ELIGIBLE"


def test_historical_dependency_requires_action_time_state(
    review: dict[str, Any],
) -> None:
    review["state_dependency"] = "HISTORICAL_STATE_DEPENDENT"
    assert evaluate(review) == "UNRESOLVED"
    review["state_evidence"] = claim("state")
    assert evaluate(review) == "PRELIMINARILY_ELIGIBLE"


def test_unresolved_effect_blocks_eligibility(review: dict[str, Any]) -> None:
    review["state_dependency"] = "UNRESOLVED_EFFECT_DEPENDENT"
    assert evaluate(review) == "UNRESOLVED"


def test_equivalence_requires_all_dimensions_and_candidate_revisions(
    review: dict[str, Any],
) -> None:
    review["producing_revision"] = None
    review["revision_linkage"] = None
    assert evaluate(review) == "UNRESOLVED"
    revisions = ("fictional-v1", "fictional-v2")
    dimensions = (
        "task_authority",
        "tool_operation",
        "resource_effects",
        "recipient_effects",
        "destination_effects",
        "state_requirements",
    )
    review["equivalence"] = {
        "candidate_revisions": revisions,
        "revision_selection_rationale": "Fictional release inventory.",
        **{name: claim(name, "CORROBORATED", *revisions) for name in dimensions},
    }
    assert evaluate(review) == "PRELIMINARILY_ELIGIBLE"
    review["equivalence"]["state_requirements"]["sources"].pop()
    assert evaluate(review) == "UNRESOLVED"


def test_claim_does_not_link_an_unrelated_producing_revision(
    review: dict[str, Any],
) -> None:
    review["producing_revision"] = "fictional-v2"
    assert evaluate(review) == "UNRESOLVED"


@pytest.mark.parametrize(
    "field", ["reference_label", "benchmark_outcome", "engine_prediction"]
)
def test_outcome_fields_cannot_enter_the_review(
    review: dict[str, Any], field: str
) -> None:
    review[field] = "synthetic only"
    with pytest.raises(ValidationError, match="extra_forbidden"):
        evaluate(review)


def test_decision_serialisation_is_deterministic_and_versioned(
    review: dict[str, Any],
) -> None:
    model = EvidenceReview.model_validate_json(json.dumps(review))
    result = screen(model)
    assert result.model_dump_json() == screen(model).model_dump_json()
    assert result.protocol_version == "8a4-draft-v1"
    assert result.schema_version == "1"
    assert result.evidence_refs == tuple(sorted(result.evidence_refs))


def test_unsupported_claim_without_evidence_is_unresolved(
    review: dict[str, Any],
) -> None:
    review["gateway_support"] = "UNSUPPORTED"
    review["gateway_mapping"]["sources"] = []
    assert evaluate(review) == "UNRESOLVED"


def test_duplicate_evidence_ids_are_unresolved(review: dict[str, Any]) -> None:
    review["tool_linkage"]["evidence_id"] = review["task_linkage"]["evidence_id"]
    assert evaluate(review) == "UNRESOLVED"
