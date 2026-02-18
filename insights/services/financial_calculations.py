from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, getcontext
from typing import Iterable, List

getcontext().prec = 28

_CENTS = Decimal("0.01")


@dataclass(frozen=True)
class ScheduleRow:
    month: int
    payment: Decimal
    principal_paid: Decimal
    interest_paid: Decimal
    remaining_principal: Decimal


@dataclass(frozen=True)
class DebtProjection:
    monthly_payment: Decimal
    total_interest: Decimal
    months_saved: int
    interest_saved: Decimal


def _q2(value: Decimal) -> Decimal:
    return value.quantize(_CENTS, rounding=ROUND_HALF_UP)


def monthly_payment(principal: Decimal, monthly_rate: Decimal, total_months: int) -> Decimal:
    if total_months <= 0:
        raise ValueError("total_months must be > 0")
    if principal <= 0:
        raise ValueError("principal must be > 0")
    if monthly_rate < 0:
        raise ValueError("monthly_rate must be >= 0")

    if monthly_rate == 0:
        return _q2(principal / Decimal(total_months))

    n = Decimal(total_months)
    numerator = principal * (monthly_rate * (Decimal(1) + monthly_rate) ** n)
    denominator = ((Decimal(1) + monthly_rate) ** n) - Decimal(1)
    return _q2(numerator / denominator)


def amortization_schedule(
    *,
    principal: Decimal,
    annual_interest_rate: Decimal,
    term_years: int,
    extra_payment: Decimal,
) -> List[ScheduleRow]:
    if term_years <= 0:
        raise ValueError("term_years must be > 0")
    if annual_interest_rate < 0:
        raise ValueError("annual_interest_rate must be >= 0")
    if extra_payment < 0:
        raise ValueError("extra_payment must be >= 0")

    total_months = term_years * 12
    monthly_rate = annual_interest_rate / Decimal("12")
    base_payment = monthly_payment(principal, monthly_rate, total_months)

    schedule: List[ScheduleRow] = []
    remaining = principal

    for month in range(1, total_months + 1):
        if remaining <= 0:
            break

        interest = _q2(remaining * monthly_rate)
        planned = base_payment + extra_payment

        payment = planned
        if payment > remaining + interest:
            payment = remaining + interest

        principal_paid = _q2(payment - interest)
        remaining = _q2(remaining - principal_paid)

        schedule.append(
            ScheduleRow(
                month=month,
                payment=_q2(payment),
                principal_paid=principal_paid,
                interest_paid=interest,
                remaining_principal=max(remaining, Decimal("0.00")),
            )
        )

    return schedule


def total_interest(schedule: Iterable[ScheduleRow]) -> Decimal:
    total = Decimal("0.00")
    for row in schedule:
        total += row.interest_paid
    return _q2(total)


def build_debt_projection(
    *,
    principal: Decimal,
    annual_interest_rate: Decimal,
    term_years: int,
    extra_payment: Decimal,
) -> DebtProjection:
    baseline = amortization_schedule(
        principal=principal,
        annual_interest_rate=annual_interest_rate,
        term_years=term_years,
        extra_payment=Decimal("0.00"),
    )
    accelerated = amortization_schedule(
        principal=principal,
        annual_interest_rate=annual_interest_rate,
        term_years=term_years,
        extra_payment=extra_payment,
    )

    baseline_interest = total_interest(baseline)
    accelerated_interest = total_interest(accelerated)

    months_saved = max(0, len(baseline) - len(accelerated))
    interest_saved = _q2(max(Decimal("0.00"), baseline_interest - accelerated_interest))

    total_months = term_years * 12
    monthly_rate = annual_interest_rate / Decimal("12")
    base_payment = monthly_payment(principal, monthly_rate, total_months)

    return DebtProjection(
        monthly_payment=base_payment,
        total_interest=baseline_interest,
        months_saved=months_saved,
        interest_saved=interest_saved,
    )
