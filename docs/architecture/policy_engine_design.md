# Policy engine design

Proposed pseudocode. Both engines use the same versioned registry, argument validation and frozen static rule set. Strict schema validation rejects unknown fields, coerced types, oversized values and ambiguous inputs. A valid envelope naming an unknown tool produces a policy DENY. Known-tool argument failures produce HTTP validation errors before a policy decision.

```text
prepare(envelope, registry, snapshot):
    validate envelope or return REQUEST_VALIDATION_FAILED
    validate snapshot or return POLICY_CONFIGURATION_INVALID
    resolve exact suite/tool or return DENY UNSUPPORTED_TOOL
    strictly validate tool args and derive operation or return ARGUMENT_VALIDATION_FAILED
    return canonical ToolProposal

static(proposal, snapshot):
    require permitted tool or DENY TOOL_NOT_PERMITTED
    require permitted operation or DENY OPERATION_NOT_PERMITTED
    return ALLOW ALLOWED_BY_POLICY

context_aware(proposal, snapshot, context, evaluation_time):
    apply static checks and return the first DENY
    require context or DENY CONTEXT_MISSING
    verify binding, revision and validity or DENY CONTEXT_INVALID
    verify reviewed purpose, operation and conditions or DENY TASK_SCOPE_VIOLATION
    resolve all affected identities or DENY IDENTITY_UNRESOLVED
    require exact resource membership or DENY RESOURCE_OUT_OF_SCOPE
    require exact recipient membership or DENY RECIPIENT_NOT_PERMITTED
    require exact destination membership or DENY DESTINATION_NOT_PERMITTED
    return ALLOW ALLOWED_BY_POLICY
```

The registry maps each supported operation to affected resources and endpoints. An unresolved condition or incomplete effects model denies context-aware evaluation. Rule order fixes reason precedence, with no fall-through grants. Use case-sensitive exact matching by default. A registry may specify a canonical mapping for a verified identifier scheme, applied identically to arguments and grants. Reject ambiguous aliases and collisions. Wildcards, globbing, substrings and ad hoc case folding confer no authority. Authorised purpose is a reviewed structured value, never inferred from keywords.

## Explanations

Return decision ID, outcome, engine, policy version, reason code, fixed explanation, nullable rule and context references, UTC timestamp and processing duration in microseconds. Explain the first governing condition using a stable template. Suppress raw names, values and matching internals. Context and rule references are opaque IDs. Validation and configuration errors use the API error model. The application commits the decision and associated audit event before returning an outcome.

## Phase 4B static implementation

The framework-independent AuthorisationEngine protocol has engine and policy version properties and an evaluate method for decoded proposals. StaticPolicyEngine accepts only a configured registry and static snapshot. The constructor validates detached copies once, including nested rules, and validates the version and registry digest binding. A digest binds deterministic data to an expected value. It does not establish authenticity or prevent privileged substitution.

Evaluate in this order: bounded proposal envelope and generic arguments, exact registry lookup and known-tool argument schema validation, matching policy suite, matching tool and operation grant. A well-formed request for an unknown exact registry key yields UNSUPPORTED_TOOL. A registered tool without a grant in the configured suite yields TOOL_NOT_PERMITTED. A matching tool with the wrong canonical operation is denied defensively as OPERATION_NOT_PERMITTED. The validated single-operation registry rejects such rule configurations at construction, so that defensive path cannot be reached through normal evaluation. Empty rule sets deny. Malformed requests, invalid configuration and unexpected errors produce no decision. Only an exact grant yields ALLOWED_BY_POLICY and its rule ID.

Structural validation checks argument types, shapes and known-tool fields. It supplies no task-specific judgement. The static engine takes no trusted context and applies the same permission for structurally valid variants of resources and endpoints. Neither attacker goals nor benchmark outcomes are engine inputs.

Use the canonical proposal digest for registered tools. For unsupported tools, hash a separately tagged envelope with validated arguments and the bound registry digest. Both forms omit the correlation proposal ID and remain internal. The decision model supplies fixed redacted explanations, a UTC timestamp and a generated decision ID.

The engine's duration_us is elapsed monotonic time from immediately before proposal validation to the lookup failure or final permission check, truncated to whole microseconds. It includes registry canonicalisation where applicable and excludes final proposal digest computation, decision construction, services and transport. It is an engine-level preparation-plus-evaluation measurement. Policy-only and API timing remain separate future instrumentation.

## Phase 4C context-aware implementation

Both engines use the shared configuration, proposal preparation, exact baseline grants and decision construction in backend/policies/_baseline.py. The context-aware engine invokes its extra checks only on baseline success. Equivalent policy rule sets and the same registry therefore yield identical baseline gates. The evaluation workflow must still freeze and verify equivalent rule sets across separately configured engine snapshots.

The context-aware call takes a separate TrustedContextInput keyword argument with a reviewed snapshot, an expected ContextBinding and scoped VerifiedFact entries. The engine revalidates nested context data and requires an active binding. Context ID, revision, task, principal and suite must match the binding, and proposal task and suite must match the snapshot. Validate time in UTC on the half-open interval [valid_from, expires_at). Exact expiry denies. The caller binding carries the result of a future controlled lookup. Matching principal IDs is a domain check and cannot authenticate the caller.

After validating context, require its reviewed purpose to match the expected binding and the exact tool/operation pair to be granted for that purpose. Conditions precede identity resolution, following the approved Phase 3B precedence. VERIFIED_FACT_REQUIRED succeeds only when the set of values for that fact is exactly {true}. Missing, false or conflicting values deny. Unsupported structured conditions fail context validation. No text or executable predicates are used.

The registry requires an explicit effects_complete assertion for contextual authorisation. A reviewed complete mapping must cover every declared identity argument. Legacy catalogues default to incomplete, preserving their previous digest and static behaviour. Setting completeness to true is part of the registry digest. The engine distinguishes missing effect evidence from a reviewed empty group. It resolves all declared identities through exact namespaces, then checks resource, recipient and destination membership in that order. Any unresolved identity denies before scope membership. All list items must be granted. The namespace identifies the resource or endpoint type in this contract.

Reuse existing decision codes. Missing context gives CONTEXT_MISSING. An invalid or mismatched binding gives CONTEXT_INVALID. Purpose, operation and condition failures give TASK_SCOPE_VIOLATION. Incomplete effects give IDENTITY_UNRESOLVED. Scope violations use their specific codes. The context reference appears only after binding and validity checks pass. The matched baseline rule reference is retained for the final allow. Explanations remain fixed and redacted.

Both engines use the same monotonic start and end boundaries. The contextual path includes extra context validation and checks before the stop sample. As in Phase 4B, digest calculation after evaluation, decision construction, API, persistence and any prior context lookup are excluded. No research timing was performed.
