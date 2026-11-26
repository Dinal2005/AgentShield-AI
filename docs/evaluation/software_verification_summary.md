# Phase 7 software verification summary

Verified on 26 November 2026 against checkpoint 006, `fdcfc12ab178ee15cb1deb13ab2d4d4de4707d98`, on Apple Silicon macOS. All outcomes here are from synthetic software tests or a fictional local demonstration.

## Test inventory and results

| Verification | Result |
| --- | --- |
| Backend pytest with PostgreSQL | 305 passed, zero skipped or failed. 234 unit, 53 local HTTP and 18 real PostgreSQL cases. |
| PostgreSQL-only repeat | 18 passed. Coverage includes migration, append-only privileges, transaction rollback, principal-filtered reads, keyset pagination, bounded wait, and persisted history after application reconstruction. |
| Coverage | 1,465/1,507 statements (97.21%) and 296/320 branches (92.50%). Combined coverage 96.39%. CLI launch was exercised live outside coverage collection. |
| Frontend | 12 Playwright Chrome cases passed, including four widths. Coverage includes sign-in, expiry, logout, validation, ALLOW/DENY, errors, lookup, audit pagination and restrictions, and pending research. |
| Tooling | Ruff lint and format, strict mypy, pip check, TypeScript strict checking, Oxlint and Vite production build passed. npm audit reported zero known vulnerabilities. |
| Database readiness | PostgreSQL 16.15 service healthy, Alembic `0001_operational_journal` at head, no schema drift. |
| Security | Existing SEC-001 through SEC-009 were reviewed against the unchanged implementation and defensive regression suite. Local dispositions and residual limits are recorded in the [security review](security_verification.md). |

Unit cases by module are authorisation service (47), context-aware engine (52), database configuration (6), decision models (24), registry and policy configuration (38), static engine (20), tool proposal (33) and trusted context (14). Untested branches remain in defensive HTTP, cursor, catalogue, provisioning and engine paths. The frontend evidence does not certify WCAG conformance or cross-browser support.

## Reproduction and live integration

Python 3.11.18 and pip 26.2.2 matched the pinned workspace dependencies. A new ignored Python virtual environment installed the full binary-wheel lock and matched its exact package list. Node 24.21.0 and npm 11.19.0 reproduced frontend dependencies via `npm ci`. Node 24 is the verified setup and Chrome must be available to Playwright. Docker Compose v5.5.1 resolved the pinned image `postgres:16@sha256:ca0bd484cb98bf4b24eb1010e73fb3fcbd6714d240fbc1a10eea5b7dbecb641d`. The local browser verification reused the existing migrated, provisioned demo database. The isolated integration fixture exercised migration from an empty schema and repeat provisioning in the test database. This was a fresh dependency installation and a repeat of the local integration flow, with existing host and database configuration.

The live Chrome run used Vite on 5173 and FastAPI on 8016, both loopback. It checked health and OpenAPI paths, ephemeral auditor and operator sign-in, registry metadata, one Doc-A ALLOW and one Doc-Z DENY, owned decision retrieval, PostgreSQL audit and policy metadata, access denial for an operator, a concealed foreign decision, logout and cleared browser storage. After FastAPI stopped, the UI showed the API unavailable. The PostgreSQL integration suite independently verified persisted decisions and events across app recreation. The browser run added two fictional journal records. Both services stopped after verification, the demo database remained healthy and the isolated test Compose service was stopped with its volume retained.

Phase 6 screenshots remain the visual evidence for the unchanged UI. The [demo guide screenshot index](../development/frontend_demo.md#screenshots) lists all ten. Phase 7 did not replace them.

## Commands

Run from the repository root. Use the [setup guide](../../README.md#phase-5b-local-postgresql-mode) for ignored test and demo credentials. The fixture uses the dedicated test service on port 55433. Keep the demo service on port 55432.

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.lock
.venv/bin/python -m pip check
diff -u <(rg -v '^#|^$' requirements.lock | sort -f) <(.venv/bin/python -m pip freeze | sort -f)
npm --prefix frontend ci
npm --prefix frontend run typecheck
npm --prefix frontend run lint
npm --prefix frontend test
npm --prefix frontend run build
npm --prefix frontend audit
AGENTSHIELD_RUN_POSTGRES_TESTS=1 .venv/bin/python -m pytest --cov=backend --cov-report=term -q
AGENTSHIELD_RUN_POSTGRES_TESTS=1 .venv/bin/python -m pytest -q tests/integration/test_postgres_journal.py
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/mypy backend tests
.venv/bin/python -m alembic current
.venv/bin/python -m alembic check
shasum -a 256 runs.zip datasets/raw/runs.zip
git diff --check
```

Use the test database environment for pytest and the demo environment for the Alembic checks and [live walkthrough](../development/frontend_demo.md#run-locally). Dependency verification used a nested ignored environment so the project environment was preserved.

## Release readiness

Recommend freezing checkpoint 006 as the **local software demonstrator baseline** after review. The release scope is a single trusted host, a controlled bearer and context provider, two policy engines, a PostgreSQL journal and the local browser dashboard. No new confirmed software defect required remediation. Readiness does not establish production security, load tolerance or external enforcement. Architecture and procedure references were reconciled, and the Mermaid sources received a manual review. No Mermaid rendering tool was available locally, so visual and parser validation remain outstanding.

The [requirements audit](../requirements/traceability_matrix.md#phase-7-requirements-audit--26-november-2026) records outstanding acceptance criteria. The [research readiness assessment](../research/research_readiness.md) defines the separate gates before freezing experimental inputs or running an evaluation.
