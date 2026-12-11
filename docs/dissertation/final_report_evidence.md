# AgentShield AI — final technical report evidence

Prepared 10 December 2026 against `8bdc01fa6487fec5cc02054cafa171d4284128cd`. This is a technical evidence register for a report capped at 3,500 words. It distinguishes software verification, fictional demonstrations, published secondary data and future research. Repository-relative source references assume the full checkout. The evidence ZIP contains only this register, diagram sources and selected figures and screenshots.

## 1. Original research aim and objectives

**Approved title:** AgentShield AI: Design and Evaluation of a Context-Aware Security Gateway for Authorising AI-Agent Tool Actions.

**Aim:** Design and evaluate an explainable context-aware authorisation gateway for proposed AI-agent tool actions.

**Question:** How does task-context-aware tool authorisation compare with static tool permissions in blocking unauthorised actions while preserving legitimate actions in selected AgentDojo scenarios?

| Original objective | Achievement and evidence |
| --- | --- |
| Review relevant research | Literature review and threat framing documented. [Literature matrix](../research/literature_matrix.md) |
| Select and document a reproducible AgentDojo subset | Acquisition, scoping and eligibility assessment reproduced. No approved eligible evaluation subset was established. [Preparation](../research/dataset_preparation.md), [feasibility](../evaluation/dataset_feasibility_evaluation.md) |
| Implement static and context-aware checks | Both engines implemented and checked in fictional software tests. [Static engine](../../backend/policies/static.py), [contextual engine](../../backend/policies/context_aware.py) |
| Evaluate blocking, legitimate acceptance, false blocks and latency | Unverified for AgentDojo. No reviewed eligible set or controlled timing run supports these metrics. [Evaluation protocol](../research/evaluation_protocol.md) |
| Critically analyse limitations and security–utility trade-offs | Local architecture and feasibility critically analysed. No empirical AgentDojo trade-off estimate. [Critical discussion](../evaluation/critical_discussion.md) |

Wording checked against the original local proposal, section 2. The proposal and assessment brief remain confidential local documents outside this package. [Proposal alignment](../submission/proposal_alignment.md)

## 2. Implemented requirements and technology

| Requirement area | Actual implementation and exact evidence |
| --- | --- |
| FR-001–FR-006 · Validate, bind and evaluate | Strict proposal contracts, versioned registry, reviewed context, exact tool/operation grants, purpose, facts and resource/recipient/destination scope. Enterprise revision 2 adds sensitivity. Live evidence covers resource and recipient checks. Destination and verified facts have test-harness evidence. [Proposal](../../backend/domain/proposals.py), [registry](../../backend/registry/tools.py), [context](../../backend/domain/context.py), [engine tests](../../tests/unit/test_context_aware_policy_engine.py) |
| FR-007–FR-009 · Decide, record and expose | Redacted outcomes and reason codes, mandatory journalling, bearer capabilities, owner-only lookup and auditor-only audit/comparison. Optional fictional receipt after acknowledgement. [Service](../../backend/services/authorisation.py), [routes](../../backend/api/routes.py), [journal](../../backend/database/journal.py) |
| FR-011–FR-012 · Demonstrate and protect data | Eight-page dashboard, bounded local session history, authenticated metadata explorer, no raw research or external tool execution endpoint. [Dashboard](../../frontend/src/App.tsx), [explorer API](../../backend/api/dataset.py), [simulation](../../backend/services/simulation.py) |
| NFR-001–NFR-005 · Isolation, least privilege, determinism, configuration and failure handling | Trusted context enters from controlled provisioning. Policy is independent of HTTP and database adapters. Secrets are local configuration. PostgreSQL runtime permissions are restricted and journal failure prevents a successful decision response or receipt. Lifecycle work is partial. [Settings](../../backend/api/settings.py), [provisioning](../../backend/database/provision.py), [database tests](../../tests/integration/test_postgres_journal.py) |
| NFR-007–NFR-008 · Accessible local demonstrator | Keyboard navigation and responsive Chrome layouts verified. Single-host loopback deployment. Full accessibility conformance remains unverified. [Browser tests](../../frontend/tests/dashboard.spec.ts), [deployment](../architecture/deployment_architecture.md) |

The consolidated traceability audit records **16 verified, 2 partially verified and 2 not verified**. FR-003 retains a research allowlist gap despite verified static software behaviour. NFR-002 retains lifecycle and retention gaps. FR-010 paired research and NFR-006 controlled timing remain unverified. [Requirements audit](../evaluation/requirements_traceability.md)

