"""Authenticated RAG knowledge assistant endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ai.rag.assistant import answer_question
from backend.app.core.dependencies import get_current_user
from backend.app.database.session import get_db
from backend.app.schemas.rag import RAGRequest, RAGResponse

router = APIRouter(
    prefix="/rag",
    tags=["RAG Assistant"],
    dependencies=[Depends(get_current_user)],
)

Database = Annotated[
    Session,
    Depends(get_db),
]


@router.post(
    "/ask",
    response_model=RAGResponse,
    summary="Ask the PhishGuard SOC knowledge assistant",
)
def ask_question(
    body: RAGRequest,
    db: Database,
) -> RAGResponse:
    """Answer an analyst question with verified citations."""

    return answer_question(
        db=db,
        question=body.question,
    )
