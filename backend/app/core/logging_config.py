"""Structured JSON logging and request tracking."""

import json
import logging
from datetime import UTC, datetime
from time import perf_counter
from uuid import uuid4

from fastapi import Request

logger = logging.getLogger("phishguard")

if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)

logger.setLevel(logging.INFO)
logger.propagate = False


def log_event(
    event: str,
    level: int = logging.INFO,
    **details,
) -> None:
    """Write a structured JSON log entry."""

    entry = {
        "timestamp": datetime.now(UTC).isoformat(),
        "level": logging.getLevelName(level),
        "event": event,
        **details,
    }

    logger.log(
        level,
        json.dumps(entry, default=str),
    )


async def request_logging_middleware(
    request: Request,
    call_next,
):
    """Assign a request ID and log API response time."""

    request_id = str(uuid4())

    request.state.request_id = request_id

    start_time = perf_counter()

    try:
        response = await call_next(request)

    except Exception:
        duration_ms = round(
            (perf_counter() - start_time) * 1000,
            2,
        )

        log_event(
            "request_failed",
            level=logging.ERROR,
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status_code=500,
            duration_ms=duration_ms,
        )

        raise

    duration_ms = round(
        (perf_counter() - start_time) * 1000,
        2,
    )

    response.headers["X-Request-ID"] = request_id

    response.headers["X-Response-Time-Ms"] = str(duration_ms)

    log_event(
        "request_completed",
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        duration_ms=duration_ms,
    )

    return response
