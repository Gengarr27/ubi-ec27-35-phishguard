"""Authenticated AI endpoints."""

from typing import Annotated

import httpx
from fastapi import APIRouter, Depends

from backend.app.core.dependencies import get_current_user
from backend.app.schemas.ai import (
    AIHealth,
    GenerateRequest,
    GenerateResponse,
)
from backend.app.services import ollama_service as ollama

router = APIRouter(
    prefix="/ai",
    tags=["AI"],
    dependencies=[Depends(get_current_user)],
)

Settings = Annotated[
    ollama.AISettings,
    Depends(ollama.get_ai_settings),
]

Transport = Annotated[
    httpx.AsyncBaseTransport,
    Depends(ollama.get_transport),
]


@router.get(
    "/health",
    summary="Check Ollama and model availability",
)
async def ai_health(
    settings: Settings,
    transport: Transport,
) -> AIHealth:
    """Verify that Ollama and its configured model are available."""

    await ollama.check_model(
        settings,
        transport,
    )

    return AIHealth(
        model=settings.LLM_MODEL,
    )


@router.post(
    "/generate",
    summary="Generate an AI explanation of email evidence",
)
async def explain_evidence(
    body: GenerateRequest,
    settings: Settings,
    transport: Transport,
) -> GenerateResponse:
    """Explain synthetic email evidence using Ollama."""

    answer = await ollama.generate(
        body.evidence,
        settings,
        transport,
    )

    return GenerateResponse(
        model=settings.LLM_MODEL,
        answer=answer,
    )
