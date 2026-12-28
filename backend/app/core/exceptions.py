"""Centralised API exception handling."""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import (
    HTTPException as StarletteHTTPException,
)

from backend.app.core.logging_config import log_event


def error_response(
    request: Request,
    status_code: int,
    detail: str,
    headers: dict | None = None,
) -> JSONResponse:
    """Return a consistent API error response."""

    request_id = getattr(
        request.state,
        "request_id",
        "unknown",
    )

    response_headers = dict(headers or {})

    response_headers["X-Request-ID"] = request_id

    return JSONResponse(
        status_code=status_code,
        content={
            "detail": detail,
            "status_code": status_code,
            "request_id": request_id,
        },
        headers=response_headers,
    )


async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    """Handle HTTP exceptions."""

    return error_response(
        request=request,
        status_code=exc.status_code,
        detail=str(exc.detail),
        headers=exc.headers,
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """Handle invalid request parameters and bodies."""

    errors = exc.errors()

    fields = [".".join(str(part) for part in error["loc"]) for error in errors]

    detail = "Invalid request fields: " + ", ".join(fields)

    return error_response(
        request=request,
        status_code=422,
        detail=detail,
    )


async def unhandled_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """Handle unexpected application errors."""

    log_event(
        "unhandled_exception",
        level=logging.ERROR,
        request_id=getattr(
            request.state,
            "request_id",
            "unknown",
        ),
        exception_type=type(exc).__name__,
        path=request.url.path,
    )

    return error_response(
        request=request,
        status_code=500,
        detail="An internal server error occurred.",
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register application exception handlers."""

    app.add_exception_handler(
        StarletteHTTPException,
        http_exception_handler,
    )

    app.add_exception_handler(
        RequestValidationError,
        validation_exception_handler,
    )

    app.add_exception_handler(
        Exception,
        unhandled_exception_handler,
    )
