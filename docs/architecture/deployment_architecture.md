# Deployment architecture

Proposed local deployment for development and demonstration. Run FastAPI in one local process, with PostgreSQL 16 in a local Compose service when implementation is approved. Bind to loopback by default, use a persistent local volume for PostgreSQL and avoid public database ports where network topology allows. A local browser may serve the optional dashboard from the same origin. A separate offline Python process runs only after research approval and reads the archive without writing it.

Use separate runtime and provisioning database roles, environment-based configuration, local secret storage and a readiness probe. Keep backups and research files outside version control. Pin versions and record environment deviations. A shared process and database reduce operational complexity while retaining a single-host failure domain. See the [deployment diagram](uml_diagrams.md#10-deployment). Public hosting, distributed queues and orchestration are outside the proposed release.

## Phase 5B local deployment

PostgreSQL runs in the dedicated `agentshield` Compose project on `127.0.0.1:55432` with named volume `agentshield_postgres_data`. Port 55432 was chosen because the usual local PostgreSQL ports were already in use. The image is pinned to `postgres:16@sha256:ca0bd484cb98bf4b24eb1010e73fb3fcbd6714d240fbc1a10eea5b7dbecb641d`. The verified arm64 server reports PostgreSQL 16.15. A separate disposable Compose project uses port 55433 for integration tests.

The host FastAPI process uses the restricted runtime role. Alembic and provisioning use the distinct owner role. Explicit `AGENTSHIELD_STORAGE=postgres` requires usable settings, migration and approved snapshots at startup. Runtime readiness probes the database and journal tables. A failing database cannot cause fallback to the memory adapter. The previous memory mode remains available for isolated verification. Synchronous write work runs in the existing worker thread, and synchronous GET endpoints also use worker threads.

## Phase 6 loopback topology

Chrome connects to Vite on `127.0.0.1:5173` for development or `127.0.0.1:4173` for local build preview. Vite proxies the six dashboard endpoint patterns to FastAPI on `127.0.0.1:8000` by default. The PostgreSQL profile continues to use port `55432` on loopback. The integration check used port `8016` for FastAPI and preserved the existing demo volume. See the [demonstration guide](../development/frontend_demo.md).
