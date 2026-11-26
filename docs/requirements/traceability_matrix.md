# Requirements traceability matrix

Proposed evidence. Test IDs are defined in the [testing strategy](../evaluation/testing_strategy.md).

| Research objective | Requirement | Component | Test | Expected evidence |
| --- | --- | --- | --- | --- |
| RO-02 | FR-001 | Registry validation | T-01, T-05 | Strict validation and unknown tool outcomes |
| RO-02 | FR-002 | ContextReader | T-03, T-05 | Rejected substitution and stale binding |
| RO-02 | FR-003 | Static engine | T-02 | Frozen rule decision matrix |
| RO-02 | FR-004 | Context-aware engine | T-03 | Purpose and condition gates |
| RO-02 | FR-005 | ResourceScope | T-03 | Exact scope enforcement |
| RO-02 | FR-006 | RecipientScope and destination grants | T-01, T-03 | Multi-recipient and destination rejection |
| RO-02 | FR-007 | PolicyDecision | T-04 | Redacted stable reason |
| RO-02 | FR-008 | DecisionJournal | T-06 | Atomic inserts and restricted mutations |
| RO-02 | FR-009 | FastAPI adapter | T-05 | Access and status contract |
| RO-03, RO-04 | FR-010 | Offline harness | T-07 | Paired digest and label isolation |
| RO-02 | FR-011 | Optional dashboard | T-09 | Independent UI and unavailable-results state |
| RO-02 | FR-012 | API and deployment | T-10 | Execution and raw routes absent |
| RO-02 | NFR-001 | Context and provisioning boundaries | T-03, T-05 | Caller input cannot replace scope |
| RO-02 | NFR-002 | Journal and adapters | T-04, T-06 | Redaction and service role privileges |
| RO-03 | NFR-003 | Domain | T-04, T-07 | Repeatability at fixed inputs and time |
| RO-02 | NFR-004 | Configuration | T-07, T-10 | Invalid configuration prevents readiness |
| RO-02 | NFR-005 | AuthorisationService | T-06 | Fail-closed rollback |
| RO-04 | NFR-006 | Offline timing harness | T-08 | Policy and API measurement boundaries |
| RO-02 | NFR-007 | Optional dashboard | T-09 | Accessibility and responsive evidence |
| RO-02 | NFR-008 | Local deployment | T-10 | Single-host topology verified |

RO-01 is addressed by the [academic review](../research/literature_matrix.md), [historical linkage](../research/historical_task_linkage.md) and [threat model](threat_model.md). Those are documentary evidence.

## Phase 4A verification

All rows below are partial against the release acceptance criteria. The remaining release requirements have their planned tests above and were outside Phase 4A implementation.

| Requirement | Implementation module | Synthetic evidence and status | Remaining acceptance criteria |
| --- | --- | --- | --- |
| FR-001 | backend/domain/proposals.py, backend/registry/tools.py | test_tool_proposal.py and test_registry_and_policy_configuration.py passed | Translate typed errors and unsupported-tool outcome at the service boundary |
| FR-002, NFR-001 | backend/domain/context.py | test_trusted_context.py passed for immutable metadata, limits and validity | Controlled provisioning and authenticated caller/task binding |
| FR-003 | backend/policies/configuration.py | test_registry_and_policy_configuration.py passed for frozen rules and revisions | Evaluate allowlist and deny by default |
| FR-004, FR-005, FR-006 | backend/domain/context.py, backend/registry/tools.py | test_trusted_context.py and test_registry_and_policy_configuration.py passed for conditions, exact grants and typed effects | Resolve and enforce scope and conditions in the context-aware engine |
| FR-007, NFR-002 | backend/domain/decisions.py | test_decision_models.py passed for reason consistency, redaction and metadata | Compose decisions from evaluated rules, expose safe API fields, enforce audit retention |
| NFR-003 | backend/domain, backend/registry, backend/policies | Registry and policy determinism passed in synthetic unit tests and strict type checks | Verify reproducible engine decisions and paired research runs |
| NFR-004 | backend/domain/configuration.py, backend/policies/configuration.py | Invalid config cases passed in test_registry_and_policy_configuration.py | Validate release settings at adapter startup and configure secrets |

FR-012's scope boundary was verified by inspection for Phase 4A. Recheck runtime routes and dependencies during API integration. Unit fixtures are excluded from research use.

