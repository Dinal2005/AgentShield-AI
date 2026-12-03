# Consolidated requirements traceability

Scope is the frozen local demonstrator and current research prerequisites. Retains the prior acceptance criteria. Software results summarise historical evidence. See the [original audit](../requirements/traceability_matrix.md#phase-7-requirements-audit--26-november-2026), [software evidence](final_software_evaluation.md) and [dataset feasibility](dataset_feasibility_evaluation.md).

| ID | Requirement | Implementation | Verification method | Supporting evidence | Actual result | Status | Remaining limitation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FR-001 | Validate and canonicalise tool proposals against a versioned tool registry. | Domain proposals, registry and API schemas | Software test and evidence review | Proposal, registry and local API tests | Accepted well-formed canonical input and rejected invalid arguments. | VERIFIED | None for the declared synthetic registry. Historical tools require separate mapping. |
| FR-002 | Resolve separately reviewed task context for a bound caller and task. | Context provider, service and API credential binding | Software test and evidence review | Trusted context, service and local API tests | Rejected substituted, foreign, stale and revoked context. | VERIFIED | None for local scope. Durable lifecycle remains outside this profile. |
| FR-003 | Evaluate fixed tool and operation pairs. | Static engine and configuration loader | Software test and evidence review | Static rule matrix and loader tests | Verified exact static permission behaviour on fictional configurations. | PARTIALLY_VERIFIED | Freeze and approve the actual research allowlist. |
| FR-004 | Enforce trusted purpose, operation and explicit task conditions. | Context-aware engine and timed fact observations | Software test and evidence review | Context engine and service tests | Applied task scope and denied missing or stale facts. | VERIFIED | None for provisioned fictional evidence. Historical fact evidence remains open. |
| FR-005 | Enforce resource scopes. | Registry resource bindings and context-aware engine | Software test and evidence review | Scope unit tests and fictional ALLOW and DENY | Denied out-of-scope resources and evaluated the fictional demonstration. | VERIFIED | None for declared tool effects. Historical effect coverage remains open. |
| FR-006 | Enforce recipient and destination scopes. | Registry endpoint bindings and context-aware engine | Software test and evidence review | Multi-target and unresolved endpoint unit tests | Denied disallowed or unresolved multi-target identities. | VERIFIED | None for the declared synthetic schemas. |
| FR-007 | Return explainable ALLOW or DENY without invoking tools. | PolicyDecision and HTTP DecisionResponse | Software test and evidence review | Decision model, endpoint and browser tests | Verified redacted reason codes, metadata and proposal-only decisions. | VERIFIED | None for the local release. |
| FR-008 | Persist minimal decisions and audit events. | PostgreSQL journal and Alembic constraints | Software test and evidence review | Real commit, rollback, restart and privacy tests | Verified atomic paired writes, rollback and restart persistence. | VERIFIED | None for the local transaction contract. |
| FR-009 | Expose a versioned decision API and restricted inspection endpoints. | FastAPI versioned router and credential boundary | Software test and evidence review | Local HTTP and PostgreSQL tests plus live browser demonstration | Verified authenticated and capability-scoped APIs and owned lookups. | VERIFIED | None for the documented local endpoints. |
| FR-010 | Run both frozen policies on the same approved offline proposals. | Proposed offline evaluation architecture | Protocol and evidence review | Protocol review only | No eligible frame or paired research run established. | NOT_VERIFIED | Implement an approved paired runner, manifest and label isolation. |
| FR-011 | Provide a read-only dashboard and synthetic demonstration. | React dashboard and bounded session history | Software test and evidence review | Playwright, live demo and independent API tests | Passed browser tests and rendered the pending research state. | VERIFIED | None for the local dashboard contract. |
| FR-012 | Keep action execution and raw research record endpoints outside release scope. | API route and dependency inventory | Software test and evidence review | Route inspection and local API tests | Confirmed the scoped API has no raw research or execution route. | VERIFIED | Maintain the exclusion in future phases. |
| NFR-001 | Isolate trusted context and policy configuration from untrusted input. | Controlled bootstrap and context lease | Software test and evidence review | Strict domain, service and API isolation tests | Verified untrusted input cannot supply the trusted policy context. | VERIFIED | None at the process-local boundary. Distributed authority is deferred. |
| NFR-002 | Minimise data and enforce least privilege and lifecycle controls. | Redacted API and append-only PostgreSQL role | Software test and evidence review | HTTP redaction and real role tests | Verified redaction and restricted SQL role, with lifecycle work open. | PARTIALLY_VERIFIED | Approve retention and broader operational lifecycle controls. |
| NFR-003 | Keep policy logic deterministic and framework independent. | Framework-independent policy engine | Software test and evidence review | Synthetic fixed-time static and context-aware tests and import review | Verified deterministic decision logic for fixed synthetic inputs. | VERIFIED | Freeze the exact snapshots before research execution. |
| NFR-004 | Externalise secrets and validate configuration before serving. | Loopback API settings, DB configuration and Git exclusions | Software test and evidence review | Configuration, startup and database-mode tests | Verified loopback startup and fail-closed configuration checks. | VERIFIED | None for the local configuration contract. |
| NFR-005 | Handle storage and service failures without issuing permissions. | Mandatory DecisionJournal and safe error adapter | Software test and evidence review | Service fault tests and real commit and lock-wait failure checks | Verified service errors on rejected writes and bounded lock failures. | VERIFIED | Ambiguous commit acknowledgement remains a documented limitation. |
| NFR-006 | Document policy-only and API measurement conditions. | Timing boundary documentation and draft analysis protocol | Protocol and evidence review | Code and protocol review | Instrumented engine duration and documented boundaries. No approved comparative timing run. | NOT_VERIFIED | Approve the harness, capture paired durations and export versioned environment metadata. |
| NFR-007 | Make optional UI keyboard-accessible and responsive. | Responsive shell, keyboard navigation and labelled status | Software test and evidence review | Playwright widths and live Chrome checks | Verified keyboard interaction and four viewport widths in Chrome. | VERIFIED | Full assistive technology and cross-browser conformance remain outside current evidence. |
| NFR-008 | Keep deployment on a single local application and database. | Loopback FastAPI, Vite and Compose PostgreSQL | Software test and evidence review | Live system startup and shutdown | Verified local browser, API and PostgreSQL topology. | VERIFIED | None for the documented single-host topology. |

**Totals:** 16 VERIFIED, 2 PARTIALLY_VERIFIED, 2 NOT_VERIFIED and 0 NOT_APPLICABLE. FR-010 and NFR-006 retain their research gates. No efficacy requirement was verified.

## Phase 10D reassessment

The table preserves the frozen assessment and its original acceptance criteria. The following evidence extends the local demonstrator:

| Requirement | Phase 10D evidence | Status |
| --- | --- | --- |
| FR-004, FR-006 | Controlled synthetic sharing tests verified an approved destination and denied an unapproved destination or missing, false or expired review evidence. | VERIFIED for declared fictional effects. Live enterprise sharing and facts provisioning remain outside the current catalogue. |
| FR-005 | Existing resource identity scope remains enforced. Explicit sensitivity is an open proposal gap beyond the current resource-scope criterion. | VERIFIED for exact resource scope. |
| FR-007, FR-012 | Authorisation remains explainable. The optional post-journal continuation issues only inert receipts and has no public execution route or external adapter. | VERIFIED within the local demonstration scope. |
| FR-008, NFR-005 | PostgreSQL tests cover acknowledged writes, paired audit persistence and withholding simulation on failed acknowledgement. | VERIFIED for the local transaction contract. |
| FR-011 | Browser verification distinguishes receipts, decisions and aggregate research evidence. | VERIFIED. |
| FR-010, NFR-006 | Fictional comparisons and measured demonstration durations supply software evidence only. No eligible paired AgentDojo run or controlled timing evaluation exists. | NOT_VERIFIED. |

Totals remain 16 verified, two partially verified and two not verified.

## Phase 10D.1 sensitivity alignment

FR-005 now has direct evidence for independent sensitivity enforcement. Two identities matched exact scope. The contextual engine allowed the public resource and denied the restricted one. A public resource outside exact scope still failed its scope check. See [sensitivity verification](security_verification.md#phase-10d1-resource-sensitivity). Destination and verified-condition evidence remains in the sharing test harness. The 16 verified, two partially verified and two not verified requirements retain their status. FR-010 and NFR-006 remain unverified.

## Phase 10E final mapping

The local implementation remains 16 verified, two partially verified and two not verified against the consolidated acceptance criteria. The [proposal alignment matrix](../submission/proposal_alignment.md) adds the original objectives and deliverables alongside their implementation evidence. The fictional comparison does not close FR-010 or NFR-006.
