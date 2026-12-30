"""Generate validated local embeddings using Ollama."""

import math
from functools import lru_cache

import httpx
from pydantic import AnyHttpUrl, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from ai.rag.document_loader import BASE_DIR, load_knowledge


class EmbeddingSettings(BaseSettings):
    """Embedding service configuration."""

    OLLAMA_BASE_URL: AnyHttpUrl = AnyHttpUrl("http://127.0.0.1:11434")

    EMBEDDING_MODEL: str = "all-minilm:22m"

    EMBEDDING_DIMENSION: int = Field(
        default=384,
        ge=1,
    )

    EMBEDDING_TIMEOUT_SECONDS: float = Field(
        default=90,
        ge=1,
        le=300,
    )

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
    )


class EmbeddingError(RuntimeError):
    """Raised when embedding generation fails."""


@lru_cache
def get_embedding_settings() -> EmbeddingSettings:
    """Return cached embedding settings."""

    return EmbeddingSettings()


def validate_vector(
    vector: object,
    dimension: int,
) -> list[float]:
    """Validate an embedding vector."""

    if not isinstance(vector, list):
        raise EmbeddingError("Embedding must be a list.")

    if len(vector) != dimension:
        raise EmbeddingError(
            f"Expected {dimension} dimensions, received {len(vector)}."
        )

    values: list[float] = []

    for value in vector:
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
        ):
            raise EmbeddingError("Invalid embedding value.")

        values.append(float(value))

    if not any(values):
        raise EmbeddingError("Embedding cannot be a zero vector.")

    return values


def embed_texts(
    texts: list[str],
    settings: EmbeddingSettings | None = None,
    transport: httpx.BaseTransport | None = None,
) -> list[list[float]]:
    """Generate embeddings for a batch of texts."""

    if not texts:
        raise ValueError("At least one input text is required.")

    if any(not isinstance(text, str) or not text.strip() for text in texts):
        raise ValueError("Embedding input cannot be blank.")

    config = settings or get_embedding_settings()

    payload = {
        "model": config.EMBEDDING_MODEL,
        "input": texts,
        "truncate": False,
    }

    try:
        with httpx.Client(
            base_url=str(config.OLLAMA_BASE_URL),
            timeout=httpx.Timeout(
                config.EMBEDDING_TIMEOUT_SECONDS,
                connect=5,
            ),
            transport=transport,
            trust_env=False,
        ) as client:
            response = client.post(
                "/api/embed",
                json=payload,
            )

            response.raise_for_status()

            data = response.json()

    except httpx.TimeoutException as exc:
        raise EmbeddingError("Embedding request timed out.") from exc

    except httpx.HTTPStatusError as exc:
        raise EmbeddingError(
            f"Embedding service returned HTTP {exc.response.status_code}."
        ) from exc

    except httpx.RequestError as exc:
        raise EmbeddingError("Embedding service unavailable.") from exc

    except ValueError as exc:
        raise EmbeddingError("Invalid embedding response.") from exc

    if not isinstance(data, dict):
        raise EmbeddingError("Invalid embedding response format.")

    vectors = data.get("embeddings")

    if not isinstance(vectors, list):
        raise EmbeddingError("Embeddings missing from response.")

    if len(vectors) != len(texts):
        raise EmbeddingError("Embedding count mismatch.")

    return [
        validate_vector(
            vector,
            config.EMBEDDING_DIMENSION,
        )
        for vector in vectors
    ]


def embed_query(query: str) -> list[float]:
    """Generate a single query embedding."""

    return embed_texts([query])[0]


def main() -> None:
    """Verify embedding generation and semantic retrieval."""

    chunks = load_knowledge()

    query = "Who is authorised to approve or reject a containment action?"

    texts = [chunk.embedding_text for chunk in chunks]

    vectors = embed_texts(texts + [query])

    document_vectors = vectors[:-1]

    query_vector = vectors[-1]

    print("=" * 60)
    print("PHISHGUARD EMBEDDING VALIDATION")
    print("=" * 60)

    print(f"Knowledge chunks: {len(chunks)}")
    print(f"Document embeddings: {len(document_vectors)}")
    print(f"Embedding dimensions: {len(query_vector)}")

    scores = []

    for chunk, vector in zip(
        chunks,
        document_vectors,
        strict=True,
    ):
        dot_product = sum(
            a * b
            for a, b in zip(
                vector,
                query_vector,
                strict=True,
            )
        )

        vector_norm = math.sqrt(sum(value * value for value in vector))

        query_norm = math.sqrt(sum(value * value for value in query_vector))

        similarity = dot_product / (vector_norm * query_norm)

        scores.append(
            (
                similarity,
                chunk.chunk_id,
                chunk.section_title,
            )
        )

    scores.sort(reverse=True)

    print("-" * 60)
    print(f"Question: {query}")
    print("Top three retrieved sections:")

    for score, chunk_id, title in scores[:3]:
        print(f"{chunk_id} | {score:.4f} | {title}")

    print("-" * 60)
    print("Embedding generation: PASS")


if __name__ == "__main__":
    main()
