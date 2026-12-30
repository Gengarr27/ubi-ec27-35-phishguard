"""Database model for PhishGuard RAG knowledge chunks."""

from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.database.base import Base


class KnowledgeChunk(Base):
    """Store knowledge sections and semantic embeddings."""

    __tablename__ = "knowledge_chunks"

    chunk_id: Mapped[str] = mapped_column(
        String(50),
        primary_key=True,
    )

    document_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
    )

    document_title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    section_title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    content_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )

    embedding_model: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    embedding: Mapped[list[float]] = mapped_column(
        Vector(384),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
