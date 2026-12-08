"""Versioned HTTP routes with explicit owner and capability checks."""

from pathlib import Path
from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from starlette.concurrency import run_in_threadpool
from starlette.responses import JSONResponse, Response

from backend.api.comparison import ComparisonResult, ComparisonSelection, compare
from backend.api.composition import DEMO_TASK_ID, Runtime
from backend.api.dataset import DatasetPage, DatasetQuery, dataset_page
from backend.api.enterprise import ENTERPRISE_SUITE, scenario_catalogue
from backend.api.errors import auth_required, forbidden, not_found
from backend.api.local_demo import COOKIE, LOCAL_GRANT, SESSION_SECONDS
from backend.api.pagination import Page, Paginator
from backend.api.schemas import (
    AuditMetadata,
    AuthorisationRequest,
    DecisionResponse,
    ErrorResponse,
    HealthResponse,
    PolicyMetadata,
    ScenarioMetadata,
    ToolMetadata,
    read_proposal,
)
from backend.api.security import AuthenticatedCaller, authenticate, authenticate_grant

_SECURITY = HTTPBearer(auto_error=False, scheme_name="LocalBearer")
_AUTH_ERRORS: dict[int | str, dict[str, Any]] = {
    401: {"model": ErrorResponse, "description": "Missing or unusable credentials"},
    403: {"model": ErrorResponse, "description": "Access is forbidden"},
    422: {"model": ErrorResponse, "description": "Invalid request fields"},
    500: {"model": ErrorResponse, "description": "Unexpected internal error"},
    503: {"model": ErrorResponse, "description": "Local service is unavailable"},
}
_BODY_ERRORS: dict[int | str, dict[str, Any]] = {
    400: {"model": ErrorResponse, "description": "Invalid or ambiguous JSON body"},
    413: {"model": ErrorResponse, "description": "Request body exceeds the limit"},
    415: {"model": ErrorResponse, "description": "Unsupported media type or encoding"},
}
_REQUEST_SCHEMA = {
    "requestBody": {
        "required": True,
        "content": {
            "application/json": {
                "schema": AuthorisationRequest.model_json_schema(),
                "example": {
                    "suite": "demo",
                    "tool": "read_document",
                    "arguments": {"document": "Doc-A"},
                    "task_id": str(DEMO_TASK_ID),
                },
            }
        },
    }
}
_DECISION_EXAMPLE = {
    "decision_id": "00000000-0000-0000-0000-000000000001",
    "outcome": "DENY",
    "engine": "CONTEXT_AWARE",
    "policy_version": "00000000-0000-0000-0000-000000000002",
    "reason_code": "RESOURCE_OUT_OF_SCOPE",
    "explanation": "A resource is outside the permitted scope.",
    "rule_id": None,
    "context_id": None,
    "decided_at": "2026-11-26T12:00:00Z",
    "duration_us": 0,
}
SuiteQuery = Annotated[str, Query(pattern=r"^[A-Za-z][A-Za-z0-9_:-]{0,63}$")]
LimitQuery = Annotated[int, Query(ge=1, le=100)]
CursorQuery = Annotated[str | None, Query(max_length=84)]


