# Security architecture

Proposed controls implement least privilege, complete mediation, fail-safe defaults, separation of duties, defence in depth and data minimisation. See [threat model](../requirements/threat_model.md) and [Saltzer and Schroeder](https://doi.org/10.1109/PROC.1975.9939).

| Boundary | Controls and residual risks |
| --- | --- |
| Caller and agent to API | Authenticate, enforce suite and object permissions, cap request size and validate arguments against reviewed schemas. Legitimate callers can still submit misleading proposals. |
| Tool content to context | Treat tool results and all agent text as untrusted. Only reviewers provision versioned scopes. Principal/task/suite binding prevents context substitution. Wrongly reviewed scope remains possible. |
| Registry and policy publication | Restrict writer role, review and freeze immutable revisions, validate references and configuration digests at publication and load. A compromised owner can still alter configuration. |
| Canonical action to policy | Resolve unambiguous namespaced identities, require every recipient and destination, reject stale context and missing evidence. The model may omit secondary effects. |
| Decision to audit store | Commit both rows together, append-only runtime privileges and redacted metadata. Return no approval when journalling fails. Privileged maintenance remains a trusted function. |
| Offline research to runtime | Keep archive, labels and outcomes out of runtime storage, API and engine input. Publish approved aggregates only. Poor operator separation can still leak held-out information. |

A future enforcement integration must mediate every action and bind any approval to its exact proposal and current verified scope. The proposed gateway issues decisions only. It cannot guarantee upstream or end-to-end attack prevention.
