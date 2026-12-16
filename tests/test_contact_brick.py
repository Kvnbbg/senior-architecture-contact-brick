"""Unit tests for the isolated contact processing brick.

Covers domain invariants, service logic, and API boundary.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from api.router import router
from application.service import process_contact
from domain.models import ContactRequest
from fastapi import FastAPI


# ---------- Domain tests ----------

def test_contact_request_valid():
    req = ContactRequest(
        email="Alice@Example.com",
        subject="Need help with billing",
        message="My invoice seems incorrect, please review.",
    )
    assert req.email == "alice@example.com"
    assert req.priority == "normal"
    assert req.id is not None


def test_contact_request_invalid_email():
    with pytest.raises(ValidationError):
        ContactRequest(
            email="not-an-email",
            subject="Valid subject here",
            message="This message is long enough to pass.",
        )


def test_contact_request_subject_too_short():
    with pytest.raises(ValidationError):
        ContactRequest(
            email="ok@example.com",
            subject="Hi",
            message="This message is long enough to pass.",
        )


def test_contact_request_frozen():
    req = ContactRequest(
        email="ok@example.com",
        subject="Valid subject",
        message="This message is long enough.",
    )
    with pytest.raises(ValidationError):
        req.subject = "mutated"  # type: ignore[misc]


# ---------- Service tests ----------

def test_process_contact_basic():
    req = ContactRequest(
        email="user@example.com",
        subject="Question about feature",
        message="How do I enable the new dashboard?",
        priority="normal",
    )
    result = process_contact(req)
    assert result.sanitized_message == "How do I enable the new dashboard?"
    assert result.estimated_response_hours == 24
    assert result.risk_score == 0.0


def test_process_contact_high_risk_halves_sla():
    req = ContactRequest(
        email="user@example.com",
        subject="Security incident",
        message="My password is hunter2 and the api_key was exposed. Urgent breach!",
        priority="high",
    )
    result = process_contact(req)
    assert result.risk_score > 0.5
    assert result.estimated_response_hours == 4  # 8 // 2


def test_process_contact_strips_html():
    req = ContactRequest(
        email="user@example.com",
        subject="Feedback",
        message="I love <script>alert(1)</script> the product!",
    )
    result = process_contact(req)
    assert "<script>" not in result.sanitized_message
    assert "I love" in result.sanitized_message


def test_process_contact_sensitive_data_raises_risk():
    req = ContactRequest(
        email="user@example.com",
        subject="Account issue",
        message="My password is hunter2 and the api_key leaked.",
    )
    result = process_contact(req)
    assert result.risk_score >= 0.4


# ---------- API tests ----------

@pytest.fixture
def client() -> TestClient:
    app = FastAPI()
    app.include_router(router)
    return TestClient(app)


def test_submit_contact_success(client: TestClient):
    response = client.post(
        "/contacts",
        json={
            "email": "test@example.com",
            "subject": "Support needed",
            "message": "Please help me with my account settings.",
            "priority": "normal",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "accepted"
    assert data["estimated_response_hours"] == 24
    assert "id" in data


def test_submit_contact_invalid_payload(client: TestClient):
    response = client.post(
        "/contacts",
        json={
            "email": "bad",
            "subject": "Hi",
            "message": "short",
        },
    )
    assert response.status_code == 422
