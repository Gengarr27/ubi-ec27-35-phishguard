"""Authenticated synthetic email ingestion endpoint."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from backend.app.core.dependencies import get_current_user
from backend.app.database.session import get_db
from backend.app.models.user import User
from backend.app.schemas.ingestion import (
    EmailIngestionRequest,
    EmailIngestionResponse,
)
from backend.app.schemas.soc import APIError
from backend.app.services.ingestion_service import ingest_email

router = APIRouter(
    prefix="/reports",
    tags=["Email Ingestion"],
)


@router.post(
    "/ingest",
    response_model=EmailIngestionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Ingest and analyse a synthetic reported email",
    responses={
        401: {"model": APIError},
        409: {"model": APIError},
        422: {"model": APIError},
    },
)
def ingest_report(
    payload: EmailIngestionRequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
):
    """Validate and ingest a synthetic email report."""

    return ingest_email(
        db=db,
        payload=payload,
        user_id=current_user.id,
        request_id=request.state.request_id,
    )
