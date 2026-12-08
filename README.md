# AgentShield AI: Design and Evaluation of a Context-Aware Security Gateway for Authorising AI-Agent Tool Actions

605IT — Individual Computing Science Project
BSc (Hons) Computing Science, Coventry University London

## Project overview

AgentShield AI is a local security gateway that evaluates proposed AI-agent tool actions and explains each authorisation decision. The demonstration includes contextual resource and recipient checks, resource sensitivity, fictional receipts, restricted audit access and a redacted AgentDojo Dataset Explorer.

For presentation, use the [password-free assessor profile](docs/submission/artefact_setup_guide.md#choose-a-demonstration-profile). It runs on loopback with memory storage. Use the [authenticated PostgreSQL profile](docs/submission/artefact_setup_guide.md#prepare-postgresql) for persisted decisions and auditor access. The [Dataset Explorer setup](docs/submission/artefact_setup_guide.md#optional-dataset-explorer) covers index generation, configuration and shutdown.

The published secondary dataset contained 18,234 interaction records and 68,773 proposed tool calls. Comparative AgentDojo effectiveness and controlled latency remain unverified.

## Research problem

Tool-level permission can permit a tool for a task without specifying the individual operations, resources or destinations authorised by the user. The study asks how these policies differ when applied to the same in-scope proposed actions.

## Research aim

Design an explainable gateway and evaluate the trade-off between allowing unauthorised actions and blocking authorised actions under the two policies.

## Research objectives

1. Review relevant literature and specify requirements and trust boundaries.
2. Design a static baseline and a context-aware authorisation policy with traceable decisions.
3. Establish the provenance and eligibility of published material and define a reproducible comparison protocol.
4. Compare decisions on eligible records and report limitations after the evaluation is approved.

See [research objectives](docs/research/research_objectives.md) for identifiers and planned evidence.

## Application architecture

FastAPI validates proposals against a versioned registry. The contextual policy binds reviewed task authority to the current principal and checks exact scope, sensitivity and applicable task constraints. The service records the decision and audit event before returning an optional fictional receipt. PostgreSQL supports transactional persistence. Offline research processing and recorded fictional comparison remain independent of operational decisions.

See the [system architecture](docs/architecture/system_architecture.md), [diagrams](docs/architecture/uml_diagrams.md) and [requirements traceability](docs/requirements/traceability_matrix.md).

## Technology stack

| Area | Tools |
| --- | --- |
| API and validation | Python 3.11, FastAPI, Pydantic |
| Persistence and migrations | PostgreSQL 16, SQLAlchemy, Alembic |
| Testing | pytest |
| Offline evaluation and reporting | Pandas, scikit-learn, Matplotlib |
| Local infrastructure | Docker Compose |
| Dashboard | React, TypeScript |

## Research and ethics constraints

Use secondary research data only and preserve source provenance. Do not generate a new research dataset or LLM conversations, execute prompt-injection attacks, interact with live external tool services, fabricate findings or commit confidential university documents. The approved source audit covers acquisition, provenance and structural inspection. Published-data preparation and feasibility work is documented. No verified eligible subset or comparative experiment has been established.

## Repository structure

| Path | Purpose |
| --- | --- |
| `backend/`, `frontend/` | FastAPI gateway and React dashboard |
| `datasets/raw/`, `datasets/processed/` | Local research material, excluded from Git |
| `datasets/metadata/` | Versioned, shareable provenance metadata |
| `docs/research/`, `docs/requirements/` | Research planning and requirements |
| `docs/architecture/`, `docs/evaluation/` | Architecture and verification evidence |
| `docs/development/` | Development history, decisions and risks |
| `experiments/`, `scripts/` | Offline preparation and reporting scripts |
| `tests/unit/`, `tests/integration/` | Automated unit and integration tests |

## Current development status

The final application includes the enterprise playground, resource sensitivity, optional simulated receipts, recorded comparison and Dataset Explorer. See the [project status](PROJECT_STATUS.md), [verification evidence](docs/evaluation/dataset_explorer.md) and [submission readiness checklist](docs/submission/submission_readiness.md). The following phase headings retain links to earlier implementation notes.

## Phase 4A core contracts

The Python core uses strict Pydantic contracts and immutable proposal data. `ToolRegistry.prepare` validates a decoded proposal, resolves an exact suite/tool key, checks the declared argument schema and derives the operation. The domain accepts UUID objects at the Python boundary. The HTTP adapter handles request decoding and transport limits.

The initial registry supports bounded scalar arguments and arrays of strings. Scope membership is case-sensitive and namespaced, with no wildcard expansion. `PolicyVersion.from_json` validates snapshots against a specific registry revision and digest. `PolicyDecision` supplies fixed explanations without reading argument values. See the [domain contract clarifications](docs/architecture/domain_model.md#phase-4a-contract-clarifications).

The checked-in unit fixtures are fictional software inputs. They are separate from the research evidence and final evaluation. The current application integrates bearer and local assessor authentication, persistence and a dashboard.

## Phase 4B static authorisation

`StaticPolicyEngine` binds a validated policy snapshot to its registry and evaluates decoded proposals through the shared validation path. A proposal must match the configured suite, tool and operation. Missing grants deny by default. Task IDs and valid resource, recipient and destination values do not change static permissions. See the [static policy design](docs/architecture/policy_engine_design.md#phase-4b-static-implementation).

## Phase 4C context-aware authorisation

`ContextAwarePolicyEngine` uses the same proposal validation and exact baseline permission checks as the static engine. It then requires separately supplied reviewed context and binding evidence, matching purpose and operation, required facts and exact grants for every declared resource and endpoint. The authenticated service establishes the authority of that evidence. See the [context-aware policy design](docs/architecture/policy_engine_design.md#phase-4c-context-aware-implementation).

## Phase 4D security verification

The engines were reviewed and hardened at the controlled context and configuration boundaries. The synthetic suite covers exact identity matching, grant removal, scope confinement and failure behaviour. See current provisioning and research evidence in the linked reports. See the [security verification report](docs/evaluation/security_verification.md).

## Phase 4E core authorisation service

The framework-independent service binds a controlled caller to the current reviewed context, checks fact freshness, invokes only the context-aware engine and requires a journal write before returning. Local provisioning and lookup use synthetic identity handles and in-memory stores. The local PostgreSQL profile supports durable decision and audit records. Production deployment remains outside the verified scope. See the [authorisation service design](docs/architecture/authorisation_service.md).

## Phase 5A local REST API

The local FastAPI app exposes health, synthetic tool metadata, restricted policy metadata, contextual decisions, owner-only retrieval and auditor-scoped history. It uses the Phase 4E service and a volatile journal. The API distinguishes evaluated `DENY` responses from HTTP validation and service errors. The current service also supports a PostgreSQL journal. See the [API specification](docs/architecture/api_specification.md).

Run the API only on loopback. The verified startup command is:

```sh
.venv/bin/python -m backend.api
```

Unless local assessor access is enabled, a configured bearer digest is required for readiness and protected routes. Generate a high-entropy local bearer key in the launch shell and supply only its digest to the server. For example:

```sh
demo_bearer=$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(32))')
export AGENTSHIELD_OPERATOR_DIGEST=$(printf '%s' "$demo_bearer" | shasum -a 256 | cut -d' ' -f1)
export AGENTSHIELD_OPENAPI_ENABLED=true
.venv/bin/python -m backend.api
```

The app loads optional settings from the ignored `.env`. `GET /health` and opt-in `GET /openapi.json` are available at `http://127.0.0.1:8000` by default. To authorise a fictional proposal, send the generated key in the Bearer header and use the OpenAPI request example. Stop the server with Ctrl+C and clear the shell variables after use. Provision a separate digest for the auditor capability if needed. Do not reuse these demonstration keys elsewhere.

## Phase 5B local PostgreSQL mode

The default memory mode remains isolated. To use PostgreSQL, put separately generated local owner and runtime passwords in an ignored `.env` or export them from a restricted local configuration file. See `.env.example`. With the project virtual environment active, run:

```sh
docker compose up -d --wait postgres
.venv/bin/python -m alembic upgrade head
.venv/bin/python -m alembic current
.venv/bin/python -m backend.database.provision
```

Then follow the bearer setup above and run `AGENTSHIELD_STORAGE=postgres .venv/bin/python -m backend.api`. For routine API launch, supply the runtime password and keep the owner credential in a separate administrative environment. Explicit PostgreSQL mode refuses startup with unusable configuration or missing snapshots. Stopping the API leaves the database and volume intact. Use `docker compose stop postgres` to stop the database while retaining the volume.

Database tests require a separate Compose project. Prepare an ignored environment file with `AGENTSHIELD_DB_NAME=agentshield_test`, `AGENTSHIELD_DB_PORT=55433` and dedicated owner and runtime passwords. Start the test container from a fresh shell before exporting the file's values for pytest. Already exported environment variables can override Compose's env-file.

```sh
docker compose -p agentshield-test --env-file .env.postgres-test up -d --wait postgres
set -a
source .env.postgres-test
set +a
AGENTSHIELD_RUN_POSTGRES_TESTS=1 .venv/bin/python -m pytest -q
```

The integration fixture downgrades and rebuilds only `agentshield_test` on port 55433. Tests are skipped when the opt-in flag is absent. See the [database design](docs/architecture/database_design.md) for role separation, journal transactions and process-local lifecycle limits.

## Phase 6 local dashboard

Start the PostgreSQL-backed API using the local setup above. In a second terminal, run:

```sh
npm --prefix frontend ci
npm --prefix frontend run dev
```

Open `http://127.0.0.1:5173` and enter a locally provisioned demonstration credential. Operator access covers proposals and owned decision lookup. The auditor credential also unlocks audit and policy metadata. The dashboard uses live API data and keeps the credential and session history in memory. Comparative AgentDojo evaluation remains unverified.

The [demonstration guide](docs/development/frontend_demo.md) includes verification commands, screenshots and known limitations.

## Local development environment

The reference setup was verified on Apple Silicon macOS using Homebrew Python 3.11.18 at `/opt/homebrew/bin/python3.11` and pip 26.2.2 inside `.venv`. To reproduce it on the verified platform, run these commands from the repository root with a verified Python 3.11 interpreter on your PATH.

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.lock
.venv/bin/python -m pip check
```

[pyproject.toml](pyproject.toml) declares core, research and development dependencies and configures Ruff, mypy, pytest and coverage. [requirements.lock](requirements.lock) pins the complete resolved dependency set for Python 3.11 on macOS arm64. Resolve and verify the dependency groups again before adopting a different platform.

The VS Code workspace settings use `.venv` with the Python and Ruff extensions. If VS Code already has an interpreter selected for this workspace, use **Python: Select Interpreter** to choose the one in `.venv`.

Run `.venv/bin/ruff check .`, `.venv/bin/ruff format --check .` and `.venv/bin/python -m pytest` during development. Run `.venv/bin/python -m mypy backend tests` and use `.venv/bin/python -m pytest --cov --cov-report=term-missing` for branch coverage of `backend`. The Phase 5A suite passed 281 synthetic software tests, including the 228 existing cases. See the [development log](docs/development/development_log.md) for software coverage and limitations.

Docker CLI and daemon 29.8.0 and Docker Compose v5.5.1 were verified. Phase 5B verified the local PostgreSQL 16 service.

## Phase 7 verification and research gates

The local demonstrator passed software release verification on 26 November 2026. The baseline uses Python 3.11.18, pip 26.2.2, Node 24.21.0, npm 11.19.0 and a pinned PostgreSQL Compose image. Use the locked dependencies and local startup instructions above. See the [software verification summary](docs/evaluation/software_verification_summary.md) and [research readiness assessment](docs/research/research_readiness.md).

## Offline research preparation

Phase 8A.2 reconciled the selected source inventory in an isolated offline pipeline. Local candidate files stay outside Git. The evidence did not support a nonempty preliminary sample. See the [preparation report](docs/research/dataset_preparation.md) for reproducibility and current limits.

The Phase 8A.4 draft eligibility framework has been tested using fictional software fixtures. Subsequent feasibility reviews are recorded in the evidence index. See the [recovery report](docs/research/eligibility_recovery_report.md).

Phase 8A.5 assessed a bounded tranche under the student-reported accepted procedure. All 75 evidence packets await accountable verification, and no proposals are preliminarily eligible. See the [feasibility results](docs/research/eligibility_feasibility_results.md).

## Academic evaluation evidence

Phase 8E consolidates the tested gateway and published-data feasibility evidence for review. The alternative scope is provisional. See the [evidence index](docs/evaluation/evaluation_evidence_index.md), [dissertation evidence pack](docs/research/dissertation_evidence_pack.md) and [figure catalogue](docs/evaluation/figure_catalogue.md).

## Primary reference

Debenedetti, E., Zhang, J., Balunovic, M., Beurer-Kellner, L., Fischer, M., and Tramèr, F. (2024). *AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents*. Advances in Neural Information Processing Systems 37, Datasets and Benchmarks Track. [NeurIPS proceedings](https://proceedings.nips.cc/paper_files/paper/2024/hash/97091a5177d8dc64b1da8bf3e1f6fb54-Abstract-Datasets_and_Benchmarks_Track.html).

## Final local demonstration and assessor handover

Phase 10E verified checkpoint 017 with clean dependency installs, isolated PostgreSQL and Chrome. For assessor startup and shutdown, see the [artefact setup guide](docs/submission/artefact_setup_guide.md) and [demonstration checklist](docs/submission/demonstration_checklist.md). The [final verification report](docs/submission/final_verification_report.md) records both software and research limits. Comparative AgentDojo effectiveness remains unverified. Final submission packaging awaits confirmation.