## Phase 4B verification

| Requirement | Implementation | Verified synthetic evidence | Remaining work |
| --- | --- | --- | --- |
| FR-001 | backend/registry/tools.py, backend/policies/static.py | Static tests verify typed envelope/argument errors and unsupported-tool DENY | Map failures and outcomes through the eventual API |
| FR-003 | backend/policies/static.py | Exact grants, empty or missing permissions, suite separation and invalid operation configuration verified | Freeze the approved research snapshot before held-out evaluation |
| FR-007, NFR-002 | backend/policies/static.py, backend/domain/decisions.py | Rule references, stable reasons, redaction and UTC decision metadata verified | Redacted API and journal adapters |
| NFR-003 | backend/policies/engine.py, backend/policies/static.py | Static outcomes and reasons repeat at identical inputs with no adapter dependencies | Context-aware and paired reproducibility verification |
| NFR-004 | backend/policies/static.py | Invalid snapshots and registry mismatches fail construction | Application configuration and readiness |
| NFR-006 | backend/policies/static.py | Monotonic microsecond conversion verified with a controlled clock | Independent policy-only and API timing harness |

Evidence comes from test_static_policy_engine.py and the existing Phase 4A suite. Scope-aware decisions, trusted caller binding, persistence and research effectiveness remain outside this verification.

## Phase 4C verification

| Requirement | Implementation | Verified synthetic evidence | Remaining work |
| --- | --- | --- | --- |
| FR-001, FR-003 | backend/policies/_baseline.py, backend/registry/tools.py | Paired allow and deny, shared typed errors and exact gate precedence | Verify deployment and paired manifest configuration |
| FR-002, NFR-001 | backend/domain/context.py, backend/policies/context_aware.py | Separate evidence, binding mismatch, inactive state, exact UTC validity and invalid provenance | Authenticated provisioning and revocation |
| FR-004 | backend/policies/context_aware.py | Purpose, exact operation, and absent, false, conflicting and unsupported conditions | Approve evidence sources and any additional condition vocabulary |
| FR-005, FR-006 | backend/policies/context_aware.py, backend/registry/tools.py | Every mapped resource and endpoint, namespace confinement and incomplete mapping denial | Verify historical tool effects and canonical identity evidence |
| FR-007, NFR-002, NFR-003 | backend/policies/_baseline.py, backend/policies/context_aware.py | Stable redacted reasons, context metadata and repeated decision agreement at fixed time | Service, audit and research reproducibility verification |
| NFR-006 | backend/policies/_baseline.py | Same engine timing boundary and monotonic microsecond conversion | Approved policy-only and API measurements |

Evidence is in test_context_aware_policy_engine.py alongside the unchanged Phase 4A and 4B tests. These are software checks.

## Phase 4D verification

| Requirements | Implementation and evidence | Remaining work |
| --- | --- | --- |
| FR-001, FR-003, NFR-003, NFR-004 | backend/domain/contracts.py and backend/policies/_baseline.py. Configured snapshots, disallowed identifiers, default denial and paired consistency verified in test_context_aware_policy_engine.py and the earlier suites. | Controlled configuration publication, wire parsing and readiness checks. |
| FR-002, FR-004, FR-005, FR-006, NFR-001 | backend/policies/context_aware.py. Rejected plain mappings, absent bindings and non-boolean facts. Verified grant removal and all-target scope checks. | Authenticated lookup, trusted fact provenance and revocation. |
| FR-007, FR-012, NFR-002 | Existing decision and shared baseline code. Verified redaction, typed failure behaviour and absence of network activity in the synthetic pair. | API error redaction, audit controls and final route inventory. |

See the [security verification report](../evaluation/security_verification.md) for SEC-001 through SEC-007 and exact coverage.

## Phase 4E verification

| Requirements | Implemented and verified in test_authorisation_service.py | Remaining acceptance criteria |
| --- | --- | --- |
| FR-001, FR-002, NFR-001 | AuthorisationService, IdentityProvider and ContextProvider reject override fields, check controlled identities and bind current context to caller, task and suite. | Production authentication, controlled administration and raw JSON parsing. |
| FR-004, FR-005, FR-006 | In-memory context revision and observation rules preserve scope and enforce freshness before existing engine checks. | Production provenance, historical schema review and distributed freshness. |
| FR-007, FR-008, NFR-002, NFR-005 | Redacted outcomes and append-before-return verified, including injected audit failure and local revocation ordering. | PostgreSQL durability, role enforcement and retention. |
| FR-003, FR-012, NFR-004 | PolicyProvider resolves one compatible contextual snapshot per suite. Tests reject static configuration, request selection and registry mismatch. No action or research interface was added. | Configuration publication and HTTP readiness checks. |

