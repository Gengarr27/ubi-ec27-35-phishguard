"""Create knowledge chunks for vector retrieval."""

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector

revision = "7bc31a92ef04"
down_revision = "4ed127ba6db7"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create the RAG knowledge table."""

    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    op.create_table(
        "knowledge_chunks",
        sa.Column(
            "chunk_id",
            sa.String(length=50),
            nullable=False,
        ),
        sa.Column(
            "document_name",
            sa.String(length=255),
            nullable=False,
        ),
        sa.Column(
            "document_title",
            sa.String(length=255),
            nullable=False,
        ),
        sa.Column(
            "section_title",
            sa.String(length=255),
            nullable=False,
        ),
        sa.Column(
            "content",
            sa.Text(),
            nullable=False,
        ),
        sa.Column(
            "content_hash",
            sa.String(length=64),
            nullable=False,
        ),
        sa.Column(
            "embedding_model",
            sa.String(length=100),
            nullable=False,
        ),
        sa.Column(
            "embedding",
            Vector(384),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint(
            "chunk_id",
            name="pk_knowledge_chunks",
        ),
    )

    op.create_index(
        "ix_knowledge_chunks_document_name",
        "knowledge_chunks",
        ["document_name"],
        unique=False,
    )


def downgrade() -> None:
    """Remove the RAG knowledge table."""

    op.drop_index(
        "ix_knowledge_chunks_document_name",
        table_name="knowledge_chunks",
    )

    op.drop_table("knowledge_chunks")