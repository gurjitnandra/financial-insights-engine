from decimal import Decimal

from insights.services.ai_summary import OpenAIService
from insights.services.compliance_filter import sanitize_output
from insights.services.financial_calculations import DebtProjection


def test_fallback_when_no_api_key(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    svc = OpenAIService(api_key=None)

    projection = DebtProjection(
        monthly_payment=Decimal("100.00"),
        total_interest=Decimal("10.00"),
        months_saved=2,
        interest_saved=Decimal("5.00"),
    )

    text = svc.generate_summary(projection)
    assert "general" in text.lower() or "educational" in text.lower()


def test_fallback_on_exception(monkeypatch) -> None:
    svc = OpenAIService(api_key="test")

    def boom(_: str) -> str:
        raise RuntimeError("provider down")

    monkeypatch.setattr(svc, "_call_openai", boom)

    projection = DebtProjection(
        monthly_payment=Decimal("100.00"),
        total_interest=Decimal("10.00"),
        months_saved=2,
        interest_saved=Decimal("5.00"),
    )

    text = svc.generate_summary(projection)
    assert "not financial advice" in text.lower()


def test_compliance_filter_removes_forbidden_terms() -> None:
    raw = "Consider TD and XIU for next steps."
    cleaned = sanitize_output(raw)
    assert "TD" not in cleaned
    assert "XIU" not in cleaned