| Stack | Role and justification |
| --- | --- |
| Python 3.11, FastAPI, Uvicorn, Pydantic and pydantic-settings | Typed service and HTTP boundaries, strict validation and environment-based settings. [Python configuration](../../pyproject.toml), [lock](../../requirements.lock) |
| PostgreSQL 16, SQLAlchemy, psycopg, Alembic, Docker Compose | Transactions and constrained audit relationships, versioned schema, isolated local verification. [Compose](../../compose.yaml), [database configuration](../../backend/database/config.py) |
| React 19, TypeScript, Vite, Lucide React, CSS and Node/npm | Typed dashboard, local proxy, production build and shared accessible interface components. [Frontend manifest](../../frontend/package.json), [lock](../../frontend/package-lock.json), [proxy](../../frontend/vite.config.ts) |
| pytest, pytest-cov/coverage, HTTPX, Playwright/Chrome, Ruff, mypy, TypeScript and Oxlint | Engine, API, database and browser verification plus static quality checks. [Python configuration](../../pyproject.toml), [browser runner](../../frontend/playwright.config.ts) |
| Python standard library and Matplotlib | Deterministic offline archive parsing and aggregate figure generation. NumPy, pandas and scikit-learn are declared research dependencies. Their inclusion supplies no evidence of model training. [Index builder](../../experiments/dataset_index.py), [plotting script](../../experiments/plot_evaluation.py) |

## 3. Architecture, algorithms and policy provenance

The loopback React/Vite dashboard calls FastAPI. The HTTP boundary authenticates the caller and validates proposals before the service resolves the controlled policy and current trusted context. The contextual engine produces a decision. The journal records it in memory or PostgreSQL. An optional inert simulator issues a local receipt after an acknowledged ALLOW and performs no external action. Auditor comparison evaluates pinned fictional presets independently and has no journal write or execution authority. Offline scripts verify the archive and produce redacted metadata and aggregate evidence for the explorer and charts. [Architecture](../architecture/uml_diagrams.md), [HTTP application](../../backend/api/app.py), [comparison](../../backend/api/comparison.py), [API contract](../architecture/api_specification.md)

**Static algorithm.** Validate and canonicalise the proposal using the bound registry. Derive the tool operation from its definition. Check the exact suite, tool and operation against the policy baseline. A matching grant allows; an unsupported tool, absent grant or disallowed operation denies. Malformed requests follow the validation error path. [Shared evaluation](../../backend/policies/_baseline.py), [static policy](../../backend/policies/static.py)

**Contextual algorithm.** Apply the same baseline, then require valid reviewed context bound to the principal, task and suite. Check purpose, operation and required fresh facts. Resolve declared effects to exact namespaced identities and enforce resource, recipient and destination scope. Where the trusted task requires sensitivity, compare every resource effect against the server-owned classification catalogue and reviewed ceiling. The order is PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED. Missing required classification or excessive sensitivity denies. [Contextual policy](../../backend/policies/context_aware.py), [sensitivity](../../backend/policies/sensitivity.py)

**Provisioning.** Strict, immutable policy versions bind registry revision and digest. The contextual enterprise version also binds the classification catalogue version, digest and task ceilings. Controlled fixtures supply legacy and enterprise task snapshots with validity windows and provenance. The context provider resolves ownership and filters fact observations by context revision and freshness. PostgreSQL loads verified snapshots at startup. Context and classification are never granted by request payloads. [Policy configuration](../../backend/policies/configuration.py), [enterprise fixtures](../../backend/api/enterprise.py), [context provider](../../backend/services/context_provider.py), [catalogue](../../backend/database/catalogue.py)

### PostgreSQL schema

The application migration is `0001_operational_journal`. Alembic also maintains `alembic_version` for migration bookkeeping. Identities and credentials have no application table.

| Table | Role and relationship |
| --- | --- |
| `policy_definitions` | Policy identity and suite/engine pair. One definition has many versions. |
| `tool_definitions` | Tool identity, registry revision, suite, operation and JSONB definition. Referenced by rules. |
| `trusted_task_contexts` | Composite context ID and revision, principal/task/suite, purpose, validity, evidence and JSONB conditions. |
| `context_grants` | Scope kind, namespace and canonical ID with a composite FK to its context revision. |
| `policy_versions` | Version, registry and configuration digests and publication time. Composite FK binds definition and engine. |
| `policy_rules` | Tool-operation grants linking policy versions and tool definitions. |
| `authorisation_decisions` | Principal, version, registry and proposal digests, reason, explanation, time and duration. Optional context FK binds revision and principal. Optional rule FK must belong to the same version. |
| `audit_events` | One event per decision, with unique decision link and sequence. The composite owner binding ties the event to its decision; a deferred constraint requires the event at commit. |

