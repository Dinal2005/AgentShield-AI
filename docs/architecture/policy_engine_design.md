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
