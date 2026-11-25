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
