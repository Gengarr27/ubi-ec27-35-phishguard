"""Tests for knowledge document processing."""

import pytest

from ai.rag.document_loader import (
    load_document,
    load_knowledge,
)


def test_document_count():
    chunks = load_knowledge()

    documents = {chunk.document_name for chunk in chunks}

    assert len(documents) == 3


def test_chunk_count():
    assert len(load_knowledge()) == 24


def test_unique_chunk_ids():
    chunks = load_knowledge()

    ids = [chunk.chunk_id for chunk in chunks]

    assert len(ids) == len(set(ids))


def test_content_hashes():
    for chunk in load_knowledge():
        assert len(chunk.content_hash) == 64


def test_nonempty_content():
    for chunk in load_knowledge():
        assert chunk.content.strip()
        assert chunk.section_title.strip()
        assert chunk.document_title.strip()


def test_reproducibility():
    assert load_knowledge() == load_knowledge()


def test_missing_document(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_document(tmp_path / "missing.md")


def test_empty_document(tmp_path):
    path = tmp_path / "empty.md"

    path.write_text("", encoding="utf-8")

    with pytest.raises(ValueError):
        load_document(path)


def test_missing_title(tmp_path):
    path = tmp_path / "invalid.md"

    path.write_text(
        "Invalid document",
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        load_document(path)


def test_duplicate_sections(tmp_path):
    path = tmp_path / "duplicate.md"

    path.write_text(
        "# Test\n\n"
        "## PB-01 First\n\n"
        "First section.\n\n"
        "## PB-01 Second\n\n"
        "Second section.",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Duplicate"):
        load_knowledge(tmp_path)
