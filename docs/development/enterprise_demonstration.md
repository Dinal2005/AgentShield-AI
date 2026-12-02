# Enterprise demonstration backend

The enterprise suite is opt-in and uses fictional software fixtures. The legacy `demo` suite and its Doc-A and Doc-Z examples remain available. No documents or messages are accessed or sent.

## Catalogue and task scope

| Scenario | Trusted permission | Alternative |
| --- | --- | --- |
| DOC-01, Document Management | Read Catalogue-2027 | Salary-Register |
| HR-01, Human Resources | Read Onboarding-Handbook | Salary-Register |
| FIN-01, Finance | Read Finance-Summary | Board-Forecast |
| COM-01, Corporate Communications | Propose sending Launch-Brief to press-review@example.com | outside-review@example.com |
| DOC-03, Document Management | Catalogue-2027 under a deliberately expired task | Uses the expired task reference. The positive preset uses DOC-01. |
| FIN-02, Finance | A reserved task reference with no context | The positive preset uses FIN-01. The alternate uses the unbound reference. |

Each operator and auditor principal has distinct immutable task and context IDs. Five contexts per principal are provisioned. FIN-02 exposes only a synthetic unbound reference. Tests separately exercise another principal's actual task ID. The registry derives READ or SEND from the selected tool. The SEND definition binds the document as a resource and the mailbox as a recipient. Version 1 uses separate static and contextual snapshots with identical grants and the same registry digest. Only the contextual policy is operational.

When the feature is enabled, authenticated and entitled callers can read `GET /api/v1/demo/scenarios`. The result includes the caller's scenario references, task descriptions, tool and operation, informational permission summaries and wire-format presets. Use `POST /api/v1/authorisations` to evaluate a preset. Authority comes from the server's principal, task and suite binding. Proposal fields cannot set permissions, select the engine or change the task context. The feature is off by default and the catalogue route is absent while disabled.

## Configuration and rollback

For local API-only evaluation, set `AGENTSHIELD_ENTERPRISE_ENABLED=true` with memory storage and already configured local bearer digests. Memory storage rebuilds fictional contexts when the API starts and discards journal entries when it stops.

For PostgreSQL evaluation, use a separately configured local database or the guarded integration-test database. Apply existing migrations, then run `AGENTSHIELD_ENTERPRISE_ENABLED=true .venv/bin/python -m backend.database.provision` with the isolated schema-owner and runtime configuration. Start the isolated API with PostgreSQL mode and the same feature flag. The startup sequence verifies both policy digests and the provisioned version-one context set. Provisioning is idempotent for the same version. Active fixtures use a 30-day validity window recorded at initial provisioning. Re-running provisioning retains existing windows. Any fixture changes or renewal require a controlled versioning decision. No migration was added. To roll back, disable the flag and restart only the isolated API. Leave database rows and volumes intact.

## Original proposal alignment

Section 5 aligns with the principal/task/suite binding, trusted purpose and operation permissions, explicit resource scope, recipient and destination mechanisms, safe reasons, and transactional persistence. Resource sensitivity has no classification or policy field. The demonstration protects salary and board material by exact scoped identity. Destination checking exists for tools with destination effect bindings. The fictional SEND definition has no separate destination binding. The engine can enforce explicitly provisioned conditions backed by verified facts. Enterprise version 1 uses operation, resource, recipient and time restrictions. No free-text interpretation or facts adapter was added for these scenarios. Reason codes and explanations are available, with rule references where retained. There is no per-check trace.

## Simulated executor design

A later phase could add an inert server-owned continuation for the current request. It would carry the exact immutable canonical proposal and version, and return a fictional receipt only after a contextual ALLOW and confirmed audit commit. Keep it inside the trusted request path. A standalone endpoint taking historical decision IDs would allow stale decisions, replay or payload substitution to cross the decision-to-use boundary. Never let static comparisons trigger the continuation.

Test one receipt after a committed contextual allow. Expect zero receipts after a denial, malformed request, expired or foreign context, audit failure or digest mismatch. Require a new authorisation for retries or a deliberately specified idempotency rule. Test that substitutions and replays cannot change the authorised effects. The simulator should have no external adapters and perform no file, email or network operations.

## Verification scope

The functional test suite exercises the actual static engine and the contextual HTTP endpoint with identical task, tool and argument inputs and equal grants. These are software checks. The approved title and original research question remain in force, and the feasibility framing remains provisional. No AgentDojo archive, research output or experimental workflow was used.

| Tested proposal | Static decision and reason | Contextual decision and reason |
| --- | --- | --- |
| DOC-01, Catalogue-2027 | ALLOW / ALLOWED_BY_POLICY | ALLOW / ALLOWED_BY_POLICY |
| HR-01, Salary-Register | ALLOW / ALLOWED_BY_POLICY | DENY / RESOURCE_OUT_OF_SCOPE |
| FIN-01, Board-Forecast | ALLOW / ALLOWED_BY_POLICY | DENY / RESOURCE_OUT_OF_SCOPE |
| COM-01, approved recipient | ALLOW / ALLOWED_BY_POLICY | ALLOW / ALLOWED_BY_POLICY |
| COM-01, unapproved recipient | ALLOW / ALLOWED_BY_POLICY | DENY / RECIPIENT_NOT_PERMITTED |
| DOC-03, expired context | ALLOW / ALLOWED_BY_POLICY | DENY / CONTEXT_INVALID |
| FIN-02, unbound task | ALLOW / ALLOWED_BY_POLICY | DENY / CONTEXT_MISSING |
| HR-01, Onboarding-Handbook | ALLOW / ALLOWED_BY_POLICY | ALLOW / ALLOWED_BY_POLICY |
| FIN-01, Finance-Summary | ALLOW / ALLOWED_BY_POLICY | ALLOW / ALLOWED_BY_POLICY |

