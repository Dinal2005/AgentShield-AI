# System architecture

Implemented local modular monolith with a separate browser client. Framework and database dependencies point towards ports defined by the application. The policy domain imports neither adapters nor research components.

| Layer | Responsibilities and interfaces |
| --- | --- |
| Presentation | The React dashboard consumes the REST contract. It holds no authoritative scope. |
| API | FastAPI authenticates callers, checks envelope shape and maps application results to responses. |
| Application | AuthorisationService binds caller, suite, tool registry, active policy and trusted context. Uses ContextProvider, PolicyProvider, IdentityProvider and DecisionJournal contracts. |
| Domain and policy | Canonical proposal, scope, reason and deterministic static and context-aware evaluators. Pure decisions use frozen inputs and evaluation time. |
| Persistence | At startup SQLAlchemy verifies the provisioned policy digest against the built-in operational catalogue and loads approved revision-one contexts into the local provider. The PostgreSQL journal commits each decision with its audit event. Current revision selection, facts and revocation are process-local. PostgreSQL enforces keys and service role permissions. |
| Offline research | The pending offline harness would import the domain through the same validation and policy contracts. It supplies frozen policy and reviewed context and keeps labels in a separate analysis process. |

Request flow is API envelope validation, trusted binding and snapshot resolution, canonical arguments, policy decision, atomic journal, then response. Application errors map to typed HTTP errors. Policy denials are ordinary results. Startup composition selects the configured context-aware policy by suite. The service resolves the loaded policy and registry for each request. The static engine has no operational fallback route. The [operational service](authorisation_service.md) acquires a context lease before invoking the contextual engine. The engine applies the static gates before consulting context evidence. Paired offline configurations must share identical tool-operation rule sets. Offline runs pin an explicit version. See [policy design](policy_engine_design.md) and [API contract](api_specification.md).

Environment settings select database connectivity, identity integration, limits and active configuration references. Validate settings on startup, retrieve credentials from an ignored local environment or deployment secrets, and log only safe identifiers. Source archive files and research references have no runtime mounts.

## Phase 6 browser client

The React dashboard uses the FastAPI adapter through a local Vite proxy. Gateway policy selection, trusted context, decision ownership and journal transactions stay within the backend. Operational views consume the redacted HTTP projections. Research reporting remains pending and independent of the demonstration. See the [dashboard design](frontend_design.md).
