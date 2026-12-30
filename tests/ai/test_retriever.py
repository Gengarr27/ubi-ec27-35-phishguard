"""Tests for semantic knowledge retrieval."""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from ai.rag.retriever import retrieve


def test_empty_question():
    with pytest.raises(ValueError):
        retrieve(MagicMock(), "   ")


@pytest.mark.parametrize("top_k", [0, -1, 11])
def test_invalid_top_k(top_k):
    with pytest.raises(ValueError):
        retrieve(
            MagicMock(),
            "Who approves actions?",
            top_k=top_k,
        )


def test_retrieval_result(monkeypatch):
    monkeypatch.setattr(
        "ai.rag.retriever.embed_query",
        lambda question: [0.1] * 384,
    )

    db = MagicMock()

    row = SimpleNamespace(
        chunk_id="PB-08",
        document_name="phishing_playbook.md",
        section_title="Human Approval",
        content="Only SOC leads may approve actions.",
    )

    db.execute.return_value.all.return_value = [
        (row, 0.2),
    ]

    results = retrieve(
        db,
        "Who approves actions?",
    )

    assert len(results) == 1
    assert results[0].chunk_id == "PB-08"
    assert results[0].similarity == pytest.approx(0.8)


def test_empty_retrieval(monkeypatch):
    monkeypatch.setattr(
        "ai.rag.retriever.embed_query",
        lambda question: [0.1] * 384,
    )

    db = MagicMock()

    db.execute.return_value.all.return_value = []

    assert retrieve(db, "Unknown question") == []
