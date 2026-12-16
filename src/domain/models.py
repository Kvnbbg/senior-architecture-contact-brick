"""Domain models – sealed, immutable, strict business entities.

These models represent the core domain and are never exposed directly
to external layers. All invariants are enforced here.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ContactRequest(BaseModel):
    """Immutable domain entity for a contact / support request."""

    model_config = ConfigDict(
        frozen=True,
        strict=True,
        extra="forbid",
        str_strip_whitespace=True,
    )

    id: UUID = Field(default_factory=uuid4)
    email: str
    subject: str = Field(min_length=5, max_length=200)
    message: str = Field(min_length=10, max_length=5000)
    priority: Literal["low", "normal", "high", "urgent"] = "normal"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        # Minimal but strict local validation – production would use email-validator
        if "@" not in v or v.count("@") != 1:
            raise ValueError("Invalid email format")
        local, domain = v.split("@")
        if not local or not domain or "." not in domain:
            raise ValueError("Invalid email format")
        return v.lower()

    @field_validator("subject", "message")
    @classmethod
    def no_control_chars(cls, v: str) -> str:
        if any(ord(c) < 32 and c not in "\n\t" for c in v):
            raise ValueError("Control characters are not allowed")
        return v


class ProcessedContact(BaseModel):
    """Result of domain processing – still sealed."""

    model_config = ConfigDict(frozen=True, strict=True, extra="forbid")

    original: ContactRequest
    sanitized_message: str
    estimated_response_hours: int
    risk_score: float = Field(ge=0.0, le=1.0)
