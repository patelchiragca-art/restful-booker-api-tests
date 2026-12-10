import random

import pytest

from utils.pricing import PLACEHOLDER_PRICES, is_placeholder_price


@pytest.mark.parametrize("value", [9999, 9999.0, "9999"])
def test_rule_flags_sentinel_values(value):
    assert is_placeholder_price(value) is True


@pytest.mark.parametrize("value", [0, 450, 9998, 10000, 89.95, None])
def test_rule_does_not_flag_real_prices(value):
    assert is_placeholder_price(value) is False


def test_booking_with_9999_is_flagged_as_placeholder(client, make_payload):
    sentinel = int(next(iter(PLACEHOLDER_PRICES)))
    created = client.create_booking(make_payload(totalprice=sentinel))
    # The API happily accepts the sentinel - that is a risk noted in the README.
    assert created.status_code == 200

    stored = client.get_booking(created.json()["bookingid"]).json()

    assert stored["totalprice"] == sentinel
    assert is_placeholder_price(stored["totalprice"]), (
        "totalprice 9999 is a placeholder, not a real price"
    )


def test_booking_with_real_price_is_not_flagged(client, make_payload):
    price = random.choice([p for p in range(100, 3000) if p != 9999])
    created = client.create_booking(make_payload(totalprice=price))
    assert created.status_code == 200

    stored = client.get_booking(created.json()["bookingid"]).json()

    assert stored["totalprice"] == price
    assert not is_placeholder_price(stored["totalprice"])
