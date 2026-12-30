"""PhishGuard AI request and response models."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class GenerateRequest(BaseModel):
    """Evidence submitted for AI analysis."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    evidence: str = Field(
        min_length=1,
        max_length=2000,
    )


class GenerateResponse(BaseModel):
    """Generated AI explanation."""

    model: str
    answer: str


class AIHealth(BaseModel):
    """Ollama availability information."""

    status: Literal["ready"] = "ready"
    model: str
