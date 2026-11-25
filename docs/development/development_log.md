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
