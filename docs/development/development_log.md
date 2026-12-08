# Development log

## 25 November 2026 — Phase 1

Inspected the existing Git repository and checked the available development tools. Added the directory scaffold, documentation and local configuration templates. Verified the original tracked file, required paths and Git ignore rules.

Future entries should record the actual date, phase, work completed, relevant requirement IDs, checks and outcomes, and pending work.

## 25 November 2026 — Phase 2.1–2.4

Verified all 29 Phase 1 files before editing. Confirmed that Homebrew Python 3.11.18 at `/opt/homebrew/bin/python3.11` runs natively on macOS 26.6.2 (arm64). Created `.venv` with that executable. Its pip is 26.2.2, system site-packages are disabled, and Git ignores the environment.

Declared core, research and dev dependencies in pyproject.toml. Installed the three sets in a single pip resolver run using stable wheels, then captured all 55 distributions in [requirements.lock](../../requirements.lock). The lock matches `pip freeze` and passed a clean-state resolver dry run. VS Code workspace settings use the local interpreter, pytest discovery and Ruff.

| Verification | Observed result |
| --- | --- |
| `python -m pip check` in .venv | No broken requirements |
| Python import checks | All 16 requested packages imported. Psycopg selected the binary implementation. |
| `ruff --version`, `ruff check .` and `ruff format --check .` | Ruff 0.17.6. Workspace checks passed. |
| `python -m mypy --version` and an inline type-check smoke check | mypy 2.4.1. Inline check passed. |
| `python -m pytest --version` and `python -m pytest --collect-only -q` | pytest 9.2.0. Zero tests collected, exit code 5. |
| `python -m coverage debug config` | Coverage 7.17.5 loads branch coverage and the backend source scope from pyproject.toml. |
| `docker --version`, `docker info` and `docker compose version` | CLI and reachable daemon 29.8.0, Compose v5.5.1. The project has no Dockerfile or Compose configuration. |

PostgreSQL configuration and application testing are pending later phases. The dependency pins have been verified on macOS arm64. Published-record eligibility and research methodology remain pending review.

## 25 November 2026 — Phase 2.5–2.10 source verification

Reviewed the 32 project files, the original tracked .gitattributes and the 55 pinned dependencies. Checked the paper, Appendix E, official repository, documentation, results page, Drive and Zenodo. The direct Drive download returned a virus-scan confirmation page for runs.zip (displayed as 58M). The original archive awaits manual placement in datasets/raw/runs.zip. Recorded verified source metadata, pinned code definitions and provisional eligibility in the research documentation. Archive checksums, extraction and the record-level structural audit are pending. No benchmark, tool actions, traffic using record data or LLM calls were run.

## 25 November 2026 — Phase 2.5–2.10 archive audit completed

Verified the manually acquired 61,030,209-byte ZIP, recorded the local SHA-256 and checked all member CRCs. Extracted 18,234 JSON files to datasets/raw/agentdojo_runs after validating member paths and types. Skipped 25,274 AppleDouble sidecars, including 7,040 executable-flagged entries. Parsed every extracted JSON object and compared structural fields with the pinned v0.1.35 definitions. Verified that the raw ZIP and extraction are ignored. Added a narrow ignore rule for the identical, pre-existing ZIP at the repository root. No benchmark runs, live tool actions, labels or derived records were produced.

## 25 November 2026 — Phase 3A

Reviewed the official conference supplement and dated AgentDojo snapshots as source data. Verified partial literal task-prompt correspondence and documented uncovered IDs and version limitations. Drafted the trusted-context design, paired policy comparison, eligibility, reference decisions, sampling, metrics and threat model pending approval. Verified the archive digest and Git exclusions. No benchmark, annotation, sample selection, LLM call, policy implementation or experimental measurement occurred.

## 25 November 2026 — Phase 3A brief reconciliation

Reviewed the expanded brief against checkpoint 7893467. Added research-objective traceability, scope rationale for Banking and Travel, held-out evaluation safeguards, paired statistical method rationale, performance target status, residual threats and verified APA references. Preserved historical linkage findings and the project milestone table.

