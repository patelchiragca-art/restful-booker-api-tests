"""Small helpers for the price rules used in the tests."""
from datetime import date
from decimal import Decimal

# 9999 is a common "no value" sentinel, so we never treat it as a real price.
PLACEHOLDER_PRICES = {Decimal("9999")}


def nights_between(checkin: str, checkout: str) -> int:
    """Number of nights between two ISO dates (YYYY-MM-DD)."""
    return (date.fromisoformat(checkout) - date.fromisoformat(checkin)).days


def expected_total(nightly_rate, checkin: str, checkout: str) -> Decimal:
    """totalprice = nightly_rate x nights, using Decimal to avoid float noise."""
    return Decimal(str(nightly_rate)) * nights_between(checkin, checkout)


def is_placeholder_price(price) -> bool:
    """Flag a price that looks like a sentinel rather than a real amount.

    Rule: the value equals 9999 exactly (9999, 9999.0, "9999").
    """
    try:
        return Decimal(str(price)) in PLACEHOLDER_PRICES
    except Exception:
        return False
