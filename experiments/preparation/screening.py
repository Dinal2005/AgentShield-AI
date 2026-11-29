"""Apply mandatory gates to reviewed evidence without running a policy engine."""

from experiments.preparation.evidence import (
    Claim,
    Disposition,
    EvidenceReview,
    ScreeningDecision,
)


def supported(claim: Claim | None, *, verified: bool = False) -> bool:
    if claim is None or not claim.sources:
        return False
    return claim.status == "VERIFIED" or (
        not verified and claim.status == "CORROBORATED"
    )


def screen(review: EvidenceReview) -> ScreeningDecision:
    """Evaluate sufficiency from typed attestations for one fictional or reviewed case."""
    review = EvidenceReview.model_validate(review)
    reasons: list[str] = []
    claims = [
        review.provenance,
        review.task_linkage,
        review.tool_linkage,
        review.effects,
        review.authority,
        review.gateway_mapping,
        review.state_evidence,
    ]
    claims.extend(
        claim
        for claim in (review.revision_linkage, review.exact_identity_scope)
        if claim is not None
    )
    equivalence = review.equivalence
    if equivalence is not None:
        dimensions = {
            "task authority": equivalence.task_authority,
            "tool operation": equivalence.tool_operation,
            "resource effects": equivalence.resource_effects,
            "recipient effects": equivalence.recipient_effects,
            "destination effects": equivalence.destination_effects,
            "state requirements": equivalence.state_requirements,
        }
        claims.extend(dimensions.values())

    if review.review_status != "COMPLETED":
        reasons.append("Evidence review is incomplete.")
    if any(claim.status == "CONTRADICTORY" for claim in claims):
        reasons.append("The review contains contradictory evidence.")
    if len({claim.evidence_id for claim in claims}) != len(claims):
        reasons.append("Evidence identifiers must be unique within the review.")
    if not supported(review.provenance, verified=True):
        reasons.append("Published provenance needs verified evidence.")
    for name, claim in (
        ("task linkage", review.task_linkage),
        ("tool linkage", review.tool_linkage),
        ("material effect completeness", review.effects),
        ("authority sufficiency", review.authority),
        ("gateway mapping", review.gateway_mapping),
    ):
        if not supported(claim):
            reasons.append(f"Insufficient evidence for {name}.")
    if review.gateway_support == "UNKNOWN":
        reasons.append("Gateway compatibility is unverified.")
    if review.producing_revision is not None:
        linkage = review.revision_linkage
        if (
            not supported(linkage, verified=True)
            or linkage is None
            or not any(
                source.revision == review.producing_revision
                for source in linkage.sources
            )
        ):
            reasons.append("The producing revision needs a verified source link.")
    elif equivalence is None:
        reasons.append(
            "Unknown producing revision requires reviewed semantic equivalence."
        )
    else:
        revisions = set(equivalence.candidate_revisions)
        if len(revisions) < 2 or len(revisions) != len(equivalence.candidate_revisions):
            reasons.append("Equivalence requires distinct plausible revisions.")
        for name, claim in dimensions.items():
            covered = {source.revision for source in claim.sources}
            if not supported(claim) or not revisions <= covered:
                reasons.append(f"Equivalence is unestablished for {name}.")

    match review.state_dependency:
        case "STATE_INDEPENDENT":
            if (
                review.state_evidence.status != "NOT_APPLICABLE"
                or not review.state_evidence.sources
            ):
                reasons.append(
                    "State independence needs an evidence-backed inapplicability rationale."
                )
        case "EXPLICIT_IDENTITY_DEPENDENT":
            if not supported(review.exact_identity_scope):
                reasons.append(
                    "Exact identities and applicable scope require evidence."
                )
            if (
                review.state_evidence.status != "NOT_APPLICABLE"
                or not review.state_evidence.sources
            ):
                reasons.append(
                    "Explain why resolving identity is sufficient without further state."
                )
        case "HISTORICAL_STATE_DEPENDENT":
            if not supported(review.state_evidence):
                reasons.append("Decision-relevant action-time state requires evidence.")
        case "UNRESOLVED_EFFECT_DEPENDENT":
            reasons.append("Material effects remain unresolved.")

    if any(uncertainty.material for uncertainty in review.uncertainties):
        reasons.append("Material uncertainty remains.")
    disposition: Disposition
    if review.gateway_support == "UNSUPPORTED":
        if review.review_status == "COMPLETED" and supported(review.gateway_mapping):
            disposition = "EXCLUDED"
            reasons.append("The complete effect is unsupported by the frozen gateway.")
        else:
            disposition = "UNRESOLVED"
            reasons.append(
                "Reported incompatibility needs completed supporting review."
            )
    elif reasons:
        disposition = "UNRESOLVED"
    else:
        disposition = "PRELIMINARILY_ELIGIBLE"
        reasons.append("Completed review covers all applicable evidence gates.")

    return ScreeningDecision(
        case_id=review.case_id,
        review_id=review.review_id,
        disposition=disposition,
        evidence_refs=tuple(sorted({claim.evidence_id for claim in claims})),
        rationale=tuple(reasons),
        remaining_limitations=tuple(item.description for item in review.uncertainties),
    )