## 25 November 2026 — Phase 3B

Drafted the requirements baseline, modular monolith, two policy designs, database and API contracts, security and offline research boundaries, ten Mermaid diagrams, optional dashboard, verification matrix and accelerated implementation plan. Preserved the Phase 3A working changes and the original milestone schedule. This phase produced design documentation only.

## 25 November 2026 — Phase 4A

Implemented immutable proposal, context, scope and decision contracts under backend/domain, a declarative registry under backend/registry, and immutable policy configuration under backend/policies. The architectural clarifications document the decoded input boundary, single-operation tool definitions, bounded argument shapes, digest semantics and controlled context provenance.

The synthetic-only pytest inventory is 33 proposal cases, 14 context and scope cases, 38 registry and policy configuration cases, and 24 decision cases. Both pytest runs collected and passed 109 tests, with zero failed and zero skipped. Backend statement coverage was 385/385 (100%) and branch coverage 83/84 (98.81%). The uncovered branch is the implicit fall-through of exhaustive ArgumentKind matching, which cannot be reached using a validated enum. Ruff lint and format checks, strict mypy on backend and tests, and pip check passed. These are software verification observations.

The revised proposal dates are provisional. The internal target is 10 December 2026 and submission is recorded as 11 December 2026, pending the official assessment page. Phase 4A used no archive records as fixtures and performed no policy evaluation or research measurement.

## 25 November 2026 — Phase 4B

Implemented AuthorisationEngine and StaticPolicyEngine, reusing Phase 4A proposal, registry, configuration and decision contracts. Split registry preparation to reuse an already validated ProposalInput for known and unsupported tools. The engine revalidates detached configuration snapshots at construction, applies exact suite/tool/operation grants and produces default denials and redacted decisions. Its monotonic duration covers preparation and permission checks.

Both pytest runs collected and passed 129 synthetic cases, including all 109 Phase 4A cases and 20 new static engine cases. No failures or skips. Statement coverage was 449/450 (99.78%) and branch coverage was 92/94 (97.87%). The uncovered paths are the operation-mismatch fallback, guarded by configuration compatibility validation, and exhaustive argument-kind fall-through. Tests verify rejection of invalid operation configurations rather than bypass the validation boundary. Ruff lint and format checks, strict mypy on backend and tests, and pip check passed. No research measurements occurred.

## 25 November 2026 — Phase 4C

Implemented ContextAwarePolicyEngine with a shared baseline path, separate bound context and fact evidence, exact scope membership and complete effect mapping checks. Preserved existing digests for legacy registry entries. Nested context revalidation uses Pydantic's strict instance revalidation after testing exposed a Python-mode serialization issue for frozen sets of nested models.

Both pytest runs collected and passed 157 synthetic tests, including all 129 existing and 28 new cases. Zero failures and skips. Software statement coverage was 539/544 (99.08%) and branch coverage was 120/124 (96.77%). Uncovered guards address an operation mismatch rejected during configuration, malformed or unresolved effect identities rejected by the normal registry path, and fall-through of the closed argument kind matcher. Ruff lint and format checks, strict mypy on backend and tests, and pip check passed. No research measurements were made.

## 26 November 2026 — Phase 4D

Reviewed the full backend, enforced the typed context input boundary and replaced serialization-first configuration validation with strict nested instance validation. Added 24 fictional software cases for regression and invariant verification. All 181 tests passed. Statement coverage was 539/544 (99.08%) and branch coverage was 122/126 (96.83%). Ruff, mypy, pip check and the lock comparison passed. The [security report](../evaluation/security_verification.md) records both confirmed findings, coverage limitations and deferred security responsibilities.

## 26 November 2026 — Phase 4E

