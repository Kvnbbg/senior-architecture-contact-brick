"""Minimal FastAPI router exposing the isolated brick.

In a real system this would be mounted under /api/v1.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import ValidationError

from api.schemas import ContactRequestIn, ContactResponseOut
from application.service import process_contact
from domain.models import ContactRequest

router = APIRouter(prefix="/contacts", tags=["contacts"])


@router.post("", response_model=ContactResponseOut, status_code=201)
def submit_contact(payload: ContactRequestIn) -> ContactResponseOut:
    try:
        domain_request = ContactRequest(
            email=payload.email,
            subject=payload.subject,
            message=payload.message,
            priority=payload.priority,
        )
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.errors()) from exc

    processed = process_contact(domain_request)

    return ContactResponseOut(
        id=processed.original.id,
        estimated_response_hours=processed.estimated_response_hours,
        risk_score=processed.risk_score,
        received_at=processed.original.created_at,
    )
