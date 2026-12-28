"""Synthetic email ingestion and processing service."""

from datetime import date, datetime

import pandas as pd
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.models import (
    AuditLog,
    DomainAge,
    Indicator,
    Intel,
    ReportedEmail,
    Verdict,
)
from backend.app.schemas.ingestion import (
    EmailIngestionRequest,
    EmailIngestionResponse,
)
from pipelines.gold.verdicts import score_email
from pipelines.quality.checks import evaluate
from pipelines.silver.email_parser import parse_email
from pipelines.silver.enrich_indicators import enrich
from pipelines.silver.silver_pipeline import extract_indicators


def serialise_reference(row, fields: tuple[str, ...]) -> dict:
    """Convert database reference values to pipeline format."""

    result = {}

    for field in fields:
        value = getattr(row, field)

        if isinstance(value, (date, datetime)):
            value = value.isoformat()

        result[field] = value

    return result


def ingest_email(
    db: Session,
    payload: EmailIngestionRequest,
    user_id: int,
    request_id: str,
) -> EmailIngestionResponse:
    """Parse, validate, enrich and store a synthetic email."""

    raw = payload.model_dump(
        mode="json",
        by_alias=True,
    )

    existing = db.scalar(
        select(ReportedEmail.id).where(ReportedEmail.message_id == payload.message_id)
    )

    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This email report already exists.",
        )

    try:
        parsed = parse_email(raw)

        indicator_frame = extract_indicators(pd.DataFrame([parsed]))

        if isinstance(indicator_frame, pd.DataFrame):
            indicators = indicator_frame.to_dict(orient="records")
        else:
            indicators = list(indicator_frame)

        quality_results = evaluate(
            [raw],
            [parsed],
            indicators,
        )

        failed_checks = [
            check["check_id"] for check in quality_results if check["status"] != "PASS"
        ]

        if failed_checks:
            raise HTTPException(
                status_code=422,
                detail=(
                    "Email failed data quality checks: " + ", ".join(failed_checks)
                ),
            )

        if not indicators:
            raise HTTPException(
                status_code=422,
                detail="No valid indicators were extracted.",
            )

        if any(
            len(row["indicator_value"].encode("utf-8")) > 2000 for row in indicators
        ):
            raise HTTPException(
                status_code=422,
                detail="An extracted indicator is too long.",
            )

        intel_rows = db.scalars(select(Intel)).all()

        domain_rows = db.scalars(select(DomainAge)).all()

        intel_data = [
            serialise_reference(
                row,
                (
                    "indicator_type",
                    "indicator_value",
                    "is_blocklisted",
                    "threat_category",
                    "severity",
                    "reputation_score",
                    "source",
                ),
            )
            for row in intel_rows
        ]

        age_data = [
            serialise_reference(
                row,
                (
                    "domain",
                    "registration_date",
                    "reference_date",
                    "domain_age_days",
                    "is_new_domain",
                    "source",
                ),
            )
            for row in domain_rows
        ]

        intel_lookup = {
            (row.indicator_type, row.indicator_value): row.id for row in intel_rows
        }

        domain_lookup = {row.domain: row.id for row in domain_rows}

        enriched = enrich(
            indicators,
            [parsed],
            intel_data,
            age_data,
        )

        if isinstance(enriched, pd.DataFrame):
            enriched = enriched.to_dict(orient="records")
        else:
            enriched = list(enriched)

        if len(enriched) != len(indicators):
            raise HTTPException(
                status_code=422,
                detail="Indicator enrichment count mismatch.",
            )

        verdict_data = score_email(
            parsed,
            enriched,
        )

        report = ReportedEmail(
            message_id=parsed["message_id"],
            sender=parsed["sender"],
            sender_domain=parsed["sender_domain"],
            reply_to=parsed.get("reply_to"),
            reply_to_domain=parsed.get("reply_to_domain"),
            subject=parsed["subject"],
            body=raw["body"],
            reported_by=parsed["reported_by"],
            reported_at=payload.reported_at,
            received_hosts=parsed["received_hosts"],
            urls=parsed["urls"],
            url_domains=parsed["url_domains"],
            attachment_hashes=parsed["attachment_hashes"],
            url_count=parsed["url_count"],
            attachment_count=parsed["attachment_count"],
            has_url=parsed["has_url"],
            has_attachment=parsed["has_attachment"],
            domain_mismatch=parsed["domain_mismatch"],
            status="new",
            raw_email=raw,
        )

        db.add(report)
        db.flush()

        for item in enriched:
            indicator_type = item["indicator_type"]
            indicator_value = item["indicator_value"]

            indicator = Indicator(
                report_id=report.id,
                intel_id=intel_lookup.get((indicator_type, indicator_value)),
                domain_age_id=(
                    domain_lookup.get(indicator_value)
                    if indicator_type == "domain"
                    else None
                ),
                indicator_type=indicator_type,
                indicator_value=indicator_value,
                source=item["source"],
                is_blocklisted=item["is_blocklisted"],
                threat_category=item.get("threat_category"),
                severity=item.get("severity"),
                reputation_score=item.get("reputation_score"),
                intel_source=item.get("intel_source"),
                domain_age_days=item.get("domain_age_days"),
                is_new_domain=item.get("is_new_domain"),
            )

            db.add(indicator)

        verdict = Verdict(
            report_id=report.id,
            risk_score=verdict_data["risk_score"],
            verdict=verdict_data["verdict"],
            severity=verdict_data["severity"],
            blocklisted_types=verdict_data["blocklisted_types"],
            youngest_domain_days=verdict_data.get("youngest_domain_days"),
            promotional_subject=verdict_data["promotional_subject"],
            points=verdict_data["points"],
        )

        db.add(verdict)

        audit = AuditLog(
            user_id=user_id,
            event_type="REPORT_INGESTED",
            entity_type="reported_email",
            entity_id=str(report.id),
            request_id=request_id,
            details={
                "message_id": report.message_id,
                "verdict": verdict_data["verdict"],
                "risk_score": verdict_data["risk_score"],
                "indicator_count": len(enriched),
            },
        )

        db.add(audit)
        db.flush()

        result = EmailIngestionResponse(
            report_id=report.id,
            message_id=report.message_id,
            verdict=verdict_data["verdict"],
            risk_score=verdict_data["risk_score"],
            severity=verdict_data["severity"],
            indicator_count=len(enriched),
            status=report.status,
            message="Email ingested successfully.",
        )

        db.commit()

        return result

    except IntegrityError as exc:
        db.rollback()

        diagnostic = getattr(exc.orig, "diag", None)

        if (
            getattr(diagnostic, "constraint_name", None)
            == "uq_reported_emails_message_id"
        ):
            raise HTTPException(
                status_code=409,
                detail="This email report already exists.",
            ) from exc

        raise

    except ValueError as exc:
        db.rollback()

        raise HTTPException(
            status_code=422,
            detail="Invalid synthetic email data.",
        ) from exc

    except Exception:
        db.rollback()
        raise
