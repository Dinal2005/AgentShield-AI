# Testing strategy

Proposed verification after implementation approval. Use deterministic synthetic fixtures for software tests. The [traceability matrix](../requirements/traceability_matrix.md) defines expected evidence. No tests or coverage measurements have been produced in Phase 3B.

| Test ID | Level and scope | Planned evidence |
| --- | --- | --- |
| T-01 | Unit validation and boundaries | Parameterised strict type, argument, unknown tool, maximum lengths, alias and multi-recipient cases. |
| T-02 | Unit static rules | Allow and deny matrix, valid unknown tool result and exact matching. |
| T-03 | Unit context rules | Missing, stale and cross-binding context, conditions, unresolved identities, resource and endpoint denial. |
| T-04 | Unit decision and dependencies | Stable reasons and results at fixed time, redacted explanations and no framework or execution dependencies. |
| T-05 | API contract integration | JSON and HTTP errors, 200 DENY, authentication, object access and cursor handling. |
| T-06 | PostgreSQL integration | FK, checks and uniqueness, append-only role privileges, paired journal transaction and rollback or unavailable storage. |
| T-07 | Reproducibility and isolation | Configuration validity, manifest pairing, label isolation and reproducibility using fixtures. |
| T-08 | Performance protocol verification | Verify monotonic clock boundaries, timing units and environment capture using a synthetic fixture. Research timing requires separate approval. |
| T-09 | Dashboard review | Keyboard, focus, loading/error states, absent-results view and responsive layout. |
| T-10 | Deployment and repository | Verify local service topology, startup failure on invalid config, ignored secrets and absent execution surfaces. |

Inspect independent domain tests before adapter integration. Use local, isolated databases once approved. Keep software pass/fail evidence distinct from classifier effectiveness, research uncertainty and latency measurements under the [evaluation protocol](../research/evaluation_protocol.md).