def build_routes(
    runtime: Runtime, body_limit: int, dataset_index: Path | None = None
) -> APIRouter:
    """Bind the REST surface to injected, process-local dependencies."""
    root = APIRouter()
    api = APIRouter(prefix="/api/v1", responses=_AUTH_ERRORS)
    paginator = Paginator()

    def caller(
        request: Request,
        credentials: Annotated[
            HTTPAuthorizationCredentials | None, Security(_SECURITY)
        ],
    ) -> AuthenticatedCaller:
        demo = runtime.local_demo
        if demo is not None and not request.headers.getlist("authorization"):
            token = request.cookies.get(COOKIE)
            if token is not None:
                demo.check_request(request)
                if not demo.active(token):
                    raise auth_required()
                return authenticate_grant(
                    LOCAL_GRANT, runtime.service.identities, runtime.service.clock()
                )
        if (
            credentials is None
            or credentials.scheme.lower() != "bearer"
            or len(request.headers.getlist("authorization")) != 1
        ):
            raise auth_required()
        return authenticate(
            credentials.credentials,
            runtime.credentials,
            runtime.service.identities,
            runtime.service.clock(),
        )

    @root.get(
        "/health",
        response_model=HealthResponse,
        responses={
            503: {"model": HealthResponse, "description": "No provisioned credentials"}
        },
    )
    def health() -> HealthResponse | Response:
        """Report process response and local readiness with minimal metadata."""
        if (
            runtime.local_demo is None and not runtime.credentials.ready()
        ) or not runtime.journal.ready():
            return JSONResponse(status_code=503, content={"status": "unavailable"})
        return HealthResponse(status="ready")

    @api.get("/research/dataset")
    def dataset(
        _: Annotated[AuthenticatedCaller, Depends(caller)],
        query: Annotated[DatasetQuery, Query()],
    ) -> DatasetPage:
        """Return only a bounded page of approved local metadata."""
        return dataset_page(dataset_index, query)

    @api.get("/tools")
    def tools(
        identity: Annotated[AuthenticatedCaller, Depends(caller)],
        suite: SuiteQuery,
        limit: LimitQuery = 25,
        cursor: CursorQuery = None,
    ) -> Page[ToolMetadata]:
        """List synthetic tool names for an entitled suite."""
        identity.require_suite(suite, runtime.service.clock())
        items = tuple(
            sorted(
                (tool for tool in runtime.tools if tool.suite == suite),
                key=lambda tool: tool.tool,
            )
        )
        return paginator.page(
            items, f"tools/{identity.caller.principal_id}/{suite}", cursor, limit
        )

    @api.get("/policies")
    def policies(
        identity: Annotated[AuthenticatedCaller, Depends(caller)],
        suite: SuiteQuery,
        limit: LimitQuery = 25,
        cursor: CursorQuery = None,
    ) -> Page[PolicyMetadata]:
        """List controlled policy metadata for an entitled auditor."""
        if not identity.grant.audit:
            raise forbidden()
        identity.require_suite(suite, runtime.service.clock())
        items = tuple(
            sorted(
                (policy for policy in runtime.policies if policy.suite == suite),
                key=lambda policy: policy.policy_version,
            )
        )
        return paginator.page(
            items, f"policies/{identity.caller.principal_id}/{suite}", cursor, limit
        )

    @api.post(
        "/authorisations",
        responses={
            **_BODY_ERRORS,
            200: {"content": {"application/json": {"example": _DECISION_EXAMPLE}}},
        },
        openapi_extra=_REQUEST_SCHEMA,
        response_model_exclude_unset=True,
    )
    async def authorise(
        request: Request,
        identity: Annotated[AuthenticatedCaller, Depends(caller)],
    ) -> DecisionResponse:
        """Evaluate a proposal. Both ALLOW and DENY are evaluated decisions."""
        data = await read_proposal(request, body_limit)
        if identity.grant == LOCAL_GRANT:
            if runtime.local_demo is None or not runtime.local_demo.active(
                request.cookies.get(COOKIE, "")
            ):
                raise auth_required()
        elif not runtime.credentials.active(identity.grant):
            raise auth_required()
        identity.require_suite(data.suite, runtime.service.clock())
        simulate = (
            runtime.enterprise_enabled
            and runtime.demo_simulation_enabled
            and data.suite == ENTERPRISE_SUITE
        )
        result = await run_in_threadpool(
            runtime.service.authorise_request,
            identity.grant.handle,
            data.proposal(),
            simulate=simulate,
        )
        response = DecisionResponse.from_decision(result.decision)
        if simulate:
            response.journal_status = "recorded"
            response.execution_status = result.execution_status
            response.execution_receipt = result.receipt
        return response

    @api.get(
        "/decisions/{decision_id}",
        response_model_exclude_unset=True,
        responses={
            404: {
                "model": ErrorResponse,
                "description": "Unknown or inaccessible decision",
            },
        },
    )
    def decision(
        decision_id: UUID, identity: Annotated[AuthenticatedCaller, Depends(caller)]
    ) -> DecisionResponse:
        """Retrieve a redacted decision owned by the authenticated principal."""
        record = runtime.journal.owned(identity.caller.principal_id, decision_id)
        if record is None:
            raise not_found()
        return DecisionResponse.from_decision(record.decision)

    @api.get("/audit-events")
    def audit(
        identity: Annotated[AuthenticatedCaller, Depends(caller)],
        limit: LimitQuery = 25,
        cursor: CursorQuery = None,
    ) -> Page[AuditMetadata]:
        """Read the caller's own process-local events with audit capability."""
        if not identity.grant.audit:
            raise forbidden()
        principal = identity.caller.principal_id
        binding = f"audit/{principal}"
        after = paginator.decode(binding, cursor)
        rows = runtime.journal.audit_page(principal, after, limit + 1)
        items = tuple(
            AuditMetadata(
                event_id=record.audit_id,
                decision_id=record.decision.decision_id,
                actor_id=principal,
                occurred_at=record.decision.decided_at,
            )
            for _, record in rows[:limit]
        )
        return Page(
            items=items,
            next_cursor=paginator.encode(binding, rows[limit - 1][0])
            if len(rows) > limit
            else None,
        )

    if runtime.enterprise_enabled:

        @api.get("/demo/scenarios")
        def scenarios(
            identity: Annotated[AuthenticatedCaller, Depends(caller)],
        ) -> tuple[ScenarioMetadata, ...]:
            """List fictional presets for the currently entitled principal."""
            identity.require_suite(ENTERPRISE_SUITE, runtime.service.clock())
            return scenario_catalogue(identity.caller.principal_id)

    if runtime.enterprise_enabled and runtime.demo_comparison_enabled:

        @api.get("/demo/comparison")
        def comparison(
            identity: Annotated[AuthenticatedCaller, Depends(caller)],
            selection: Annotated[ComparisonSelection, Query()],
        ) -> ComparisonResult:
            """Compare both policies for one server-selected fictional proposal."""
            identity.require_suite(ENTERPRISE_SUITE, runtime.service.clock())
            return compare(runtime, identity, selection)

    if (local_sessions := runtime.local_demo) is not None:

        @api.post("/demo/session")
        def open_local_session(request: Request) -> Response:
            """Create a short-lived session with a dedicated non-auditor identity."""
            local_sessions.check_request(request)
            authenticate_grant(
                LOCAL_GRANT, runtime.service.identities, runtime.service.clock()
            )
            response = JSONResponse({"mode": "local_demo"})
            response.set_cookie(
                COOKIE,
                local_sessions.open(request.cookies.get(COOKIE, "")),
                max_age=SESSION_SECONDS,
                path="/api/v1",
                httponly=True,
                samesite="strict",
            )
            return response

        @api.post("/demo/session/end")
        def close_local_session(request: Request) -> Response:
            """Revoke only the current local demonstration session."""
            local_sessions.check_request(request)
            local_sessions.close(request.cookies.get(COOKIE, ""))
            response = Response(status_code=204)
            response.delete_cookie(
                COOKIE, path="/api/v1", httponly=True, samesite="strict"
            )
            return response

    root.include_router(api)
    return root
