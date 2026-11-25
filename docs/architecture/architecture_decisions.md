# Architecture decisions

Proposed design decisions for Phase 3B review.

| ID | Decision and rationale | Alternative and trade-off |
| --- | --- | --- |
| ADR-001 | Modular monolith with a pure domain, adapter ports and a separate offline process. Keeps deployment small and policies testable. | Microservices increase deployment, tracing and consistency work. The monolith shares a runtime failure domain. |
| ADR-002 | Fixed tool-operation allowlist shared by both policy engines. Attribute differences to additional context checks. | A name-only baseline is simpler but misses plausible static operation controls. |
| ADR-003 | Controlled context lookup bound to authenticated caller and task. | Inline permissions are simpler to submit but cannot establish authority. Controlled provisioning adds review effort. |
| ADR-004 | Store minimal operational decision metadata with append-only privileges. Keep research cases, labels and outcomes offline. | One database simplifies joins but increases exposure and leakage risk. Offline artifacts require versioned manifests. |
| ADR-005 | Closed response taxonomy and atomic journal for runtime decisions. | Asynchronous audit reduces request overhead but adds a failure window and infrastructure. |
| ADR-006 | Local optional dashboard and read-only aggregate research export. | A built-in evaluation API would expand access control and retention scope. |