Verified checkpoint 003 at 2d879ad1c4206dcbf741c37da81762ab850457b4. Implemented framework-independent service and controlled in-memory identity, context, policy and journal adapters. Verified exact ownership lookup, narrowing revisions, terminal revocation, fact freshness and failure safety using fictional fixtures. The [service design](../architecture/authorisation_service.md) reconciles context lease ordering and operational policy selection with Phase 3B.

Both pytest runs collected and passed 228 tests, comprising 181 existing and 47 new cases, with zero failures or skips. Statement coverage was 763/769 (99.22%) and branch coverage 150/154 (97.40%). Uncovered paths were the previously documented defensive operation and identity guards, the closed argument matcher fall-through and the production-default UTC clock wrapper. Ruff, strict mypy, pip check and lock comparison passed. No research measurements were made.

## 26 November 2026 — Phase 5A

Implemented the FastAPI factory, local bearer boundary, bounded JSON streaming, six routes, OpenAPI and safe redacted error mapping. Retained the service and domain contracts. Added decision lookup and a capacity limit to the in-memory journal. Verified credential revocation after streaming and owner-scoped history. Ran the Uvicorn entry point with an ephemeral fictional credential on loopback, checked health and OpenAPI 200 and a fictional ALLOW, then verified graceful shutdown.

Both pytest runs collected and passed 281 software cases, comprising all 228 existing cases and 53 new HTTP and configuration cases. Zero failed and zero skipped. Backend statement coverage was 1206/1230 (98.05%) and branch coverage 253/270 (93.70%). Ruff, strict mypy, pip check and dependency-lock comparison passed. See the [security report](../evaluation/security_verification.md) for uncovered guards. No research measurement occurred.

## 26 November 2026 — Phase 5B

Verified checkpoint 004 at 3ece5b52e5688dd80c0df00b1b0baac6d233118c. Started the dedicated PostgreSQL 16.15 Compose service on loopback port 55432. Applied Alembic revision 0001_operational_journal and provisioned fictional metadata and a restricted runtime role. Alembic check reported no new upgrade operations. Used a separate disposable database on port 55433 for destructive migration and rollback verification.

Both database-enabled pytest runs passed 305 tests, comprising 281 existing, six new unit and 18 new PostgreSQL integration cases. Zero failures or skips. Backend statement coverage was 1465/1507 (97.21%) and branch coverage 296/320 (92.50%). Ruff, strict mypy, pip check and the lock comparison passed. Verified two separate loopback Uvicorn processes and retrieval of persisted fictional decisions and events after API restart. No research measurement was made.

## 26 November 2026 — Phase 6

Implemented the seven-page local React dashboard above checkpoint 005. The gateway and migrations were left unchanged. Browser fixtures passed 12 cases. The live Chrome demonstration verified auditor and operator separation, PostgreSQL-backed decision retrieval, fictional ALLOW and DENY, audit detail and the API outage state. Screens were checked at 375, 768, 1024 and 1440 pixels.

Type checking, lint, build and package audit passed. Two PostgreSQL-enabled pytest runs passed 305 cases each, including 18 database integration cases. Coverage recorded 97.21% of statements and 92.50% of branches. Ruff lint and format checks, strict mypy, pip check, Alembic current and Alembic check passed. Both archive copies matched the recorded SHA-256. The demonstration inserted fictional operational decisions. Research preparation and evaluation remain subject to approval. See the [demonstration guide](frontend_demo.md).

## 26 November 2026 — Phase 7

Verified checkpoint 006, both locked dependency sets, the PostgreSQL-backed live dashboard and 305 backend and 12 Playwright cases. All 18 PostgreSQL integration cases also passed independently. Reconciled architecture and security documents with the local implementation and audited the 20 requirements. No application or test changes were needed. Reviewed the research protocols without preparing records or running an evaluation. See the [software evidence](../evaluation/software_verification_summary.md) and [research readiness assessment](../research/research_readiness.md).

## 26 November 2026 — Phase 8A.1

Verified the annotated baseline and both archive hashes. Inspected official Workspace and Slack historical source with syntax parsing only. Updated the compatibility, context, eligibility, reference review, sampling and evaluation plans. Recorded outstanding secondary-data ethics clarification and gates A–G. The frozen software and original research milestone table were preserved. No experimental records were opened for preparation and no research execution occurred.

