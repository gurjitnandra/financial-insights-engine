from decimal import Decimal

import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_debt_projection_success(client, monkeypatch) -> None:
    url = reverse("debt-projection")

    from insights.services.ai_summary import OpenAIService

    monkeypatch.setattr(OpenAIService, "generate_summary", lambda *_: "Safe summary with disclaimer.")

    payload = {
        "principal": "25000.00",
        "interest_rate": "0.075",
        "term_years": 5,
        "extra_payment": "200.00",
    }

    resp = client.post(url, data=payload, content_type="application/json")
    assert resp.status_code == 200

    data = resp.json()
    assert set(data.keys()) == {
        "monthly_payment",
        "total_interest",
        "accelerated_months_saved",
        "interest_saved",
        "ai_summary",
        "next_route",
    }
    assert Decimal(data["monthly_payment"]) > Decimal("0")


@pytest.mark.django_db
def test_debt_projection_validation_error(client) -> None:
    url = reverse("debt-projection")
    payload = {
        "principal": "0",
        "interest_rate": "0.075",
        "term_years": 5,
        "extra_payment": "200.00",
    }

    resp = client.post(url, data=payload, content_type="application/json")
    assert resp.status_code == 400
