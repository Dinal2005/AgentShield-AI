# Artefact setup guide

Run these commands from the repository root. Use Apple Silicon macOS with Python 3.11, Docker with Compose v2-compatible commands, Node 24 and npm. The verified versions were Python 3.11.18, Node 24.21.0, npm 11.19.0 and PostgreSQL 16. Playwright uses an installed Google Chrome. The Python lock targets macOS arm64. Wheel availability and reproducibility on other platforms need separate verification.

## Install the locked dependencies

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.lock
.venv/bin/python -m pip check
npm --prefix frontend ci
```

Use the absolute path to your Python 3.11 executable if it is outside your PATH. No research archive is needed for deployment or the synthetic tests.

## Choose a demonstration profile

Use the credential-free local profile for assessor access and fictional decisions without persistence. Use the authenticated PostgreSQL profile for persistent history and authorised audit and policy comparison. Both profiles use loopback.

### Credential-free local assessor

Run these in separate terminals from the repository root. The local profile requires memory storage, no configured CORS origins and the exact IPv4 loopback dashboard origin. It requires no bearer credential for operator access.

```sh
AGENTSHIELD_STORAGE=memory AGENTSHIELD_HOST=127.0.0.1 AGENTSHIELD_PORT=8017 \
AGENTSHIELD_LOCAL_DEMO_ENABLED=true AGENTSHIELD_LOCAL_DEMO_ORIGIN=http://127.0.0.1:5180 \
AGENTSHIELD_CORS_ORIGINS='[]' AGENTSHIELD_ENTERPRISE_ENABLED=true \
.venv/bin/python -m backend.api
```

```sh
AGENTSHIELD_FRONTEND_API_ORIGIN=http://127.0.0.1:8017 \
npm --prefix frontend run dev -- --port 5180 --bypass-lock
```

Open `http://127.0.0.1:5180`. The banner identifies the dedicated local operator session, which expires after 30 minutes. Sign out to revoke it. Audit and live comparison require a separately provisioned bearer auditor. For such a walkthrough, provision the auditor digest and enable the comparison flag before startup, then sign out of local access and use the normal credential form. Stop both isolated processes with Ctrl+C. Restart the API with `AGENTSHIELD_LOCAL_DEMO_ENABLED=false` to remove local access.

## Prepare PostgreSQL

On a fresh checkout, copy `.env.example` to the ignored `.env` and restrict its permissions. Set a high-entropy `AGENTSHIELD_DB_PASSWORD` in that file. In a separate administrative shell, export a different high-entropy `AGENTSHIELD_DB_OWNER_PASSWORD` for Compose, Alembic and provisioning. Keep the owner password out of the runtime `.env`. Keep the default loopback binding and port 55432. For an existing database, use its existing configuration and retain its volume.

```sh
docker compose up -d --wait postgres
.venv/bin/python -m alembic upgrade head
.venv/bin/python -m alembic current
.venv/bin/python -m backend.database.provision
```

