"""Compose and protect the local FastAPI application."""

import logging
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, Request
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.responses import Response

from backend.api.composition import Runtime, compose_demo, demo_catalogue
from backend.api.enterprise import enterprise_catalogue, verify_enterprise_contexts
from backend.api.errors import PublicError, error_response, register_errors
from backend.api.routes import build_routes
from backend.api.settings import ApiSettings
from backend.database.catalogue import load_contexts
from backend.database.config import DatabaseSettings
from backend.database.journal import PostgresJournal

_LOG = logging.getLogger("agentshield.api")


def create_app(
    settings: ApiSettings | None = None, runtime: Runtime | None = None
) -> FastAPI:
    """Build a local API with configured providers or isolated test dependencies."""
    settings = settings if settings is not None else ApiSettings()
    engine = None
    if settings.storage == "postgres":
        if runtime is not None:
            raise ValueError("Explicit runtime injection requires memory mode.")
        engine = DatabaseSettings().engine()
        try:
            _, version = demo_catalogue()
            snapshots = load_contexts(engine, version)
            if settings.enterprise_enabled:
                _, static, contextual = enterprise_catalogue()
                enterprise_snapshots = load_contexts(
                    engine, contextual, companion=static
                )
                verify_enterprise_contexts(enterprise_snapshots)
                snapshots += enterprise_snapshots
            runtime = compose_demo(
                settings, journal=PostgresJournal(engine), snapshots=snapshots
            )
        except BaseException:
            engine.dispose()
            raise
    elif runtime is None:
        runtime = compose_demo(settings)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        try:
            yield
        finally:
            if engine is not None:
                engine.dispose()

    app = FastAPI(
        title=settings.name,
        version=settings.version,
        description="Local demonstration of contextual tool-action authorisation.",
        debug=False,
        lifespan=lifespan,
        redirect_slashes=False,
        docs_url=None,
        redoc_url=None,
        openapi_url="/openapi.json" if settings.openapi_enabled else None,
    )
    register_errors(app)
    if settings.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=list(settings.cors_origins),
            allow_methods=["GET", "POST"],
            allow_headers=["Authorization", "Content-Type"],
            allow_credentials=False,
        )

    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])

    @app.middleware("http")
    async def protect_response(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        request.state.request_id = uuid4().hex
        try:
            response = await call_next(request)
        except Exception:
            # Do not let an ASGI error handler re-raise sensitive exception text to server logs.
            _LOG.error(
                "Local API request failed (request_id=%s)",
                request.state.request_id,
            )
            response = error_response(
                request,
                PublicError(500, "INTERNAL_ERROR", "An unexpected error occurred."),
            )
        response.headers["X-Request-ID"] = request.state.request_id
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    app.include_router(
        build_routes(runtime, settings.max_request_bytes, settings.dataset_index)
    )
    return app
