# System architecture

Proposed modular monolith. Framework and database dependencies point towards ports defined by the application. The policy domain imports neither adapters nor research components.

| Layer | Responsibilities and interfaces |
| --- | --- |
| Presentation | Optional dashboard consumes the REST contract. It holds no authoritative scope. |
| API | FastAPI authenticates callers, checks envelope shape and maps application results to responses. |
| Application | AuthorisationService binds caller, suite, tool registry, active policy and trusted context. Uses ContextReader, PolicyReader and DecisionJournal ports. Injects clock and IDs. |
| Domain and policy | Canonical proposal, scope, reason and deterministic static and context-aware evaluators. Pure decisions use frozen inputs and evaluation time. |
| Persistence | SQLAlchemy adapters load immutable policy versions and reviewed context and commit decision and audit rows together. PostgreSQL enforces keys and service role permissions. |
| Offline research | Approved local harness imports the domain through the same validation and policy contracts. It supplies frozen policy and reviewed context and keeps labels in a separate analysis process. |

Request flow is API envelope validation, trusted binding and snapshot resolution, canonical arguments, policy decision, atomic journal, then response. Application errors map to typed HTTP errors. Policy denials are ordinary results. Validated deployment configuration selects one active policy version per suite and engine. The service resolves that immutable version and its registry for each request. The [operational service](authorisation_service.md) acquires a context lease before invoking the contextual engine. The engine applies the static gates before consulting context evidence. Paired offline configurations must share identical tool-operation rule sets. Offline runs pin an explicit version. See [policy design](policy_engine_design.md) and [API contract](api_specification.md).

Environment settings select database connectivity, identity integration, limits and active configuration references. Validate settings on startup, retrieve credentials from an ignored local environment or deployment secrets, and log only safe identifiers. Source archive files and research references have no runtime mounts.

## Phase 6 browser client

The React dashboard uses the FastAPI adapter through a local Vite proxy. Gateway policy selection, trusted context, decision ownership and journal transactions stay within the backend. Operational views consume the redacted HTTP projections. Research reporting remains pending and independent of the demonstration. See the [dashboard design](frontend_design.md).
