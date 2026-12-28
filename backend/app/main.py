from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.auth import router as auth_router
from backend.app.api.health import router as health_router
from backend.app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    description=("Phishing Report Triage and SOC Response Assistant"),
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    docs_url="/docs",
    redoc_url="/redoc",
)


# Allow communication with the Angular frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


# Register API routers
app.include_router(health_router)
app.include_router(auth_router)


@app.get("/", tags=["System"])
def root() -> dict[str, str]:
    return {
        "message": "Welcome to PhishGuard",
        "version": settings.APP_VERSION,
        "documentation": "/docs",
        "health": "/health",
    }
