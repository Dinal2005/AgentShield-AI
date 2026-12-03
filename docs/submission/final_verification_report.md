# Final technical verification

Phase 9B, 29 November 2026. Checkpoint 013 is `5e07bf1b40730134a1545097587f71d8f97cc05d`. The annotated software baseline points to `65065adbe630619848412da29e05e467c379fc2c`.

## Fresh test results

| Suite | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| Backend with isolated PostgreSQL enabled, including 18 journal integrations | 305 | 0 | 0 |
| Playwright with installed Chrome | 12 | 0 | 0 |
| Offline preparation fixtures | 11 | 0 | 0 |
| Evidence screening fixtures | 21 | 0 | 0 |
| Total | 349 | 0 | 0 |

Backend coverage measured 1,465/1,507 statements (97.21%) and 296/320 branches (92.50%). Combined coverage was 96.39%. Frontend and research-tooling coverage were outside this measurement.

Executed `pytest --cov=backend --cov-report=term -q tests` in the isolated database configuration with `AGENTSHIELD_RUN_POSTGRES_TESTS=1`, and `pytest -q experiments/tests/test_preparation.py experiments/tests/test_screening.py` in the project environment. Ran Ruff lint and format, strict mypy across backend, tests and experiments, and pip check. All passed. The fresh Python wheel-only lock install and dependency check also passed. Ran frontend npm clean install, strict TypeScript, Oxlint, Playwright, Vite production build and npm audit. All passed, with zero known vulnerabilities reported by npm audit at verification time.

## Live demonstration

An existing healthy PostgreSQL 16 demo service on loopback port 55432 was used. Alembic reported `0001_operational_journal` at head and no schema drift. Chrome reached Vite on port 5173 and the PostgreSQL-backed API on port 8016. Verified health, OpenAPI paths, sign-in for both capabilities, the fictional tool registry, Doc-A ALLOW and Doc-Z DENY, owned history lookup, both new audit event rows, policy metadata, System Information and the pending research screen. Also verified operator audit restriction, foreign decision concealment, sign-out, browser storage clearing, API outage feedback and display at 375, 768, 1024 and 1440 pixels.

The first walkthrough assumed the recent decision would be on the initial audit page. The journal lists events by sequence, so the repeat checked both exact decision identifiers through cursor pagination and passed. The two walks created four fictional software decisions with corresponding operational audit events. Live verification processes and the isolated test database service were stopped afterwards. The demo database stayed healthy and both volumes were retained. [Demonstration and image evidence](demonstration_checklist.md).

## Architecture source review

Compared the Mermaid definitions with the implementation. Mermaid CLI and a local project renderer were unavailable. Diagram rendering and visual layout remain unverified.

| Diagram | Code-level check |
| --- | --- |
| Components and deployment, sections 2 and 10 | React routes through a scoped local Vite proxy to FastAPI. The service uses process-local providers and a PostgreSQL journal in explicit PostgreSQL mode. The Compose port and persistent volume match the deployment diagram. [Proxy](../../frontend/vite.config.ts), [Compose](../../compose.yaml). |
| Trust boundaries, section 9 | Request proposals cross the authenticated API boundary; trusted context is provided separately and bound to the caller, suite and task. The research boundary depicts planned evaluation. [Authorisation service](../../backend/services/authorisation.py). |
| Decision flow and API/audit sequence, section 5 | The service evaluates inside the context lease and appends the journal record before returning. The diagram shows the transactional outcome path; validation and entitlement exits are detailed in the API contract. [Journal](../../backend/database/journal.py), [API contract](../architecture/api_specification.md). |
| Static and contextual policy flows, sections 6 and 7 | Both enforce tool and operation gates. The contextual engine then checks reviewed context, task restrictions and required effects. These are prepared-proposal flows. [Policy source](../../backend/policies/). |
| Operational ER diagram, section 8 | Migration constraints implement revision/owner bindings and one audit event per committed decision. The figure omits composite key detail supplied by the schema specification. [Migration](../../migrations/versions/0001_operational_journal.py), [database design](../architecture/database_design.md). |
| Research workflow, section 11 | Offline extraction, screening and partition support exist. The diagram presents the proposed independent references, paired policy evaluation and aggregate effectiveness analysis. Those stages remain unexecuted. [Preparation](../../experiments/preparation/prepare.py), [screening](../../experiments/preparation/screening.py). |

[Architecture diagram sources](../architecture/uml_diagrams.md).

## Scope and integrity

