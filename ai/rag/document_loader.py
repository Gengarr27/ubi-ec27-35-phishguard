"""Load and chunk project-authored SOC knowledge documents."""

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

KNOWLEDGE_DIR = BASE_DIR / "ai" / "knowledge"

SECTION_PATTERN = re.compile(r"^##\s+([A-Z]{2}-\d{2})\s+(.+)$")


@dataclass(frozen=True)
class KnowledgeChunk:
    """Represent a traceable knowledge base section."""

    chunk_id: str
    document_name: str
    document_title: str
    section_title: str
    content: str
    content_hash: str

    @property
    def embedding_text(self) -> str:
        """Return the text used for embedding generation."""

        return f"{self.document_title}\n{self.section_title}\n{self.content}"


def create_chunk(
    file_path: Path,
    document_title: str,
    chunk_id: str,
    section_title: str,
    lines: list[str],
) -> KnowledgeChunk:
    """Build and validate a knowledge chunk."""

    content = "\n".join(lines).strip()

    if not content:
        raise ValueError(f"Section {chunk_id} has no content.")

    embedding_text = f"{document_title}\n{section_title}\n{content}"

    content_hash = hashlib.sha256(embedding_text.encode("utf-8")).hexdigest()

    return KnowledgeChunk(
        chunk_id=chunk_id,
        document_name=file_path.name,
        document_title=document_title,
        section_title=section_title,
        content=content,
        content_hash=content_hash,
    )


def load_document(
    file_path: Path,
) -> list[KnowledgeChunk]:
    """Read and split one Markdown document."""

    if not file_path.is_file():
        raise FileNotFoundError(f"Knowledge document not found: {file_path}")

    text = file_path.read_text(encoding="utf-8-sig").strip()

    if not text:
        raise ValueError(f"Empty knowledge document: {file_path.name}")

    lines = text.splitlines()

    if not lines[0].startswith("# "):
        raise ValueError(f"Missing document title: {file_path.name}")

    document_title = lines[0][2:].strip()

    if not document_title:
        raise ValueError("Document title cannot be empty.")

    chunks: list[KnowledgeChunk] = []

    chunk_id = ""
    section_title = ""
    section_lines: list[str] = []

    for line in lines[1:]:
        heading = SECTION_PATTERN.fullmatch(line.strip())

        if heading:
            if chunk_id:
                chunks.append(
                    create_chunk(
                        file_path,
                        document_title,
                        chunk_id,
                        section_title,
                        section_lines,
                    )
                )

            chunk_id = heading.group(1)
            section_title = heading.group(2).strip()
            section_lines = []

        elif line.strip().startswith("##"):
            raise ValueError(f"Invalid section heading: {line}")

        elif chunk_id:
            section_lines.append(line)

        elif line.strip():
            raise ValueError("Content found before the first section.")

    if chunk_id:
        chunks.append(
            create_chunk(
                file_path,
                document_title,
                chunk_id,
                section_title,
                section_lines,
            )
        )

    if not chunks:
        raise ValueError(f"No knowledge sections found: {file_path.name}")

    return chunks


def load_knowledge(
    directory: Path = KNOWLEDGE_DIR,
) -> list[KnowledgeChunk]:
    """Load all Markdown files and validate chunk IDs."""

    if not directory.is_dir():
        raise FileNotFoundError(f"Knowledge directory not found: {directory}")

    files = sorted(directory.glob("*.md"))

    if not files:
        raise ValueError("No knowledge documents found.")

    chunks: list[KnowledgeChunk] = []

    seen_ids: set[str] = set()

    for file_path in files:
        for chunk in load_document(file_path):
            if chunk.chunk_id in seen_ids:
                raise ValueError(f"Duplicate chunk ID: {chunk.chunk_id}")

            seen_ids.add(chunk.chunk_id)

            chunks.append(chunk)

    return chunks


def main() -> None:
    """Display knowledge base statistics."""

    chunks = load_knowledge()

    documents = {chunk.document_name for chunk in chunks}

    print("=" * 60)
    print("PHISHGUARD KNOWLEDGE BASE")
    print("=" * 60)

    print(f"Documents loaded: {len(documents)}")
    print(f"Total chunks: {len(chunks)}")

    print("-" * 60)

    for chunk in chunks:
        print(
            f"{chunk.chunk_id:<8} "
            f"{chunk.section_title:<35} "
            f"{len(chunk.content.split())} words"
        )

    print("-" * 60)
    print("Knowledge validation: PASS")


if __name__ == "__main__":
    main()
