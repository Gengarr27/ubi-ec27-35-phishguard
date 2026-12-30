"""Retrieve relevant SOC knowledge using cosine similarity."""

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from ai.rag.embeddings import (
    embed_query,
    get_embedding_settings,
)
from backend.app.database.session import get_session_factory
from backend.app.models import KnowledgeChunk


@dataclass(frozen=True)
class RetrievedChunk:
    """Represent a retrieved knowledge section."""

    chunk_id: str
    document_name: str
    section_title: str
    content: str
    similarity: float


def retrieve(
    db: Session,
    question: str,
    top_k: int = 3,
) -> list[RetrievedChunk]:
    """Retrieve the most relevant knowledge sections."""

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    if not 1 <= top_k <= 10:
        raise ValueError("Top K must be between 1 and 10.")

    vector = embed_query(question)

    settings = get_embedding_settings()

    distance = KnowledgeChunk.embedding.cosine_distance(vector)

    statement = (
        select(
            KnowledgeChunk,
            distance.label("distance"),
        )
        .where(KnowledgeChunk.embedding_model == settings.EMBEDDING_MODEL)
        .order_by(
            distance,
            KnowledgeChunk.chunk_id,
        )
        .limit(top_k)
    )

    rows = db.execute(statement).all()

    return [
        RetrievedChunk(
            chunk_id=row.chunk_id,
            document_name=row.document_name,
            section_title=row.section_title,
            content=row.content,
            similarity=round(
                1.0 - float(score),
                6,
            ),
        )
        for row, score in rows
    ]


def main() -> None:
    """Demonstrate database-backed retrieval."""

    questions = [
        "Who can approve containment actions?",
        "What should I do with a malicious attachment?",
        "How quickly should critical reports be reviewed?",
        "What is the procedure for suspicious URLs?",
        "What should an employee notification contain?",
    ]

    factory = get_session_factory()

    with factory() as db:
        for question in questions:
            print("=" * 60)
            print(f"Question: {question}")

            results = retrieve(
                db,
                question,
            )

            for item in results:
                print(f"{item.chunk_id} | {item.similarity:.4f} | {item.section_title}")


if __name__ == "__main__":
    main()
