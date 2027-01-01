"""PhishGuard FastAPI application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.agent import router as agent_router
from backend.app.api.ai import router as ai_router
from backend.app.api.approvals import router as approval_router
from backend.app.api.auth import router as auth_router
from backend.app.api.health import router as health_router
from backend.app.api.ingestion import router as ingestion_router
from backend.app.api.rag import router as rag_router
from backend.app.api.soc import router as soc_router
from backend.app.core.config import get_settings
from backend.app.core.exceptions import register_exception_handlers
from backend.app.core.logging_config import (
    request_logging_middleware,
)

settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    description="Phishing Report Triage and SOC Response Assistant",
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
    ],
    allow_headers=[
        "Authorization",
        "Content-Type",
    ],
    expose_headers=[
        "X-Request-ID",
        "X-Response-Time-Ms",
    ],
)

app.middleware("http")(request_logging_middleware)

register_exception_handlers(app)

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(ingestion_router)
app.include_router(soc_router)
app.include_router(ai_router)
app.include_router(rag_router)
app.include_router(agent_router)
app.include_router(approval_router)


@app.get("/", tags=["System"])
def root() -> dict[str, str]:
    """Return application information."""

    return {
        "message": "Welcome to PhishGuard",
        "version": settings.APP_VERSION,
        "documentation": "/docs",
        "health": "/health",
    }