Software verification comprises 47 new service and adapter cases. FR-009 and the research evaluation pipeline remain pending.

## Phase 5A verification

| Requirements | Implemented evidence in tests/integration/test_local_api.py | Remaining work |
| --- | --- | --- |
| FR-001, FR-009, NFR-001 | backend/api/routes.py and schemas.py enforce the single bounded validation path and reject undeclared authority fields. | Production ingress and deployment limits. |
| FR-002, FR-003, FR-004, FR-005, FR-006 | backend/api/security.py and routes.py verify controlled local identity and preserve the same baseline, task binding, revocation and scoped engine checks through HTTP. | External identity and historical semantics verification. |
| FR-007, FR-008, NFR-002, NFR-005 | Redacted decision projections and errors, owner and auditor checks, bounded in-memory history and failure on journal capacity or unavailability. | Durable PostgreSQL journalling, access controls and retention. |
| FR-009, FR-012, NFR-004, NFR-008 | backend/api/app.py, settings.py and routes.py provide six documented local routes with loopback startup, controlled configuration and no execution routes. | Production security and adapter deployment. |

SEC-001 and SEC-002 remain passing. FR-010 and optional frontend work remain pending.

## Phase 5B verification

| Requirements | Verified PostgreSQL evidence | Remaining criteria |
| --- | --- | --- |
| FR-007, FR-008, NFR-005 | backend/database/journal.py and 0001_operational_journal. Real insert and deferred commit failures roll back both records. HTTP returns 503 with no decision. | Recovery from ambiguous commit and request idempotency if required. |
| FR-009, NFR-002 | PostgreSQL filters principal in owner and audit queries. Tests cover foreign and unknown reads, restricted audit access, bounded keysets and restart persistence. | Production identity, retention and database role review. |
| FR-002, FR-003, NFR-001, NFR-004 | Checked migration and registry binding, provisioned reviewed provenance, rejected insecure defaults, separated owner and runtime DDL rights. | Durable context lifecycle, facts and revocation. |
| NFR-008 | Verified dedicated PostgreSQL 16 Compose service and two loopback API starts. | Deployment hardening and operational monitoring. |

The opt-in suite is tests/integration/test_postgres_journal.py. No research record was used. FR-010 remains gated.

## Phase 6 verification

| Requirement | Implementation | Evidence and boundaries |
| --- | --- | --- |
| FR-007, FR-011 | Playground, decision result and history | T-09 Chrome fixture and live ALLOW, DENY and UUID retrieval. HTTP failures have distinct presentation. |
| FR-008, FR-009, NFR-002 | Audit UI and bearer session | T-05, T-06 and T-09. Live restricted operator, principal isolation and sign-out, plus fixture-tested opaque pagination. |
| FR-010, FR-011 | Research evaluation | T-09 verifies the pending state. Offline evaluation requires approval. |
| FR-012, NFR-001 | Fixed proposal fields and scoped routes | T-05, T-09 and T-10. Browser sends only the approved proposal envelope and exposes no tool execution. |
| NFR-006 | Engine duration label | T-09 checks the display path. Research timing remains pending T-08. |
| NFR-007 | Navigation, forms, controls and tables | T-09 Chromium viewport checks and keyboard navigation. Full accessibility review remains open. |
| NFR-008 | Loopback Vite, FastAPI and PostgreSQL | T-10 live demonstration and backend integration checks. |

See the [demonstration guide](../development/frontend_demo.md) for evidence and verification commands.

## Phase 7 requirements audit — 26 November 2026

The baseline priorities and acceptance criteria still apply. Verification below is for the declared local software scope. FR-010 and NFR-006 require separate research approval. See the [software evidence](../evaluation/software_verification_summary.md), [security regressions](../evaluation/security_verification.md) and [research gates](../research/research_readiness.md).

