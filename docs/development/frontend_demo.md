# Phase 6 local demonstration

Implemented and verified on 26 November 2026 on Apple Silicon macOS. Baseline Git checkpoint 005 is `98a6f0b1ebe85a49f6cd8b98e0473dbb165c3c15`.

## Versions

Node 24.21.0 and npm 11.19.0 were used. Direct packages are React 19.3.1, React DOM 19.3.1, Lucide React 1.81.0, Vite 8.4.0, Vite React plugin 6.3.0, TypeScript 7.0.2, Oxlint 1.95.0 and Playwright Test 1.65.1. Type packages are Node 26.6.11, React 19.3.3 and React DOM 19.3.0. The frontend lockfile records transitive versions and Node engine metadata.

## Run locally

1. Follow the [PostgreSQL mode and bearer provisioning instructions](../../README.md#phase-5b-local-postgresql-mode). Use separate ephemeral credentials and register the operator and auditor digests in the API process environment. Use the existing migrated and provisioned fictional demonstration configuration.
2. Launch `AGENTSHIELD_STORAGE=postgres .venv/bin/python -m backend.api` from the repository root with the database and digest configuration already available.
3. From a separate shell run `npm --prefix frontend ci` and `npm --prefix frontend run dev`. Open `http://127.0.0.1:5173`. If the API uses another loopback port, set the Vite process variable `AGENTSHIELD_FRONTEND_API_ORIGIN` to its origin. The optional browser variable `VITE_API_BASE_URL` accepts a loopback HTTP or HTTPS origin for explicitly configured direct access. Keep credentials in the sign-in form and server-side provisioning.
4. Use an auditor credential to demonstrate audit and policy metadata. In the playground, use the default demo task and submit `Doc-A`, then `Doc-Z`. Expect ALLOW and DENY respectively. Retrieve the decision by UUID and inspect the audit record. An operator can look up its own decisions and receives an access-restricted audit response.
5. Sign out and stop the API and Vite processes. PostgreSQL and its volume can remain running. Clear the credentials from the shell when finished.

## Verification evidence

| Check | Result |
| --- | --- |
| Frontend | 12 Playwright Chrome cases passed. TypeScript strict checking, Oxlint and Vite production build passed. npm audit reported zero known vulnerabilities. |
| Backend | 305 tests passed on both PostgreSQL-enabled runs, including all 18 database integration cases, with zero skips or failures. Statement coverage 97.21%, branch coverage 92.50%. Ruff lint and format, strict mypy and pip check passed. |
| Database | Dedicated loopback demo service healthy on port 55432. PostgreSQL migration `0001_operational_journal` at head and Alembic check detected no schema drift. The isolated test service was stopped after verification with volumes retained. |
| Live browser | Chrome on Vite port 5173 and PostgreSQL-backed FastAPI port 8016. Verified readiness and live OpenAPI paths, sign-in, registry loading, ALLOW and DENY, owned lookup, audit and policy retrieval, operator audit restriction, foreign decision concealment, sign-out, storage clearing and API outage handling. |
| Responsive and accessibility | Rendered at 375, 768, 1024 and 1440 pixels. Checked viewport overflow, keyboard scrolling in the narrow audit table, visible focus, keyboard open and Escape dismissal of mobile navigation, labelled controls, status and error messages and textual outcome indicators. Sampled contrast ratios were 4.86:1 for the primary button and at least 7.61:1 for secondary text and both outcome labels. Full accessibility conformance remains unverified. |

The test commands from the repository root were:

```sh
npm --prefix frontend run typecheck
npm --prefix frontend run lint
npm --prefix frontend test
npm --prefix frontend run build
npm --prefix frontend audit
AGENTSHIELD_RUN_POSTGRES_TESTS=1 .venv/bin/python -m pytest -q
AGENTSHIELD_RUN_POSTGRES_TESTS=1 .venv/bin/python -m pytest --cov=backend --cov-report=term-missing
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/mypy backend tests
.venv/bin/python -m pip check
.venv/bin/python -m alembic current
.venv/bin/python -m alembic check
shasum -a 256 runs.zip datasets/raw/runs.zip
git diff --check
```

PostgreSQL tests require the isolated configuration documented in the README. Browser tests use installed Google Chrome. Their fixtures replace network calls only in test pages. An additional local browser run used the real endpoints with temporary credentials and created fictional operational records.

## Screenshots

The screenshots were captured from the live application with fictional demonstration records.

| Screen | Evidence |
| --- | --- |
| Sign in and overview | [Sign in](../evaluation/phase6-screenshots/01-sign-in.png), [Overview](../evaluation/phase6-screenshots/02-overview.png) |
| Playground | [ALLOW](../evaluation/phase6-screenshots/03-playground-allow.png), [DENY](../evaluation/phase6-screenshots/04-playground-deny.png) |
| History and audit | [Decision history](../evaluation/phase6-screenshots/05-decision-history.png), [Audit](../evaluation/phase6-screenshots/06-audit.png) |
| Information pages | [Policy comparison](../evaluation/phase6-screenshots/07-policy-comparison.png), [Research pending](../evaluation/phase6-screenshots/08-research-pending.png), [System information](../evaluation/phase6-screenshots/09-system.png) |
| Mobile navigation | [Open menu at 375 px](../evaluation/phase6-screenshots/10-mobile-navigation.png) |

The overview totals are scoped to session submissions. The health contract does not expose the active persistence mode. Audit cursor navigation covers the caller's accessible page. A browser abort does not roll back an accepted backend request. No research results are available. Sample preparation, reference decision creation and paired evaluation require separate approval.

## Phase 10C isolated enterprise demonstration

Keep the existing legacy process on port 8000 and its frontend on 5173. From separate terminals at the repository root, with locally configured bearer digests, run:

```sh
AGENTSHIELD_STORAGE=memory AGENTSHIELD_PORT=8017 AGENTSHIELD_ENTERPRISE_ENABLED=true AGENTSHIELD_DEMO_COMPARISON_ENABLED=true .venv/bin/python -m backend.api
```

```sh
AGENTSHIELD_FRONTEND_API_ORIGIN=http://127.0.0.1:8017 npm --prefix frontend run dev -- --port 5180 --bypass-lock
```

Open `http://127.0.0.1:5180` and sign in with the auditor credential. In Authorisation Playground, select DOC-01 and evaluate the legitimate preset. Select COM-01 and open the fictional recipient-substitution walkthrough. Load its proposal, inspect the recipient and evaluate. In Policy Comparison, select COM-01 and compare the unauthorised preset. Use an operator sign-in to observe restricted comparison access.

Sign out and stop only the isolated processes with Ctrl+C. This walkthrough uses disposable memory storage. PostgreSQL is verified separately against the designated integration-test database. Use `AGENTSHIELD_PLAYWRIGHT_PORT=5178 npm --prefix frontend test` to run browser regressions alongside the legacy frontend.

See the [enterprise guide](enterprise_demonstration.md#phase-10c-interactive-laboratory) and the [live screenshot inventory](../evaluation/security_verification.md#phase-10c-enterprise-comparison).

## Phase 10D receipts and evidence

Use the Phase 10C isolated startup commands and add `AGENTSHIELD_DEMO_SIMULATION_ENABLED=true` to the API command. Sign in as auditor. Evaluate DOC-01's positive preset to observe a fictional READ receipt. Evaluate COM-01's positive preset to observe a fictional SEND receipt. Try the recipient substitution and verify the denied decision has no receipt. The comparison route remains decision-only. Open Research Evaluation to inspect aggregate feasibility and software verification in separate sections.

The live workflow uses memory storage. To return to decision-only responses, restart the isolated API with simulation disabled. Stop the isolated browser and API processes separately from the legacy demonstration.

## Phase 10F local assessor access

Use a dedicated loopback, memory-backed API. Both the legacy bearer login and the separately privileged auditor credential remain available after signing out of the assessor session.

```sh
AGENTSHIELD_STORAGE=memory AGENTSHIELD_HOST=127.0.0.1 AGENTSHIELD_PORT=8017 \
AGENTSHIELD_LOCAL_DEMO_ENABLED=true AGENTSHIELD_LOCAL_DEMO_ORIGIN=http://127.0.0.1:5180 \
AGENTSHIELD_ENTERPRISE_ENABLED=true .venv/bin/python -m backend.api
```

```sh
AGENTSHIELD_FRONTEND_API_ORIGIN=http://127.0.0.1:8017 npm --prefix frontend run dev -- --port 5180 --bypass-lock
```

Open `http://127.0.0.1:5180` using that exact origin. The assessor session has an independent operator principal. It cannot read the auditor feed or run the auditor comparison. To use the separately provisioned auditor, sign out and use the ordinary credential screen. Disable the local flag and restart the API to remove the session routes. Launch the PostgreSQL profile separately for the persistent assessor walkthrough. Stop only the isolated API and Vite processes with Ctrl+C.
