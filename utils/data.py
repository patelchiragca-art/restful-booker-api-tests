"""Random but valid test data, so every run uses fresh values."""
import random
import uuid
from datetime import date, timedelta
from decimal import Decimal

FIRST_NAMES = ["Jane", "Alice", "Omar", "Priya", "Liam", "Sofia", "Chen", "Maya"]
NEEDS = ["Breakfast", "Late checkout", "Parking", "Extra bed", "Airport pickup"]


def unique_name(prefix="Doe"):
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def future_dates(nights=4, start_in_days=None):
    """Check-in/check-out ISO strings in the future, relative to today."""
    if start_in_days is None:
        start_in_days = random.randint(7, 365)
    checkin = date.today() + timedelta(days=start_in_days)
    return checkin.isoformat(), (checkin + timedelta(days=nights)).isoformat()


def random_whole_rate():
    return random.randint(50, 400)


def random_decimal_rate(nights):
    """A rate with cents whose total for `nights` is NOT a whole number."""
    while True:
        rate = Decimal(random.randint(5000, 40000)) / 100
        if (rate * nights) % 1 != 0:
            return rate


def booking_payload(**overrides):
    checkin, checkout = future_dates(nights=random.randint(1, 14))
    payload = {
        "firstname": random.choice(FIRST_NAMES),
        "lastname": unique_name(),
        "totalprice": random.randint(100, 5000),
        "depositpaid": random.choice([True, False]),
        "bookingdates": {"checkin": checkin, "checkout": checkout},
        "additionalneeds": random.choice(NEEDS),
    }
    payload.update(overrides)
    return payload
