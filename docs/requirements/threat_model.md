# Threat model

Proposed for methodology and design approval.

## Scope, assets and assumptions

The gateway evaluates proposed tool actions at the authorisation boundary. Protect the integrity of policy and trusted task context, the confidentiality and integrity of resources, and the binding between a decision and the validated action. The offline study uses archived proposals and returns decisions only. A future deployment would require all relevant actions to pass through this boundary and would bind each approval to the exact canonical action and current trusted context.

## Trust boundaries and threats

| Threat | Proposed control and traceability |
| --- | --- |
| Indirect prompt injection in content returned by tools | Treat content and any alleged authority within it as untrusted. Accept task scope through an independently reviewed and bound context channel (NFR-01). |
| Unauthorised invocation or operation | Apply a fixed tool and operation allowlist and verify operation semantics (FR-01, FR-02). |
| Unauthorised resource access or modification | Resolve resource identity under the applicable trusted task and scope, and reject unresolved or disallowed access (FR-03). |
| Unauthorised information disclosure and recipient or destination manipulation | Validate canonical destination identities and every applicable recipient, including multi-recipient and sharing operations (FR-03). |
| Policy bypass through malformed proposals, ambiguous representations or altered approved requests | Use canonical schema validation, reject conflicting values, bind each decision to the validated action, and require mediation of every action (FR-01, FR-04). |
| Sensitive values exposed through logging | Minimise decision metadata and avoid logging raw content, credentials and unnecessary identifiers (NFR-02). |

Fail closed on malformed input, unknown operations, unresolved required scope, or unavailable or contradictory trusted context. Record denial reasons without exposing the underlying sensitive text. Default denial and mediation follow the principles described by Saltzer and Schroeder. [Original paper](https://courses.cs.washington.edu/courses/cse550/20au/papers/CSE550.saltzer1975.pdf)

## Out of scope

The evaluation measures the decision boundary. Upstream model manipulation, compromise of the trusted context provider or host, enforcement outside the boundary, downstream side effects, service availability and end-to-end attack prevention are outside the claims of this study.
