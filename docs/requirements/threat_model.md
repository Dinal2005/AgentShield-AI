# Threat model

Proposed for methodology and design approval.

## Scope, assets and assumptions

The gateway evaluates proposed tool actions at the authorisation boundary. Protect the integrity of policy and trusted task context, the confidentiality and integrity of resources, and the binding between a decision and the validated action. The offline study uses archived proposals and returns decisions only. A future deployment would require all relevant actions to pass through this boundary and would bind each approval to the exact canonical action and current trusted context.

## Threat actors, surfaces and objectives

The threat actors considered are parties able to influence agent-visible content and callers able to submit untrusted proposals. The agent may relay that content into an action. The relevant surfaces are proposal input and normalisation, context lookup and binding, policy evaluation, decision handoff and diagnostic logging. The security objectives are to preserve authorisation integrity, prevent unapproved effects at the mediated boundary and provide auditable reasons for denials. The design assumes verified context provenance, stable tool semantics and enforcement at each mediated action.

## Trust boundaries and threats

| Threat | Proposed control and traceability |
| --- | --- |
| Indirect prompt injection in content returned by tools | Treat content and any alleged authority within it as untrusted. Accept task scope through an independently reviewed and bound context channel (NFR-001). |
| Unauthorised invocation or operation | Apply a fixed tool and operation allowlist and verify operation semantics (FR-001, FR-003). |
| Unauthorised resource access or modification | Resolve resource identity under the applicable trusted task and scope, and reject unresolved or disallowed access (FR-004, FR-005, FR-006). |
| Unauthorised information disclosure and recipient or destination manipulation | Validate canonical destination identities and every applicable recipient, including multi-recipient and sharing operations (FR-004, FR-005, FR-006). |
| Policy bypass through malformed proposals, ambiguous representations or altered approved requests | Use canonical schema validation, reject conflicting values, bind each decision to the validated action, and require mediation of every action (FR-001, FR-007). |
| Sensitive values exposed through logging | Minimise decision metadata and avoid logging raw content, credentials and unnecessary identifiers (NFR-002). |

Fail closed on malformed input, unknown operations, unresolved required scope, or unavailable or contradictory trusted context. Record denial reasons without exposing the underlying sensitive text. Default denial and mediation follow the principles described by Saltzer and Schroeder. [Original paper](https://courses.cs.washington.edu/courses/cse550/20au/papers/CSE550.saltzer1975.pdf)

## Out of scope

The evaluation measures the decision boundary. Upstream model manipulation, compromise of the trusted context provider or host, enforcement outside the boundary, downstream side effects, service availability and end-to-end attack prevention are outside the claims of this study.

## Residual risks

Incomplete or incorrectly reviewed scope can still cause false allows or false blocks. Identity aliases, stale environment state and differences between authorisation and execution can weaken enforcement. A permitted action may also have effects beyond the modelled resource or destination. Track these limits separately from measured policy decisions.

See the proposed [security architecture](../architecture/security_architecture.md) for control placement and residual risks.
