"""API schemas – external contracts.

Strict, separate from domain models to prevent leakage.
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ContactRequestIn(BaseModel):
    """Incoming payload – validated at the boundary."""

    model_config = ConfigDict(strict=True, extra="forbid", str_strip_whitespace=True)

    email: str = Field(min_length=5, max_length=254)
    subject: str = Field(min_length=5, max_length=200)
    message: str = Field(min_length=10, max_length=5000)
    priority: Literal["low", "normal", "high", "urgent"] = "normal"


class ContactResponseOut(BaseModel):
    """Outgoing response – only what the client needs."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: UUID
    estimated_response_hours: int
    risk_score: float
    status: Literal["accepted"] = "accepted"
    received_at: datetime
