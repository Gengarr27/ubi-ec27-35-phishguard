"""Tests for grounded SOC assistant responses."""

from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from ai.rag.assistant import (
    REFUSAL_MESSAGE,
    answer_question,
    build_evidence,
)
from ai.rag.embeddings import EmbeddingError
from ai.rag.retriever import RetrievedChunk
from backend.app.core.dependencies import get_current_user
from backend.app.database.session import get_db
from backend.app.main import app


@pytest.fixture
def chunk():
    return RetrievedChunk(
        chunk_id="PB-08",
        document_name="phishing_playbook.md",
        section_title="Human Approval",
        content=(
            "Only SOC leads may approve containment actions. "
            "Analysts cannot approve actions."
        ),
        similarity=0.80,
    )


def test_evidence_generation(chunk):
    evidence = build_evidence([chunk])

    assert len(evidence) == 2
    assert evidence[1][0].chunk_id == "PB-08"


def test_grounded_answer(monkeypatch, chunk):
    monkeypatch.setattr(
        "ai.rag.assistant.retrieve",
        lambda *args, **kwargs: [chunk],
    )

    monkeypatch.setattr(
        "ai.rag.assistant.select_evidence",
        lambda *args: [1],
    )

    result = answer_question(
        MagicMock(),
        "Who approves actions?",
    )

    assert result.refused is False
    assert len(result.citations) == 1
    assert result.citations[0].chunk_id == "PB-08"
    assert "[PB-08]" in result.answer
    assert result.citations[0].excerpt in chunk.content


def test_no_evidence_refusal(monkeypatch):
    monkeypatch.setattr(
        "ai.rag.assistant.retrieve",
        lambda *args, **kwargs: [],
    )

    result = answer_question(
        MagicMock(),
        "What is the weather?",
    )

    assert result.refused is True
    assert result.answer == REFUSAL_MESSAGE
    assert result.citations == []


def test_low_similarity_refusal(monkeypatch):
    weak = RetrievedChunk(
        chunk_id="PB-01",
        document_name="phishing_playbook.md",
        section_title="Investigation",
        content="Review suspicious email.",
        similarity=0.01,
    )

    monkeypatch.setattr(
        "ai.rag.assistant.retrieve",
        lambda *args, **kwargs: [weak],
    )

    result = answer_question(
        MagicMock(),
        "What is the company budget?",
    )

    assert result.refused is True
    assert not result.citations


def test_model_refusal(monkeypatch, chunk):
    monkeypatch.setattr(
        "ai.rag.assistant.retrieve",
        lambda *args, **kwargs: [chunk],
    )

    monkeypatch.setattr(
        "ai.rag.assistant.select_evidence",
        lambda *args: [],
    )

    result = answer_question(
        MagicMock(),
        "Unsupported question",
    )

    assert result.refused is True
    assert result.citations == []


def test_embedding_failure(monkeypatch):
    def fail(*args, **kwargs):
        raise EmbeddingError("Unavailable")

    monkeypatch.setattr(
        "ai.rag.assistant.retrieve",
        fail,
    )

    with pytest.raises(HTTPException) as exc:
        answer_question(
            MagicMock(),
            "Who approves actions?",
        )

    assert exc.value.status_code == 503


def test_rag_requires_authentication():
    with TestClient(app) as client:
        response = client.post(
            "/rag/ask",
            json={"question": "Who approves actions?"},
        )

    assert response.status_code == 401


@pytest.mark.parametrize(
    "question",
    ["", "  ", "ab", "x" * 501],
)
def test_invalid_question(monkeypatch, question):
    monkeypatch.setitem(
        app.dependency_overrides,
        get_current_user,
        lambda: object(),
    )

    monkeypatch.setitem(
        app.dependency_overrides,
        get_db,
        lambda: MagicMock(),
    )

    with TestClient(app) as client:
        response = client.post(
            "/rag/ask",
            json={"question": question},
        )

    assert response.status_code == 422
