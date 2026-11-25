# Non-functional requirements

Proposed Phase 3B baseline. Research targets and latency budgets remain pending protocol approval.

| ID | Requirement | Rationale | Priority | Acceptance criteria | Objective | Verification |
| --- | --- | --- | --- | --- | --- | --- |
| NFR-001 | Isolate trusted context and policy configuration from untrusted input. | Protect authorisation integrity. | Must have | Only controlled provisioning writes reviewed scope. Cross-principal substitution is rejected. | RO-02 | Access and trust-boundary tests |
| NFR-002 | Minimise data and enforce least privilege and lifecycle controls. | Limit disclosure and protect audit evidence. | Must have | API and logs omit raw arguments and records. App roles cannot mutate decisions or audits. | RO-02 | Role, retention and payload review |
| NFR-003 | Keep policy logic deterministic and framework independent. | Support reproducibility and isolated testing. | Must have | Identical inputs, policy snapshot and evaluation instant yield the same result and reason with no framework imports. | RO-03 | Repeatability and dependency tests |
| NFR-004 | Externalise secrets and validate configuration before serving. | Avoid unsafe defaults and embedded credentials. | Must have | Invalid configuration prevents readiness. Local secrets remain ignored. | RO-02 | Startup and repository checks |
| NFR-005 | Handle storage and service failures without issuing permissions. | Preserve fail-closed behaviour. | Must have | Unavailable audit persistence returns a service error. No approval escapes a failed transaction. | RO-02 | Fault injection with local fakes |
| NFR-006 | Document policy-only and API measurement conditions. | Make overhead interpretable. | Should have | Proposed harness exports paired raw durations and versioned environment metadata after approval. | RO-04 | Timing contract review |
| NFR-007 | Make optional UI keyboard-accessible and responsive. | Support usable review across devices. | Could have | Keyboard navigation, visible focus, labelled status and narrow layouts verified. | RO-02 | Accessibility inspection |
| NFR-008 | Keep deployment on a single local application and database. | Fit project operating scope. | Should have | No external broker or distributed policy service is required. | RO-02 | Deployment review |

Legacy NFR-01 through NFR-04 map to NFR-001 through NFR-004 respectively.