This is a loopback demonstrator with local bearer provisioning and process-local context. Public health does not expose persistence mode. Browser fixture tests and a live walkthrough provide distinct evidence, and no full accessibility or production deployment assessment was performed. See the documented [security limitations](../evaluation/security_evaluation.md).

Both archive copies match SHA-256 `c607d4f4337aba534af50a4b289fd499cb4f3cfd6357c88be802956dd5b84cd4`. Both Phase 8A.2 output directories passed validation and matched byte for byte. The Phase 8A.5 manifest and recorded Phase 8A.6 direct-send hashes matched. Phase 9B generated no research cases, reference labels, engine predictions or effectiveness metrics. Baseline operational code, migrations, application tests and dependency locks match the frozen commit. The original title, research question, ethics records and milestone table were preserved. [Evaluation evidence index](../evaluation/evaluation_evidence_index.md), [outstanding academic items](submission_readiness.md).

## Phase 10E final verification

Checkpoint 017 is `db111592726d5a29b522fe70a968412b23ce215b`. The separate annotated frozen baseline remains `v1.0.0-software-baseline`. No application source changes were required during final verification.

| Fresh suite | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| Backend, including 23 PostgreSQL tests | 359 | 0 | 0 |
| Offline preparation | 11 | 0 | 0 |
| Evidence screening | 21 | 0 | 0 |
| Chrome Playwright | 16 | 0 | 0 |
| Total | 407 | 0 | 0 |

Backend coverage was 1,800/1,853 statements (97.14%) and 373/408 branches (91.42%). Ruff lint and formatting, strict mypy, pip check, TypeScript, Oxlint, Vite build and Git whitespace checks passed. npm audit reported zero known vulnerabilities. Starlette emitted a TestClient adapter deprecation warning. Playwright reported a NO_COLOR/FORCE_COLOR precedence warning.

A clean Python 3.11 wheel-only lock install and npm ci passed. The separate PostgreSQL 16 instance migrated to `0001_operational_journal`, accepted repeated enterprise provisioning, and reported no Alembic drift. Upgrade from the earlier enterprise revision was separately exercised by the guarded integration suite. The final live profile used PostgreSQL. It verified eleven contextual and paired proposals, both fictional receipt types, zero receipts on denial, foreign task and decision isolation, and retained the DOC-04 reason and event after API restart. The application was inspected across all seven pages at 1440, 768 and 375 pixels. The live harness exercised keyboard navigation and logout. Automated regressions covered error, empty and loading-related flows. [Final captures](../evaluation/figure_catalogue.md#phase-10e-demonstration-captures)

Source review covered strict parsing, versioned registry and policy configuration, exact scope and sensitivity, task and fact validity, revocation, transaction acknowledgement, the one-use simulation, comparison isolation, response redaction, browser lifecycle and offline tooling boundaries. The review identified no confirmed application defect requiring a code change or additional regression in this phase. Some defensive branches remain unexecuted, including an unsupported simulator dispatch, comparison grant and digest divergence, and duplicate or empty classification guards. The tested fault cases include failed journal commit, mismatched persisted digests and contexts, resource and recipient substitutions, stale facts and hostile proposal fields. [Security evidence](../evaluation/security_verification.md)

Both archive hashes matched and preserved Phase 8A.2 and Phase 8A.5 outputs validated. Research Gates B–G remain open. The original question and approved title remain in force, and comparative effectiveness remains unverified. Recommend freezing the verified local application for assessor rehearsal. Final packaging and submission require student confirmation. [Proposal alignment](proposal_alignment.md) · [Known limitations](known_limitations.md)

## Phase 10F and checkpoint 018 verification

The local assessor profile was verified separately from authenticated PostgreSQL. The Phase 10F test inventory totals 426 passes, comprising 410 Python and 16 Playwright tests, with zero failures or skips. Backend statement coverage was 97.16% and branch coverage was 91.24%. The credential-free profile requires loopback, memory storage and no CORS. The session is operator-scoped, expires after 30 minutes and can be revoked. The authenticated PostgreSQL profile remains available.

Both descriptive aggregate exports reproduced byte for byte. Published AgentDojo outcomes and fictional AgentShield comparisons remain separate. Comparative AgentDojo effectiveness and controlled comparative latency are unverified. [Phase 10F verification](../evaluation/security_verification.md#phase-10f-local-session-and-analytics-verification) · [Aggregate provenance and reproduction](../evaluation/published_archive_analytics.md)
