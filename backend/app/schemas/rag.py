"""Request and response schemas for the RAG assistant."""

from pydantic import BaseModel, ConfigDict, Field


class RAGRequest(BaseModel):
    """Analyst knowledge base question."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    question: str = Field(
        min_length=3,
        max_length=500,
    )


class SourceCitation(BaseModel):
    """Verified knowledge source."""

    chunk_id: str
    document_name: str
    section_title: str
    similarity: float
    excerpt: str


class RAGResponse(BaseModel):
    """Grounded RAG assistant response."""

    question: str
    answer: str
    refused: bool
    model: str
    citations: list[SourceCitation]
