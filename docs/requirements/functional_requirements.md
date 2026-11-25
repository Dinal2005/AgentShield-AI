# Functional requirements

Proposed Phase 3B baseline. MoSCoW priorities apply to the proposed release.

| ID | Requirement | Rationale | Priority | Acceptance criteria | Objective | Verification |
| --- | --- | --- | --- | --- | --- | --- |
| FR-001 | Validate and canonicalise tool proposals against a versioned tool registry. | Apply a common input contract. | Must have | Malformed envelopes and known-tool argument violations yield typed errors. Unknown well-formed tools yield DENY. | RO-02 | Schema and boundary tests |
| FR-002 | Resolve separately reviewed task context for a bound caller and task. | Protect scope from agent input. | Must have | A caller cannot substitute scope or read another caller's context. Expired context cannot authorise. | RO-02 | Context isolation tests |
| FR-003 | Evaluate fixed tool and operation pairs. | Provide a defensible static comparison. | Must have | Only frozen allowlist pairs are allowed after shared validation. | RO-02 | Rule matrix tests |
| FR-004 | Enforce trusted purpose, operation and explicit task conditions. | Bind actions to verified task intent. | Must have | Missing or conflicting evidence denies an otherwise eligible action. | RO-02 | Condition tests |
| FR-005 | Enforce resource scopes. | Prevent out-of-scope access or modification. | Must have | Every affected resource must resolve and match the applicable exact grant. | RO-02 | Resource boundary tests |
| FR-006 | Enforce recipient and destination scopes. | Limit information transfer. | Must have | A single unresolved or disallowed endpoint denies the entire proposal. | RO-02 | Multi-target rule tests |
| FR-007 | Return explainable ALLOW or DENY without invoking tools. | Make decisions inspectable. | Must have | Response includes policy version, reason and timing. No execution adapter exists in the release. | RO-02 | Result contract tests |
| FR-008 | Persist minimal decisions and audit events. | Support accountability. | Must have | Decision and audit reference commit together before the API returns a decision. | RO-02 | Transaction and privacy tests |
| FR-009 | Expose a versioned decision API and restricted inspection endpoints. | Support local integration and review. | Must have | Authorisation, policy and audit contracts enforce access and distinguish DENY from HTTP errors. | RO-02 | API contract tests |
| FR-010 | Run both frozen policies on the same approved offline proposals. | Enable a reproducible paired comparison. | Must have, subject to research approval | Identical proposal digests and policy revisions are recorded. References join only in analysis. | RO-03, RO-04 | Manifest and isolation checks |
| FR-011 | Provide a read-only dashboard and synthetic demonstration. | Help users inspect decisions. | Could have | Dashboard handles unavailable results and can be omitted without affecting either engine. | RO-02 | UI checks |
| FR-012 | Keep action execution and raw research record endpoints outside release scope. | Limit exposure and preserve study boundaries. | Won't have for this release | API inventory and dependencies contain no action dispatcher or raw archive route. | RO-02 | Scope inspection |

Legacy FR-01 through FR-05 correspond respectively to FR-001, FR-003, FR-002/004/005/006, FR-007 and FR-010. Stable IDs above are used in new design work.
