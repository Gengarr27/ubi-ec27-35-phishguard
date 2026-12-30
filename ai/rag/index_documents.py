"""Index PhishGuard knowledge documents into PostgreSQL."""

from sqlalchemy import select

from ai.rag.document_loader import load_knowledge
from ai.rag.embeddings import (
    embed_texts,
    get_embedding_settings,
)
from backend.app.database.session import get_session_factory
from backend.app.models import KnowledgeChunk


def index_documents() -> dict[str, int]:
    """Create or update knowledge embeddings."""

    chunks = load_knowledge()

    settings = get_embedding_settings()

    if settings.EMBEDDING_DIMENSION != 384:
        raise ValueError("Database requires 384-dimensional embeddings.")

    factory = get_session_factory()

    with factory() as db, db.begin():
        existing = {
            row.chunk_id: row for row in db.scalars(select(KnowledgeChunk)).all()
        }

        changed = [
            chunk
            for chunk in chunks
            if (
                chunk.chunk_id not in existing
                or existing[chunk.chunk_id].content_hash != chunk.content_hash
                or existing[chunk.chunk_id].embedding_model != settings.EMBEDDING_MODEL
                or existing[chunk.chunk_id].document_name != chunk.document_name
            )
        ]

        vectors = []

        if changed:
            vectors = embed_texts(
                [chunk.embedding_text for chunk in changed],
                settings=settings,
            )

        inserted = 0
        updated = 0

        for chunk, vector in zip(
            changed,
            vectors,
            strict=True,
        ):
            row = existing.get(chunk.chunk_id)

            if row is None:
                row = KnowledgeChunk(
                    chunk_id=chunk.chunk_id,
                )

                db.add(row)
                inserted += 1

            else:
                updated += 1

            row.document_name = chunk.document_name
            row.document_title = chunk.document_title
            row.section_title = chunk.section_title
            row.content = chunk.content
            row.content_hash = chunk.content_hash
            row.embedding_model = settings.EMBEDDING_MODEL
            row.embedding = vector

        active_ids = {chunk.chunk_id for chunk in chunks}

        removed = 0

        for chunk_id, row in existing.items():
            if chunk_id not in active_ids:
                db.delete(row)
                removed += 1

        db.flush()

        return {
            "total": len(chunks),
            "inserted": inserted,
            "updated": updated,
            "unchanged": len(chunks) - len(changed),
            "removed": removed,
        }


def main() -> None:
    """Execute document indexing."""

    print("=" * 60)
    print("PHISHGUARD KNOWLEDGE INDEXING")
    print("=" * 60)

    result = index_documents()

    for key, value in result.items():
        print(f"{key}: {value}")

    print("-" * 60)
    print("Indexing completed successfully.")


if __name__ == "__main__":
    main()
