"""Tests for local embedding generation."""

import httpx
import pytest

from ai.rag.embeddings import (
    EmbeddingError,
    EmbeddingSettings,
    embed_texts,
    validate_vector,
)


def settings():
    return EmbeddingSettings(
        _env_file=None,
        OLLAMA_BASE_URL="http://test.invalid",
        EMBEDDING_MODEL="all-minilm:22m",
        EMBEDDING_DIMENSION=384,
    )


def test_valid_embedding():
    vector = validate_vector(
        [0.1] * 384,
        384,
    )

    assert len(vector) == 384


def test_vector_dimension_mismatch():
    with pytest.raises(EmbeddingError):
        validate_vector([0.1] * 100, 384)


def test_zero_vector():
    with pytest.raises(EmbeddingError):
        validate_vector([0.0] * 384, 384)


def test_invalid_vector():
    with pytest.raises(EmbeddingError):
        validate_vector("invalid", 384)


@pytest.mark.parametrize(
    "value",
    [float("nan"), float("inf"), True],
)
def test_invalid_vector_values(value):
    with pytest.raises(EmbeddingError):
        validate_vector([value] * 384, 384)


def test_empty_inputs():
    with pytest.raises(ValueError):
        embed_texts([])


def test_blank_input():
    with pytest.raises(ValueError):
        embed_texts(["   "])


def test_embedding_generation():
    def handler(request):
        assert request.url.path == "/api/embed"

        return httpx.Response(
            200,
            json={
                "embeddings": [
                    [0.1] * 384,
                    [0.2] * 384,
                ],
            },
        )

    result = embed_texts(
        ["First", "Second"],
        settings=settings(),
        transport=httpx.MockTransport(handler),
    )

    assert len(result) == 2
    assert len(result[0]) == 384


def test_embedding_count_mismatch():
    def handler(request):
        return httpx.Response(
            200,
            json={"embeddings": []},
        )

    with pytest.raises(EmbeddingError):
        embed_texts(
            ["Test"],
            settings=settings(),
            transport=httpx.MockTransport(handler),
        )


def test_embedding_timeout():
    def handler(request):
        raise httpx.ReadTimeout("timeout")

    with pytest.raises(EmbeddingError):
        embed_texts(
            ["Test"],
            settings=settings(),
            transport=httpx.MockTransport(handler),
        )


def test_embedding_service_offline():
    def handler(request):
        raise httpx.ConnectError("offline")

    with pytest.raises(EmbeddingError):
        embed_texts(
            ["Test"],
            settings=settings(),
            transport=httpx.MockTransport(handler),
        )