| ID | Requirement | Priority | Status | Implementation | Verification | Outstanding acceptance or scope |
| --- | --- | --- | --- | --- | --- | --- |
| FR-001 | Validate and canonicalise tool proposals against a versioned tool registry. | Must have | Verified | Domain proposals, registry and API schemas | Proposal, registry and local API tests | None for the declared synthetic registry. Historical tools require separate mapping. |
| FR-002 | Resolve separately reviewed task context for a bound caller and task. | Must have | Verified | Context provider, service and API credential binding | Trusted context, service and local API tests | None for local scope. Durable lifecycle remains outside this profile. |
| FR-003 | Evaluate fixed tool and operation pairs. | Must have | Partially verified | Static engine and configuration loader | Static rule matrix and loader tests | Freeze and approve the actual research allowlist. |
| FR-004 | Enforce trusted purpose, operation and explicit task conditions. | Must have | Verified | Context-aware engine and timed fact observations | Context engine and service tests | None for provisioned fictional evidence. Historical fact evidence remains open. |
| FR-005 | Enforce resource scopes. | Must have | Verified | Registry resource bindings and context-aware engine | Scope unit tests and fictional ALLOW and DENY | None for declared tool effects. Historical effect coverage remains open. |
| FR-006 | Enforce recipient and destination scopes. | Must have | Verified | Registry endpoint bindings and context-aware engine | Multi-target and unresolved endpoint unit tests | None for the declared synthetic schemas. |
| FR-007 | Return explainable ALLOW or DENY without invoking tools. | Must have | Verified | PolicyDecision and HTTP DecisionResponse | Decision model, endpoint and browser tests | None for the local release. |
| FR-008 | Persist minimal decisions and audit events. | Must have | Verified | PostgreSQL journal and Alembic constraints | Real commit, rollback, restart and privacy tests | None for the local transaction contract. |
| FR-009 | Expose a versioned decision API and restricted inspection endpoints. | Must have | Verified | FastAPI versioned router and credential boundary | Local HTTP and PostgreSQL tests plus live browser demonstration | None for the documented local endpoints. |
| FR-010 | Run both frozen policies on the same approved offline proposals. | Must have, subject to research approval | Pending | Proposed offline evaluation architecture | Protocol review only | Implement an approved paired runner, manifest and label isolation. |
| FR-011 | Provide a read-only dashboard and synthetic demonstration. | Could have | Verified | React dashboard and bounded session history | Playwright, live demo and independent API tests | None for the local dashboard contract. |
| FR-012 | Keep action execution and raw research record endpoints outside release scope. | Won't have for this release | Verified | API route and dependency inventory | Route inspection and local API tests | Maintain the exclusion in future phases. |
| NFR-001 | Isolate trusted context and policy configuration from untrusted input. | Must have | Verified | Controlled bootstrap and context lease | Strict domain, service and API isolation tests | None at the process-local boundary. Distributed authority is deferred. |
| NFR-002 | Minimise data and enforce least privilege and lifecycle controls. | Must have | Partially verified | Redacted API and append-only PostgreSQL role | HTTP redaction and real role tests | Approve retention and broader operational lifecycle controls. |
| NFR-003 | Keep policy logic deterministic and framework independent. | Must have | Verified | Framework-independent policy engine | Synthetic fixed-time static and context-aware tests and import review | Freeze the exact snapshots before research execution. |
| NFR-004 | Externalise secrets and validate configuration before serving. | Must have | Verified | Loopback API settings, DB configuration and Git exclusions | Configuration, startup and database-mode tests | None for the local configuration contract. |
| NFR-005 | Handle storage and service failures without issuing permissions. | Must have | Verified | Mandatory DecisionJournal and safe error adapter | Service fault tests and real commit and lock-wait failure checks | Ambiguous commit acknowledgement remains a documented limitation. |
| NFR-006 | Document policy-only and API measurement conditions. | Should have | Pending | Timing boundary documentation and draft analysis protocol | Code and protocol review | Approve the harness, capture paired durations and export versioned environment metadata. |
| NFR-007 | Make optional UI keyboard-accessible and responsive. | Could have | Verified | Responsive shell, keyboard navigation and labelled status | Playwright widths and live Chrome checks | Full assistive technology and cross-browser conformance remain outside current evidence. |
| NFR-008 | Keep deployment on a single local application and database. | Should have | Verified | Loopback FastAPI, Vite and Compose PostgreSQL | Live system startup and shutdown | None for the documented single-host topology. |
