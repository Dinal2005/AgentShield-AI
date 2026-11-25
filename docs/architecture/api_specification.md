# REST API specification

Proposed FastAPI contract. Authenticate against a local identity boundary, derive caller and allowed suite from authenticated claims, and enforce role and object checks. Return no raw records or scope contents.

| Method and route | Request and validation | Response and access |
| --- | --- | --- |
| GET /health | No body | 200 ready or 503 unavailable, status only. Local health probe. |
| GET /api/v1/tools | suite, optional cursor and limit | 200 list of supported names and schema revisions. Authenticated suite access. |
| GET /api/v1/policies | suite, optional cursor and limit | 200 list of engine identifiers, version IDs and activation metadata. Authenticated suite access. |
| POST /api/v1/authorisations | Strict object with suite, tool, arguments, engine and optional task_id UUID. Reject extra keys. | 200 DecisionResponse, including DENY. Caller must be entitled to suite. Task binding checked server-side. |
| GET /api/v1/decisions/{decision_id} | UUID path | 200 DecisionResponse for owner or authorised auditor, otherwise 404. |
| GET /api/v1/audit-events | Optional cursor and limit | 200 redacted event list for authorised auditors only. |

Tool list items contain tool, suite and registry_revision. Policy list items contain suite, engine, policy_version, revision and active. Audit items contain event_id, decision_id, actor_id, event_type and occurred_at. All list responses use items and nullable next_cursor. Default limit 25, range 1–100. Cursors are opaque, integrity-protected, filter-bound and tied to stable ordering with an ID tie-break. Invalid filters and cursors produce 422. GET requests have no body. Protected endpoints return 401 for missing or invalid identity, 403 for inadequate route or suite permission and 503 for required service failures. Malformed JSON returns 400, unsupported media type 415, payload excess 413, invalid envelopes or arguments 422, and missing resource 404 where applicable.

DecisionResponse contains decision_id UUID, outcome ALLOW or DENY, engine enum STATIC or CONTEXT_AWARE, policy_version UUID, reason_code, explanation, nullable rule_id and context_id UUIDs, decided_at UTC timestamp and duration_us integer. A valid unknown tool is DENY UNSUPPORTED_TOOL once a valid policy snapshot is available. An invalid known-tool argument yields 422 ARGUMENT_VALIDATION_FAILED. A missing or stale context leads to policy DENY for a context-aware request that passes static checks.

HTTP errors carry code, safe message and request_id, with optional field paths for validation. Exclude input values and stack traces. Configuration and journal failures use 503 with safe codes. Failed requests have no authorisation decision response.

## Controlled context lookup

Reviewers provision immutable context through a restricted local administrative workflow with recorded provenance. Callers submit only an opaque task_id. Application resolves the current reviewed revision for the authenticated principal, task and suite. Treat absent or foreign context uniformly and verify its server-side binding, validity and provenance. The caller cannot set permissions, policy versions or context revisions. Static evaluation has no context lookup requirement. There is no runtime evaluation-run API. Approved aggregates may be loaded locally by the optional dashboard.
