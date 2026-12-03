# REST API specification

Implemented local FastAPI contract as of 26 November 2026. Authenticate against a local identity boundary, derive caller and allowed suite from authenticated claims, and enforce role and object checks. Return no raw records or scope contents.

| Method and route | Request and validation | Response and access |
| --- | --- | --- |
| GET /health | No body | 200 ready or 503 unavailable, status only. Local health probe. |
| GET /api/v1/tools | suite, optional cursor and limit | 200 list of supported names and schema revisions. Authenticated suite access. |
| GET /api/v1/policies | suite, optional cursor and limit | 200 list of engine identifiers, version IDs and activation metadata. Auditor capability and authenticated suite access. |
| POST /api/v1/authorisations | Strict object with suite, tool, arguments and optional task_id UUID. Reject extra keys. The adapter supplies the proposal ID and the service selects the operational policy. | 200 DecisionResponse, including DENY. Caller must be entitled to suite. Task binding checked server-side. |
| GET /api/v1/decisions/{decision_id} | UUID path | 200 DecisionResponse for the owner only, otherwise 404. |
| GET /api/v1/audit-events | Optional cursor and limit | 200 redacted event list for callers with auditor capability, scoped to their own principal. |

Tool list items contain tool, suite, registry_revision and source. Policy list items contain policy_id, suite, engine, policy_version, revision, active and configuration_digest. Audit items contain event_id, decision_id, actor_id, event_type and occurred_at. All list responses use items and nullable next_cursor. Default limit 25, range 1–100. Cursors are opaque, integrity-protected, filter-bound and bound to the principal and route, and scoped to the suite filter when applicable. Tool and policy items use sorted identifiers. Audit items use append order. PostgreSQL orders by durable sequence. The separate memory profile orders by its in-process append sequence. Invalid filters and cursors produce 422. GET requests have no body. Protected endpoints return 401 for missing or invalid identity, 403 for inadequate route or suite permission and 503 for required service failures. Malformed JSON returns 400, unsupported media type 415, payload excess 413, invalid envelopes or arguments 422, and missing resource 404 where applicable.

DecisionResponse contains decision_id UUID, outcome ALLOW or DENY, engine enum STATIC or CONTEXT_AWARE, policy_version UUID, reason_code, explanation, nullable rule_id and context_id UUIDs, decided_at UTC timestamp and duration_us integer. A valid unknown tool is DENY UNSUPPORTED_TOOL once a valid policy snapshot is available. An invalid known-tool argument yields 422 ARGUMENT_VALIDATION_FAILED. A missing or stale context leads to policy DENY for a context-aware request that passes static checks.

HTTP errors carry code, safe message and request_id, without input details. Exclude input values and stack traces. Configuration and journal failures use 503 with safe codes. Failed requests have no authorisation decision response.

## Controlled context lookup

Reviewers provision immutable context through a restricted local administrative workflow with recorded provenance. Callers submit only an opaque task_id. Application resolves the current reviewed revision for the authenticated principal, task and suite. Treat absent or foreign context uniformly and verify its server-side binding, validity and provenance. The local composition code provisions only fictional contexts. The caller cannot set permissions, policy versions or context revisions. Static evaluation has no context lookup requirement. There is no runtime evaluation-run API. The dashboard currently shows research reporting as pending.

## Transport and validation

The application factory builds six endpoints and optional raw OpenAPI JSON. Schema availability is opt-in and the interactive documentation UI is disabled. Readiness requires both credential provisioning and an available journal. PostgreSQL mode checks the expected migration and journal tables. Readiness does not establish validity for a particular caller.

Protected submission precedence is bearer and identity verification, media type and framing checks, bounded ASGI stream reading, UTF-8 decoding and nesting check, strict single JSON decode, HTTP field schema, credential recheck and suite entitlement, then application service. Requests accept uncompressed application/json with optional UTF-8 charset. The default body limit is 32,768 bytes. Depth is limited to eight structural levels. Duplicate object members at any level, invalid encoding, ambiguous framing, malformed JSON and non-finite numeric values return 400. Unsupported media returns 415, size violations return 413 and structural contract violations return 422. Body limits also apply when Content-Length is absent.