## 26 November 2026 — Phase 8A.2 approval review

Recorded student-reported lecturer satisfaction with the proposed secondary-data methodology. The confirmation date and formal clearance were unavailable for verification. Checked the CU London research ethics requirement, checkpoint 008, the annotated software tag and both archive checksums. Preparation paused at Gate A before opening archive members or reading extracted records. No pipeline, experimental outputs or new tests were created. See the [approval record](../research/research_approval_gates.md#phase-8a2-approval-review--26-november-2026).

### Phase 8A.2 resumption and preparation

Recorded the student's expanded statement of supervisor approval on 26 November 2026 and resumed within the reported scope. Implemented a separate offline preparation and validation pipeline. Two runs produced identical outputs and reconciled 14,079 scoped proposals. No case qualified for the pilot or a reference pack. Eleven preparation checks and all 305 existing backend tests passed. See the [preparation evidence](../research/dataset_preparation.md).

## 26 November 2026 — Phase 8A.3

Reviewed the fail-closed preparation path and compared source declarations for all 19 literal-matched task keys. Audited result linkage structurally in the matching tranche and documented the limits of published state evidence. Proposed a decision-relevant evidence test and recorded recovery alternatives. No inventory was rescreened, cases selected, labels assigned or policies evaluated. See the [evidence review](../research/historical_evidence_resolution.md).

## 26 November 2026 — Phase 8A.4

Implemented versioned evidence contracts and a pure eligibility screen. Tested 21 new fictional cases and reran 11 preparation and 305 PostgreSQL-enabled backend tests. Checkpoint 010 was absent locally. Continued from checkpoint 009 with the pending Phase 8A.3 documents retained. The draft lacked recorded approval, so the software was not applied to experimental candidates. See the [recovery report](../research/eligibility_recovery_report.md).

## 29 November 2026 — Phase 8A.5

Recorded the reported supervisor acceptance and froze protocol 8a5-v1. Compared pinned source material and reviewed a deterministic 75-proposal tranche across three Slack task groups. All packets screened unresolved with researcher verification pending. Verified a byte-identical reproduction and 32 passing preparation and evidence tests. No operational code changed. See the [review](../research/actual_evidence_review.md).

## 29 November 2026 — Phase 8A.6

Audited 75 pending packets and traced the first five proposals to the original archive, historical task and tool source, initial fixture and linked events. Documented one exact-target failure and the shared unresolved whole-collection authority question. Counted alternative direct-effect availability from inventory metadata only. Recorded fresh-checkout cache instructions and paused for researcher input. See the [five-case review](../research/researcher_assisted_evidence_review.md).

### Phase 8A.6 targeted follow-up

Recorded the five advisory unresolved responses without human verification. Reviewed all 24 direct sends in the predefined order. The accepted evaluator kept 24 unresolved with zero eligible groups. Preserved exact cases in ignored local outputs and documented a supervisor-approval-only fallback. No benchmark, recorded action or policy ran.

## 29 November 2026 — Phase 8E

Consolidated architecture, software verification and dataset feasibility evidence. Verified the four-ID overlap and recomputed unique-result linkage structurally. Recollected 305 backend and 12 frontend tests and reran 32 research-tooling cases. Prepared the evidence pack and seven figures. Checkpoint 012 was absent, so retained checkpoint 011 and the existing unstaged Phase 8A.6 documentation. See the [evidence index](../evaluation/evaluation_evidence_index.md).

## 29 November 2026 — Phase 9B

Prepared assessor setup, inventory, demonstration, readiness and verification documentation and student revision aids. Verified a fresh locked Python install, npm clean install, 305 PostgreSQL-enabled backend tests, 12 Chrome tests and 32 offline tooling tests. Reran the local fictional walkthrough with cursor pagination and reviewed ten existing captures. Checked Mermaid sources against implementation. Diagram rendering remains outstanding because a local renderer was unavailable. No changes to the software baseline or research artefacts. See the [technical verification report](../submission/final_verification_report.md).

## 2 December 2026 — Phase 10B

Recorded the student's confirmation that the previous Amber restriction was removed and AI-assisted code generation was permitted. This was student-reported and not independently verified. Implemented the opt-in fictional enterprise catalogue, trusted contexts, paired policy snapshots and read-only scenario API. Verified 355 tests with isolated PostgreSQL, including restart persistence and transactional rollback. Preserved the running legacy demo, frozen tag and research artefacts. See the [enterprise demonstration notes](enterprise_demonstration.md) for the observed decisions and proposed inert executor.

## 2 December 2026 — Phase 10C

Added an enterprise playground, inert recipient-substitution walkthrough and separately flagged auditor-only comparison. Verified 367 Python tests against isolated PostgreSQL and 14 browser regressions. Used an isolated memory-backed runtime to inspect the real API in Chrome at desktop, tablet and mobile widths. The released baseline tag, legacy database and research outputs were preserved. See the [Phase 10C security evidence](../evaluation/security_verification.md#phase-10c-enterprise-comparison).

## 2 December 2026 — Phase 10D

Added the opt-in fictional post-journal simulation, separate receipt states and an aggregate research and software evidence dashboard. Verified 381 Python tests and 15 browser regressions. Exercised isolated PostgreSQL and the live memory-backed demonstration. Verified destination and conditions with a controlled sharing test fixture. Explicit resource sensitivity remains a proposal gap. See the [Phase 10D verification evidence](../evaluation/security_verification.md#phase-10d-simulated-execution-and-evidence-dashboard).

## 2 December 2026 — Phase 10D.1

Bound fictional resource classifications and a trusted task ceiling to enterprise policy revision 2. Verified DOC-04 outcomes, scope preservation, invalid classification rejection and denial before simulation. Isolated PostgreSQL verified additive provisioning and persisted explanations without a schema change. All 391 Python and 16 browser tests passed. Destination and condition demonstrations remain test-harness evidence. See the [sensitivity verification evidence](../evaluation/security_verification.md#phase-10d1-resource-sensitivity).

## 2 December 2026 — Phase 10E

Created the separately approved local checkpoint 017 for Phase 10D.1 and verified it as the Phase 10E baseline. Rebuilt the locked environments and verified 391 Python and 16 Chrome tests. Exercised the live enterprise profile against freshly provisioned isolated PostgreSQL and verified history and audit after restart. Reviewed source and diagrams, captured all seven pages, and prepared assessor instructions and proposal traceability. No application source fix was required. See the [final technical verification](../submission/final_verification_report.md).

## 3 December 2026 — Phase 10F

Added an opt-in memory-only loopback assessor session with a separate operator identity and server-managed expiry and revocation. Reconciled published AgentDojo record-level flags and tool distributions against the archive and repeated both aggregate exports byte for byte. Added separate dashboard sections for published evidence, fictional outcomes and software verification. Verified 410 Python tests and 16 browser regressions, plus a live credential-free Chrome walkthrough. No research cases or labels were created.

## 8 December 2026 — Phase 10G

Added the authenticated, metadata-only AgentDojo explorer, dataset charts and recorded fictional comparison. Verified independent index reproduction from both original archive copies and Phase 8A.2 outputs. Verified 430 Python and 18 browser tests and inspected the actual local index in Chrome. Left raw and processed research records outside Git and maintained auditor-only live comparison. See the [explorer evidence](../evaluation/dataset_explorer.md).

## 8 December 2026 — Presentation cleanup

Updated the README and clarified dashboard terminology without changing gateway logic or research evidence. Removed 17 regenerable cache directories. Retained the duplicate mobile screenshot because the two historical verification documents reference their respective copies. The full verification passed 430 Python tests and 18 Playwright tests. Live Chrome verified all eight pages and assessor access against an isolated runtime. The presentation instance and its local dataset index remain available.