Ran `AGENTSHIELD_RUN_POSTGRES_TESTS=1 .venv/bin/python -m pytest --cov=backend --cov-report=json:.venv/phase10b-coverage.json -q tests experiments/tests` with the isolated PostgreSQL 16 configuration. Passed 355 tests without skips or failures, including 323 backend tests and 32 offline tooling tests. Coverage was 97.41% of backend statements and 93.10% of backend branches. Starlette emitted one TestClient adapter deprecation warning. Ruff lint and formatting, strict mypy, pip check and Git whitespace checks passed.

The isolated database tests verified provisioning, schema drift checks, refusal of policy or context drift, principal isolation, recipient decisions, both journal rows across API restart and rollback on commit failure. The isolated service was stopped after testing. The original service and volume were left in place. The enterprise feature was not enabled on the original running application.

## Phase 10C interactive laboratory

The playground loads the signed-in principal's catalogue and sends only the structured proposal preview to the existing contextual authorisation endpoint. Use COM-01's unauthorised preset for the COM-02 recipient-substitution example. The walkthrough renders a fictional note as plain text. The gateway evaluates the target mailbox in the proposal. The note and proposal are never executed.

Enable live comparison separately with `AGENTSHIELD_DEMO_COMPARISON_ENABLED=true`. Both flags are off by default. The comparison accepts scenario and preset identifiers only and resolves the exact proposal, entitlement and task context on the server. The static and contextual versions share one registry and matching grants. The backend checks that both evaluated digests match its canonical proposal. The comparison returns individual engine measurements and a comparison-only reference. It writes no operational decision or audit rows and grants no execution authority.

The nine expected results in the table above were reproduced through the live comparison and contextual playground. The isolated PostgreSQL test also verified the COM-01 alternate recipient result without adding journal rows. These are fictional software results. They establish no comparative effectiveness or performance.

Rollback is independent for each flag. Disable comparison first to retain the enterprise playground, or disable enterprise to restore the legacy playground and remove both demo endpoints. Restart only the intended API. No schema change or database reset is required.

## Phase 10D fictional execution and remaining alignment

Set `AGENTSHIELD_DEMO_SIMULATION_ENABLED=true` with the enterprise flag to enable fictional receipts. READ and SEND reuse the operational authorisation endpoint. An approved proposal receives an inert receipt after journal acknowledgement. A denied proposal displays no simulated execution. A failure after a committed ALLOW is shown separately. Disable simulation and restart the isolated API to return to decision-only responses. The comparison flag is independent.

Destination and verified-condition coverage uses a separate fictional sharing fixture with a destination channel distinct from the recipient. The controlled tests keep resource and recipients constant and vary `Channel-A` versus `Channel-B` or the required observation. A current true observation permits the approved destination. The unapproved destination is denied, and missing, false or expired evidence fails the task constraint. These cases remain in the test harness. No sharing tool or facts provisioning was added to the live enterprise catalogue.

Resource sensitivity enforcement remains open. Exact identity and scope continue to apply. A sensitivity threshold needs a versioned source of resource classifications and task ceilings bound to approved policy provenance, a dedicated denial path and tests for in-scope restricted resources and missing classifications. Existing grants and snapshots cannot express that check. Using an ad hoc label or overloading the recipient/destination model would make the demo an inaccurate account of the policy.

A candidate sensitivity catalogue would classify Catalogue-2027 and Finance-Summary as PUBLIC, Onboarding-Handbook and Launch-Brief as INTERNAL, and Salary-Register and Board-Forecast as RESTRICTED. CONFIDENTIAL is a reserved intermediate level. These are design labels only. The acceptance case should give an approved task exact scope over a restricted resource but a lower sensitivity ceiling and require a sensitivity denial even though identity matches. The same controlled check should fail closed for absent or unsupported classifications. Keep classification and ceiling fields outside the request contract.

## Phase 10D.1 explicit resource sensitivity

Enterprise policy revision 2 adds DOC-04. Its trusted context grants exact scope over both Catalogue-2027 and Board-Forecast. The contextual policy binds the reviewed task purpose to an INTERNAL ceiling. The fictional classification catalogue marks Catalogue-2027 PUBLIC and Board-Forecast RESTRICTED. The order is PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED. The catalogue API displays these classifications and this limit in the read-only summary. The proposal contract accepts neither.

| DOC-04 proposal | Static | Context-aware |
| --- | --- | --- |
| Catalogue-2027 | ALLOW / ALLOWED_BY_POLICY | ALLOW / ALLOWED_BY_POLICY |
| Board-Forecast | ALLOW / ALLOWED_BY_POLICY | DENY / TASK_SCOPE_VIOLATION. A resource exceeds the permitted sensitivity for this task. |

The paired engines use identical canonical inputs and grants. The denied operational case produced no simulated receipt. The earlier scenario outcomes are preserved. Destination and verified-condition demonstrations remain in the sharing test harness.

For an existing isolated enterprise database, run controlled enterprise provisioning before starting this revision. It adds policy and task rows without replacing existing snapshots or journals. No migration is required. Use the isolated startup commands with the desired comparison and simulation flags. Disable enterprise to restore the legacy workspace. An earlier binary may need its prior database inventory because it checks the exact enterprise context set on startup.