Every evaluated decision is returned with 200 whether ALLOW or DENY. Caller errors map to 401 or 403, and foreign or unknown decisions to the same 404 message. Mandatory audit and controlled provider failures return 503. Unexpected errors return a redacted 500 and log only a server-generated request correlation ID. The loopback Host and CORS middleware may reject transport requests before route error mapping. Sensitive responses use no-store and nosniff. The memory profile uses a bounded volatile journal. The PostgreSQL profile uses the durable transaction described below.

The verified Uvicorn command is `.venv/bin/python -m backend.api`. See the [local startup instructions](../../README.md#phase-5a-local-rest-api). Engine durations retain their existing scope. No separate HTTP, service or research measurement is reported.

## Phase 5B storage integration

Routes remain unchanged. In explicit PostgreSQL mode, readiness checks the actual required migration and journal tables. Decision retrieval queries by principal and decision ID. Audit queries filter principal and use a sequence keyset with bounded lookahead, preserving append order across inserts. The HMAC cursor remains bound to principal and route, and is invalid after API restart. Unknown and foreign decisions share 404. Database read or mandatory journal failure yields a redacted 503. The memory adapter remains a separate verification mode.

## Enterprise demonstration comparison

`GET /api/v1/demo/scenarios` is available with `AGENTSHIELD_ENTERPRISE_ENABLED=true`. It requires a bearer credential entitled to the enterprise suite. It returns only fictional scenarios for that principal, including typed presets and informational permission summaries.

`GET /api/v1/demo/comparison?scenario=COM-01&preset=unauthorised` requires both the enterprise flag and `AGENTSHIELD_DEMO_COMPARISON_ENABLED=true`. It also requires auditor capability and enterprise entitlement. The accepted preset values are `legitimate` and `unauthorised`. Additional query fields are invalid. The server resolves the fixture and controlled context. Unknown scenarios or a disabled route return 404. Missing or revoked credentials return 401 and insufficient entitlement or capability returns 403.

The response contains `comparison_id`, `static` and `contextual`. Each result includes engine, policy version, outcome, reason code, explanation and duration in microseconds. It includes no operational decision ID. Comparison references cannot be used for operational lookup. Results do not enter the operational journal, and this route does not change the behaviour of `POST /api/v1/authorisations`.

## Fictional simulation response

With `AGENTSHIELD_ENTERPRISE_ENABLED=true` and `AGENTSHIELD_DEMO_SIMULATION_ENABLED=true`, a completed enterprise authorisation includes `journal_status: "recorded"` and `execution_status`. The latter is `not_attempted` for a DENY, `simulated` for an inert receipt, or `failed` when the simulator fails after the journal acknowledges an ALLOW. `execution_receipt` is null except for a simulation receipt, which has `receipt_id` and `operation` (READ or SEND). The status describes acknowledgement from the configured journal. A memory journal is volatile.

The optional fields are omitted for the legacy profile, disabled simulation, stored decision lookup and comparison results. Authentication, validation and journal errors retain their existing HTTP error responses. Receipt IDs are presentation references with no lookup or execution authority.

## Local assessor session

`AGENTSHIELD_LOCAL_DEMO_ENABLED` defaults to false. When enabled, startup requires IPv4 loopback, memory storage, no CORS and an explicit IPv4 loopback dashboard origin. Use the same-origin Vite proxy and trusted local host. Non-loopback peers, forwarded headers, cross-origin bootstrap calls and requests missing the same-origin fetch markers fail closed.

`POST /api/v1/demo/session` issues an opaque HttpOnly SameSite=Strict cookie scoped to the API path. A process-local bounded session table stores only digests, with 30-minute expiry. The configured loopback HTTP transport is a local demo only. Session identifiers are unavailable to dashboard JavaScript. `POST /api/v1/demo/session/end` revokes the specific session. The cookie resolves a dedicated operator identity through the trusted identity provider. Bearer authentication remains separate and has precedence when an Authorization header is present. This profile assumes a trusted local machine and is unsuitable behind a remote reverse proxy. The assessor principal shares fictional decision ownership across its local sessions and cannot access the audit feed or auditor comparison.
