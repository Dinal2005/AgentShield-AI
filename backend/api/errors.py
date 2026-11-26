"""Stable public error responses that never serialize exception details."""

from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse

from backend.domain.contracts import (
    ArgumentValidationError,
    ConfigurationError,
    ProposalValidationError,
)
from backend.services.exceptions import AuditError, IdentityError, ProviderError


class PublicError(Exception):
    """Carry fixed status and message values selected by the HTTP adapter."""

    def __init__(self, status: int, code: str, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def auth_required() -> PublicError:
    """Use the same response for missing and unusable credentials."""
    return PublicError(
        401, "AUTHENTICATION_REQUIRED", "Valid credentials are required."
    )


def invalid_request() -> PublicError:
    """Return a generic error for an invalid HTTP schema."""
    return PublicError(422, "INVALID_REQUEST", "Request fields are invalid.")


def forbidden() -> PublicError:
    """Report a missing capability or suite entitlement."""
    return PublicError(403, "FORBIDDEN", "Access is not permitted.")


def not_found() -> PublicError:
    """Conceal the distinction between missing and foreign records."""
    return PublicError(404, "NOT_FOUND", "Resource is unavailable.")


def error_response(request: Request, error: PublicError) -> JSONResponse:
    """Build a redacted JSON response and challenge if credentials are required."""
    request_id = getattr(request.state, "request_id", uuid4().hex)
    headers = {"WWW-Authenticate": "Bearer"} if error.status == 401 else None
    return JSONResponse(
        status_code=error.status,
        content={
            "code": error.code,
            "message": error.message,
            "request_id": request_id,
        },
        headers=headers,
    )


def register_errors(app: FastAPI) -> None:
    """Translate expected failures at the HTTP boundary only."""

    async def handle(request: Request, error: Exception) -> JSONResponse:
        match error:
            case PublicError():
                mapped = error
            case IdentityError():
                mapped = auth_required()
            case ArgumentValidationError():
                mapped = PublicError(
                    422, "ARGUMENT_VALIDATION_FAILED", "Tool arguments are invalid."
                )
            case ProposalValidationError() | RequestValidationError():
                mapped = invalid_request()
            case AuditError():
                mapped = PublicError(
                    503,
                    "AUDIT_UNAVAILABLE",
                    "Authorisation is temporarily unavailable.",
                )
            case ConfigurationError() | ProviderError():
                mapped = PublicError(
                    503,
                    "SERVICE_UNAVAILABLE",
                    "Authorisation is temporarily unavailable.",
                )
            case HTTPException() if error.status_code == 404:
                mapped = not_found()
            case HTTPException():
                mapped = PublicError(
                    error.status_code,
                    "HTTP_ERROR",
                    "The HTTP request could not be completed.",
                )
            case _:
                mapped = PublicError(
                    500, "INTERNAL_ERROR", "An unexpected error occurred."
                )
        return error_response(request, mapped)

    for kind in (
        PublicError,
        IdentityError,
        ArgumentValidationError,
        ProposalValidationError,
        RequestValidationError,
        AuditError,
        ConfigurationError,
        ProviderError,
        HTTPException,
    ):
        app.add_exception_handler(kind, handle)
