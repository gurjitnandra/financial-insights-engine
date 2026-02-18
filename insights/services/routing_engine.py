from decimal import Decimal


def route_next(*, interest_saved: Decimal) -> str:
    threshold = Decimal("500.00")
    if interest_saved >= threshold:
        return "budget_module"
    return "investment_profile"