Run migration and provisioning with schema-owner configuration. Use only runtime database permissions in the API process. See the [database design](../architecture/database_design.md) and [repository setup](../../README.md#phase-5b-local-postgresql-mode).

## Run the API and dashboard

In the API terminal, create separate ephemeral browser credentials. Register the digests with the API and use the corresponding original value in the browser sign-in form. Use a trusted local terminal and keep the originals out of configuration files, screen shares and logs.

```sh
demo_operator=$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(32))')
demo_auditor=$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(32))')
export AGENTSHIELD_OPERATOR_DIGEST=$(printf '%s' "$demo_operator" | shasum -a 256 | cut -d' ' -f1)
export AGENTSHIELD_AUDITOR_DIGEST=$(printf '%s' "$demo_auditor" | shasum -a 256 | cut -d' ' -f1)
AGENTSHIELD_STORAGE=postgres AGENTSHIELD_LOCAL_DEMO_ENABLED=false .venv/bin/python -m backend.api
```

In a separate terminal, run `npm --prefix frontend run dev`. Open `http://127.0.0.1:5173`. Check `curl --fail --silent http://127.0.0.1:8000/health` for readiness. If you change the API port, set `AGENTSHIELD_FRONTEND_API_ORIGIN` to the corresponding loopback origin in the Vite terminal. Follow the [demonstration checklist](demonstration_checklist.md).

## Test and shut down

Run the PostgreSQL tests only against the isolated `agentshield_test` database on port 55433. Supply dedicated credentials in ignored `.env.postgres-test`, with `AGENTSHIELD_DB_NAME=agentshield_test` and `AGENTSHIELD_DB_PORT=55433`. Begin in a fresh shell, because exported variables override Compose's environment file. The integration fixture migrates the test database down and back up. Stop the live Vite process before running Playwright.

```sh
docker compose -p agentshield-test --env-file .env.postgres-test up -d --wait postgres
(
  set -a
  . ./.env.postgres-test
  set +a
  AGENTSHIELD_RUN_POSTGRES_TESTS=1 .venv/bin/python -m pytest -q tests
)
docker compose -p agentshield-test --env-file .env.postgres-test stop postgres
.venv/bin/python -m pytest -q experiments/tests
npm --prefix frontend test
```

Sign out, stop Vite and the API with Ctrl+C, and unset the temporary bearer variables and exported digests. If stopping the demo database, run `docker compose stop postgres` from the administrative shell to retain the volume.

## Enterprise profile and troubleshooting

For a fresh database, migrate first and use `AGENTSHIELD_ENTERPRISE_ENABLED=true .venv/bin/python -m backend.database.provision` with both local database credentials available. For an existing enterprise database, the same command adds the newer policy and DOC-04 rows. It leaves older rows intact. For routine startup, use the runtime database password and these flags in the API terminal:

```sh
AGENTSHIELD_STORAGE=postgres AGENTSHIELD_LOCAL_DEMO_ENABLED=false AGENTSHIELD_ENTERPRISE_ENABLED=true \
AGENTSHIELD_DEMO_COMPARISON_ENABLED=true AGENTSHIELD_DEMO_SIMULATION_ENABLED=true \
.venv/bin/python -m backend.api
```

The latter two flags independently enable auditor comparison and fictional receipts. Stop and restart only the API to change flags. If Compose reports a missing owner password, use the administrative shell. A readiness failure can indicate a mismatched port, expired credentials, missing snapshots or unusable database configuration. Check `.venv/bin/python -m alembic current` with the owner configuration and verify scope before running provisioning. Avoid using the guarded test database as the assessor's persistent demo.

If ports 8000 or 5173 are occupied, give the isolated API another `AGENTSHIELD_PORT` and point Vite at it using `AGENTSHIELD_FRONTEND_API_ORIGIN`. For example use `npm --prefix frontend run dev -- --port 5180 --bypass-lock` when another Vite instance in this checkout is already running. Use `AGENTSHIELD_PLAYWRIGHT_PORT=5178 npm --prefix frontend test` to run automated browser checks alongside the demo. [Isolated startup commands](../development/frontend_demo.md#phase-10c-isolated-enterprise-demonstration)

## Optional offline research reproduction

Acquire the author-linked ZIP independently via Appendix E.3 and follow the recorded scope and redistribution limitations. Verify both local archive copies with `shasum -a 256 runs.zip datasets/raw/runs.zip`. The expected SHA-256 is `c607d4f4337aba534af50a4b289fd499cb4f3cfd6357c88be802956dd5b84cd4`. This is the project's recorded hash, and has no publisher signature. Restore a safe extraction and the pinned historical cache using the documented procedure. The operational demo and automated tests need no archive. [Provenance](../research/dataset_provenance.md) · [Source cache](../research/source_cache_reproduction.md) · [Offline preparation](../research/dataset_preparation.md)


For the published aggregate dashboard, regenerate directly from the verified ZIP. The fictional export uses the independent in-memory comparison API. Neither command runs AgentDojo or a live service.

```sh
.venv/bin/python -m experiments.archive_outcomes datasets/raw/runs.zip .venv/archive-outcomes.json
cmp docs/evaluation/agentdojo_archive_outcomes.json .venv/archive-outcomes.json
.venv/bin/python -m experiments.fictional_outcomes .venv/fictional-outcomes.json
cmp docs/evaluation/fictional_outcomes.json .venv/fictional-outcomes.json
```

See [published analytics and denominators](../evaluation/published_archive_analytics.md).

## Optional dataset explorer

For authorised local use, generate the metadata index from the verified ZIP and preserved Phase 8A.2 outputs using the [explorer instructions](../evaluation/dataset_explorer.md#reconcile-and-reproduce). Add `AGENTSHIELD_DATASET_INDEX=datasets/processed/phase10g/index.json` to the intended API launch environment. Open **AgentDojo Dataset Explorer** after sign-in. Leave the index outside the submission copy unless its distribution has been confirmed. Without a configured index, the explorer reports that it is unavailable and the aggregate Research Evaluation page still works.

To start the final password-free presentation with the optional index, run the following in separate terminals from the repository root after generating the index:

```sh
AGENTSHIELD_STORAGE=memory AGENTSHIELD_HOST=127.0.0.1 AGENTSHIELD_PORT=8017 \
AGENTSHIELD_LOCAL_DEMO_ENABLED=true AGENTSHIELD_LOCAL_DEMO_ORIGIN=http://127.0.0.1:5180 \
AGENTSHIELD_CORS_ORIGINS='[]' AGENTSHIELD_ENTERPRISE_ENABLED=true \
AGENTSHIELD_DEMO_SIMULATION_ENABLED=true AGENTSHIELD_DEMO_COMPARISON_ENABLED=false \
AGENTSHIELD_DATASET_INDEX=datasets/processed/phase10g/index.json .venv/bin/python -m backend.api
```

```sh
AGENTSHIELD_FRONTEND_API_ORIGIN=http://127.0.0.1:8017 VITE_API_BASE_URL='' \
npm --prefix frontend run dev -- --port 5180 --bypass-lock
```

Open `http://127.0.0.1:5180`. Use Ctrl+C in both terminals to stop this pair. The memory-backed instance does not use the existing PostgreSQL database. Live policy comparison remains outside the password-free profile. The recorded fictional comparison is available to the local operator.
