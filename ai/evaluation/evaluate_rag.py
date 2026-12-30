"""Evaluate PhishGuard RAG retrieval and grounded responses."""

import json
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

from ai.rag.assistant import (
    MIN_SIMILARITY,
    TOP_K,
    answer_question,
)
from ai.rag.retriever import retrieve
from backend.app.database.session import get_session_factory
from backend.app.services.ollama_service import get_ai_settings

BASE_DIR = Path(__file__).resolve().parents[2]

QUESTION_FILE = BASE_DIR / "ai" / "evaluation" / "questions.json"

OUTPUT_FILE = BASE_DIR / "data" / "evaluation" / "rag_metrics.json"


def percentage(value: int, total: int) -> float:
    """Calculate a percentage safely."""

    return round(value / total * 100, 2) if total else 0.0


def run() -> dict:
    """Execute the complete RAG evaluation dataset."""

    questions = json.loads(QUESTION_FILE.read_text(encoding="utf-8-sig"))

    if not questions:
        raise ValueError("Evaluation dataset is empty.")

    factory = get_session_factory()

    results = []

    retrieval_hits = 0
    correct_answers = 0
    correct_refusals = 0
    cited_answers = 0

    answerable_count = sum(item["answerable"] for item in questions)

    unsupported_count = len(questions) - answerable_count

    print("=" * 65)
    print("PHISHGUARD RAG EVALUATION")
    print("=" * 65)

    with factory() as db:
        for item in questions:
            question = item["question"]

            expected = set(item["expected_sources"])

            retrieved = retrieve(
                db,
                question,
                top_k=TOP_K,
            )

            retrieved_ids = [chunk.chunk_id for chunk in retrieved]

            start = perf_counter()

            response = answer_question(
                db,
                question,
            )

            elapsed = round(
                perf_counter() - start,
                3,
            )

            cited_ids = [citation.chunk_id for citation in response.citations]

            answer = response.answer.casefold()

            hit = bool(expected.intersection(retrieved_ids))

            citation_match = bool(expected.intersection(cited_ids))

            keyword_match = all(word.casefold() in answer for word in item["keywords"])

            if item["answerable"]:
                retrieval_hits += int(hit)

                correct = not response.refused and citation_match and keyword_match

                correct_answers += int(correct)

                if response.citations and not response.refused:
                    cited_answers += 1

            else:
                correct = response.refused and not response.citations

                correct_refusals += int(correct)

            results.append(
                {
                    "id": item["id"],
                    "question": question,
                    "answerable": item["answerable"],
                    "expected_sources": item["expected_sources"],
                    "retrieved_sources": retrieved_ids,
                    "retrieved_scores": [chunk.similarity for chunk in retrieved],
                    "cited_sources": cited_ids,
                    "answer": response.answer,
                    "refused": response.refused,
                    "retrieval_hit": hit,
                    "correct": correct,
                    "response_seconds": elapsed,
                }
            )

            outcome = "PASS" if correct else "REVIEW"

            print(f"{item['id']} | {outcome:<6} | {elapsed:.2f}s | {question}")

    average_time = sum(item["response_seconds"] for item in results) / len(results)

    metrics = {
        "evaluated_at": datetime.now(UTC).isoformat(),
        "model": get_ai_settings().LLM_MODEL,
        "top_k": TOP_K,
        "similarity_threshold": MIN_SIMILARITY,
        "total_questions": len(questions),
        "answerable_questions": answerable_count,
        "unsupported_questions": unsupported_count,
        "retrieval_hits": retrieval_hits,
        "retrieval_hit_rate_pct": percentage(
            retrieval_hits,
            answerable_count,
        ),
        "correct_answers": correct_answers,
        "answer_correctness_proxy_pct": percentage(
            correct_answers,
            answerable_count,
        ),
        "citation_coverage_pct": percentage(
            cited_answers,
            answerable_count,
        ),
        "correct_refusals": correct_refusals,
        "unsupported_refusal_pct": percentage(
            correct_refusals,
            unsupported_count,
        ),
        "average_response_seconds": round(
            average_time,
            3,
        ),
        "meets_refusal_target": (
            unsupported_count >= 3 and correct_refusals == unsupported_count
        ),
    }

    report = {
        "metrics": metrics,
        "results": results,
    }

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    OUTPUT_FILE.write_text(
        json.dumps(
            report,
            indent=4,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print("=" * 65)
    print("EVALUATION SUMMARY")
    print("=" * 65)

    print(json.dumps(metrics, indent=4))

    print(f"Saved: {OUTPUT_FILE}")

    return report


if __name__ == "__main__":
    run()
