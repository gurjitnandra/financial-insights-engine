from decimal import Decimal

import pytest

from insights.services.financial_calculations import (
    amortization_schedule,
    build_debt_projection,
    monthly_payment,
    total_interest,
)


def test_monthly_payment_known_case() -> None:
    principal = Decimal("25000")
    annual = Decimal("0.075")
    rate = annual / Decimal("12")
    payment = monthly_payment(principal, rate, 60)
    assert payment == Decimal("500.95")


def test_zero_interest() -> None:
    principal = Decimal("1200")
    annual = Decimal("0")
    rate = annual / Decimal("12")
    payment = monthly_payment(principal, rate, 12)
    assert payment == Decimal("100.00")


def test_schedule_interest_monotonic_decrease() -> None:
    schedule = amortization_schedule(
        principal=Decimal("10000"),
        annual_interest_rate=Decimal("0.12"),
        term_years=2,
        extra_payment=Decimal("0.00"),
    )
    assert len(schedule) == 24
    assert schedule[0].interest_paid > schedule[-1].interest_paid


def test_extra_payment_reduces_interest_and_term() -> None:
    projection = build_debt_projection(
        principal=Decimal("25000"),
        annual_interest_rate=Decimal("0.075"),
        term_years=5,
        extra_payment=Decimal("200.00"),
    )
    assert projection.months_saved > 0
    assert projection.interest_saved > Decimal("0.00")


def test_zero_extra_payment_saves_nothing() -> None:
    projection = build_debt_projection(
        principal=Decimal("25000"),
        annual_interest_rate=Decimal("0.075"),
        term_years=5,
        extra_payment=Decimal("0.00"),
    )
    assert projection.months_saved == 0
    assert projection.interest_saved == Decimal("0.00")


@pytest.mark.parametrize(
    "principal,annual",
    [
        (Decimal("10.00"), Decimal("0.15")),
        (Decimal("500.00"), Decimal("0.40")),
    ],
)
def test_edge_cases_do_not_crash(principal: Decimal, annual: Decimal) -> None:
    projection = build_debt_projection(
        principal=principal,
        annual_interest_rate=annual,
        term_years=1,
        extra_payment=Decimal("0.00"),
    )
    assert projection.total_interest >= Decimal("0.00")