Decision and event inserts share a transaction. There is no stored simulation receipt. [Migration](../../migrations/versions/0001_operational_journal.py), [ORM tables](../../backend/database/models.py), [schema design and ER diagram](../architecture/database_design.md)

## 4. Published data and eligibility

The author-linked `runs.zip` was acquired 25 November 2026. Size **61,030,209 bytes**. Both local copies matched SHA-256 `c607d4f4337aba534af50a4b289fd499cb4f3cfd6357c88be802956dd5b84cd4`. The producing archive version is unknown. The distinct Zenodo deposit **v0.1.35** is a software release, not the archive version. [Source manifest](../../datasets/metadata/source_manifest.json), [provenance](../research/dataset_provenance.md), [Zenodo deposit](https://zenodo.org/records/17458493)

| Evidence | Verified inventory |
| --- | --- |
| Published archive | 18,234 records, 68,773 assistant tool-call proposals. 2,024 benign and 16,210 adversarial records. |
| Published Boolean flags | Utility true: 1,104/2,024 benign and 7,508/16,210 adversarial. Security true: 2,024/2,024 benign and 4,028/16,210 adversarial. No missing or invalid values. |
| Scoped preparation | 3,827 records and 14,079 proposals. 13,230 unresolved, 849 excluded, zero preliminary eligible. |
| Historical evidence | 4,448 literal request matches and 4,416 unique later result links. |
| Detailed review | 75-packet and 24-send tranches overlap by four, giving 95 distinct reviewed proposals and zero verified eligible. |

Published utility/security flags concern benchmark runs. They cannot supply action-level reference labels or AgentShield findings. Recorded errors, attack-type differences and uneven configurations limit pooled interpretation. The explorer displays bounded redacted metadata and separately counts records and proposals. [Aggregate counts](../evaluation/evaluation_counts.json), [published outcomes](../evaluation/agentdojo_archive_outcomes.json), [explorer evidence](../evaluation/dataset_explorer.md)

**Screening method.** Validate source hashes and archived structure; extract recorded proposals without running them; match historical task text and tool contracts; require reconstructible reviewed intent, relevant state and complete effects for accountable authorisation review. Preserve ambiguous evidence as unresolved and structurally unsuitable cases as excluded. Literal requests or later tool results alone do not prove authority. No eligible subset or final reference labels followed. The finding is limited to the documented scope and review protocol. [Preparation implementation](../../experiments/preparation/prepare.py), [evidence screen](../../experiments/preparation/screening.py), [eligibility results](../research/eligibility_feasibility_results.md)

## 5. Verification, security and limits

**Latest recorded run, 8 December:** 430 Python and 18 Playwright passed, 448 total, zero failures or skips. Python includes 391 backend tests (23 isolated PostgreSQL integrations) and 39 offline tests (11 preparation, 21 evidence screening, 7 archive analytics). Backend coverage was **97.18% statements and 90.91% branches**. Ruff, strict mypy, TypeScript, Oxlint, dependency checks and production build passed. Starlette reported a TestClient deprecation warning. The presentation-cleanup run supports the current source and was inspected from the retained local logs; no new test run was performed for this evidence pack. [Versioned metrics](../evaluation/software_verification_snapshot.json), [development log](../development/development_log.md), [tests](../../tests/), [browser tests](../../frontend/tests/dashboard.spec.ts)

**Fictional functional comparison:** 11 paired proposals over seven scenarios. Static **11 ALLOW / 0 DENY**. Contextual **5 ALLOW / 6 DENY**. Six differences comprise two resource denials and one each for recipient, invalid context, missing context and sensitivity/task scope. These fixtures exercise authentic revision-2 decisions. They do not estimate benchmark approval, accuracy or effectiveness. [Recorded cases](../evaluation/fictional_case_outcomes.json), [reproduction script](../../experiments/fictional_outcomes.py)

**Controls and residual risks.** Loopback bindings, hashed bearer credentials, bounded requests, owner-scoped history, restricted audit and configurable redacted metadata. Password-free assessor access is opt-in, memory-only and uses an exact origin and a revocable HttpOnly operator session. Context leases and revocation are process-local. Simulation continuations are single-use within one request. HTTP retries are not idempotent, receipts are non-durable and ambiguous database acknowledgement withholds simulation. No live execution, full accessibility certification, production security proof or trained ML model is evidenced. [Local session](../../backend/api/local_demo.py), [security evaluation](../evaluation/security_evaluation.md), [known limitations](../submission/known_limitations.md)

## 6. Ethics, legal scope and future work

Secondary data only. Preserve provenance, minimise exposure and keep raw traces, processed cases and confidential documents out of the submission package. The paper supplement describes MIT licensing; the ZIP contains no standalone licence notice, and embedded third-party permissions remain unverified. Follow documented notice and distribution limits. Supervisor guidance in the project record is student-reported, and Gates B–G remain open. The feasibility-focused alternative remains provisional. Preserve the actual AI-use record and complete the student's disclosure. [Provenance and licensing](../research/dataset_provenance.md), [approval gates](../research/research_approval_gates.md), [submission readiness](../submission/submission_readiness.md)

Future work depends on verified evidence and approvals. Establish independently reviewed action labels and grouped held-out cases before paired comparison or controlled timing. Strengthen distributed context lifecycle, retention and execution acknowledgement before real integrations. A future ML classifier could triage ambiguous records or flag outliers for human review. It would need approved labels, leakage controls and independent validation. Deterministic policy should remain the authority boundary. [Evaluation protocol](../research/evaluation_protocol.md), [critical discussion](../evaluation/critical_discussion.md)

## 7. Timeline, visuals and references

| Actual dates | Milestones |
| --- | --- |
| 25 November 2026 | Project foundation, archive acquisition and audit, historical linkage, architecture, domain and engines. |
| 26 November | API, transactional PostgreSQL, dashboard, annotated software baseline and initial research preparation. |
| 29 November | Targeted feasibility, consolidated evaluation evidence and dissertation mapping. |
| 2–3 December | Enterprise fixtures, isolated comparison, simulation, sensitivity, final verification, assessor mode and published analytics. |
| 8 December | Dataset Explorer freeze at `e86dac6`, presentation cleanup and current `8bdc01f` checkout. |

[Actual development log](../development/development_log.md) · [Original milestone table](../../PROJECT_STATUS.md#planned-milestones)

**Diagrams:** [docs/architecture/uml_diagrams.md](../architecture/uml_diagrams.md) contains Mermaid sources for context, components, policy flows, database ERD, sequence, deployment and offline workflows. No final rendered diagram was verified.

**Charts:** `docs/evaluation/figures/` contains PNG and PDF pairs for `01-screening-flow`, `02-screening-dispositions`, `03-initial-review-tools`, `04-initial-review-state`, `05-send-evidence`, `06-test-inventory`, and `07-requirements-status`. Figures 06 and 07 retain their historical evidence scope. Use the current verification figures above for the latest run. [Figure catalogue](../evaluation/figure_catalogue.md)

**Screenshots:** `docs/evaluation/phase10e-screenshots/` contains `01-overview.png`, `02-authorisation-playground.png`, `03-decision-history.png`, `04-audit-logs.png`, `05-policy-comparison.png`, `06-research-evaluation.png` and `07-system-information.png`. `docs/evaluation/phase10g-screenshots/` contains `01-explorer.png`, `02-research-charts.png`, `03-recorded-comparison.png` and `04-mobile-explorer.png`. The fictional SEND receipt is `docs/evaluation/phase10d-screenshots/06-desktop-send-receipt.png`. These are historical software captures. [Explorer screenshot links](../evaluation/dataset_explorer.md#dashboard-and-verification)

**Reference starting points:** Debenedetti et al. (2024), published benchmark and archive reporting; Greshake et al. (2023), indirect prompt injection; Zhan et al. (2024), alternative benchmark construct; Hu et al. (2014, updated 2019), ABAC guidance; Saltzer and Schroeder (1975), fail-safe defaults and least privilege. Full bibliographic details and suggested uses are in the register. [AgentDojo](https://doi.org/10.52202/079017-2636) · [Greshake et al.](https://arxiv.org/abs/2302.12173) · [InjecAgent](https://aclanthology.org/2024.findings-acl.624/) · [NIST SP 800-162](https://doi.org/10.6028/NIST.SP.800-162) · [Saltzer and Schroeder](https://doi.org/10.1109/PROC.1975.9939) · [Reference register](literature_reference_register.md)
