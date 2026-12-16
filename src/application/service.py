"""Application service – pure business logic.

Depends only on domain models. No I/O, no framework.
"""

from __future__ import annotations

import re
from typing import Final

from domain.models import ContactRequest, ProcessedContact


_URGENT_KEYWORDS: Final[set[str]] = {
    "urgent",
    "asap",
    "critical",
    "down",
    "broken",
    "security",
    "breach",
}

_RISK_PATTERNS: Final[list[re.Pattern[str]]] = [
    re.compile(r"\b(password|secret|token|api[_-]?key)\b", re.I),
    re.compile(r"\b(ssn|credit.?card|iban)\b", re.I),
]


def process_contact(request: ContactRequest) -> ProcessedContact:
    """Apply domain rules: sanitize, score risk, estimate SLA."""

    # Sanitize message – remove potential injection-like sequences
    sanitized = re.sub(r"<[^>]+>", "", request.message)
    sanitized = re.sub(r"\s+", " ", sanitized).strip()

    # Risk score based on sensitive content
    risk = 0.0
    for pattern in _RISK_PATTERNS:
        if pattern.search(sanitized):
            risk = min(1.0, risk + 0.4)
    if any(kw in sanitized.lower() for kw in _URGENT_KEYWORDS):
        risk = min(1.0, risk + 0.2)

    # Estimated response hours by priority + risk
    base_hours = {"low": 48, "normal": 24, "high": 8, "urgent": 2}[request.priority]
    if risk > 0.5:
        base_hours = max(1, base_hours // 2)

    return ProcessedContact(
        original=request,
        sanitized_message=sanitized,
        estimated_response_hours=base_hours,
        risk_score=round(risk, 2),
    )
