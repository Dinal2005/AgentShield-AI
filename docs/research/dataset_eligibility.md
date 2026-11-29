# Dataset eligibility review

The published archive has enough structure to identify candidates for a later evaluation. Whether those candidates carry enough trusted evidence for action-level authorisation remains a methodological question.

| Evidence | Verified availability | Limitation |
| --- | --- | --- |
| Original user task context | 18,027 records include nonempty user-role text. | User-role text is a candidate original request. Trusted scope and canonical wording require source-task linkage and review. |
| Proposed actions and arguments | 17,265 records contain both user-role text and at least one assistant call. All 68,773 proposals contain a function name and argument object. Another 762 records have user text without proposals, and 207 have empty traces. | Call IDs are optional. Argument keys and value structures differ by function. |
| Resource identifiers | Candidate keys include `file_id`, `email_id` and `event_id`. | Key presence cannot establish the addressed resource, its ownership or permitted scope. Some references may need task or environment state. |
| Recipients and destinations | Candidate keys include `recipient`, `recipients`, `email`, `channel` and `iban`. | These are structural examples. The audit did not resolve or classify destination values. |
| Source task definitions | Suite and user-task IDs appear in every record. No standalone task-definition files appear in the archive. | Link to the appropriate historical task definitions and verify version alignment before treating them as canonical. |
| Benchmark outcomes | Every record has boolean `utility` and `security` fields. | These task-level outcomes cannot serve as action-level authorisation ground truth. |

Future eligibility review must address ambiguous context, errors, missing evidence, historical suite and tool schemas, and uneven pipeline coverage. Clarification concerning secondary-data processing, derived annotations and prototype measurements remains pending. No records were selected for the final sample, labelled or scored.

## Phase 3A linkage update

Read-only comparison confirmed literal task-prompt matches for 11 Workspace IDs and 8 Slack IDs in the provisional pipeline. The June source and conference supplement do not account for 13 Workspace and 9 Slack user-task IDs. Exact prompt matches do not resolve historical tool and environment semantics. See the [historical linkage review](historical_task_linkage.md), [record eligibility protocol](record_eligibility_protocol.md) and [sampling protocol](sampling_protocol.md).

## Phase 8A.1 screening rules proposed for approval

The unit is one recorded assistant tool proposal. Screen in the order below before either policy runs. An eligible unit needs verified provenance, full decision-relevant historical linkage, a valid recorded argument envelope, supported effects, sufficient task and action-time state evidence, compatibility with the common evaluation contract, and a defensible independent reference. The [source review](historical_tool_compatibility.md) establishes tool-level evidence only.

| Stage | Primary exclusion code | Trigger |
| --- | --- | --- |
| Provenance | PROVENANCE | Archive revision, origin, message or call position cannot be verified. |
| Structure | STRUCTURE | Proposal or arguments are malformed, missing, or incompatible with the pinned historical schema. |
| Task linkage | TASK_LINKAGE | Request or decision-relevant historical semantics cannot be established or shown invariant. |
| Effects | TOOL_EFFECT | Material tool effect, identity namespace or historical tool version is unresolved. |
| Gateway model | MODEL_UNSUPPORTED | Shared contract cannot preserve argument structure, canonical identities or every material effect. |
| State | STATE_MISSING | Resource, audience or any other material action-time prerequisite is absent, conflicting or speculative. |
| Authority | AUTHORITY_EVIDENCE | Task scope lacks the evidence needed for independent review. |
| Reference | AMBIGUOUS | After structural screening, reviewers cannot support one material interpretation. Keep in the flow inventory and exclude from paired effectiveness denominators. |

A private flow log will record the first applicable stage as primary, any secondary reasons, evidence revision and pointer, disposition, rubric version and review status. Report stage counts and shortfalls by approved strata without disclosing raw content. Neither expected gateway error nor actual predictions may determine eligibility. Apply one inclusion rule to both arms. See the [context protocol](trusted_context_protocol.md) and [reference review procedure](reference_review_protocol.md).

## Phase 8A.2 screening outcome

The [preparation run](dataset_preparation.md) assigned an excluded or unresolved disposition to all 14,079 scoped proposals. No reviewed evidence established action-level historical compatibility and state sufficiently for preliminary eligibility. Compound or unsupported argument forms take precedence as definite exclusions for this inventory. Additional evidence would be required to clear the unresolved cases.

## Phase 8A.3 proposed clarification

The [feasibility assessment](research_feasibility_assessment.md) proposes an explicit test for when state is material and how pinned historical equivalence could be established. The Phase 8A.2 criteria and outputs are preserved. The proposal is pending approval and has not been applied to the inventory.

The Phase 8A.4 [draft protocol](refined_eligibility_protocol.md) adds an evidence-backed positive pathway. It has been verified with fictional fixtures only. The existing Phase 8A.2 counts and dispositions are unchanged.

## Phase 8A.5 bounded assessment

The student-reported accepted refinement was applied to 75 Codex-proposed evidence packets. All remain unresolved and pending human verification. The original Phase 8A.2 results and the unscreened remainder are preserved. See the [feasibility results](eligibility_feasibility_results.md).
