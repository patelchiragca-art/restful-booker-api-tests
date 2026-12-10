import random

import pytest

from utils.data import random_decimal_rate, random_whole_rate
from utils.pricing import expected_total, nights_between


def _book_and_fetch(client, make_payload, total, checkin, checkout):
    payload = make_payload(
        totalprice=total,
        bookingdates={"checkin": checkin, "checkout": checkout},
    )
    created = client.create_booking(payload)
    assert created.status_code == 200
    resp = client.get_booking(created.json()["bookingid"])
    assert resp.status_code == 200
    return resp.json()


def test_nights_helper():
    assert nights_between("2025-03-10", "2025-03-14") == 4
    assert nights_between("2025-02-27", "2025-03-02") == 3  # not a leap year


def test_whole_number_rate_total_matches(client, make_payload, make_dates):
    nights = random.randint(1, 14)
    rate = random_whole_rate()
    checkin, checkout = make_dates(nights=nights)
    total = expected_total(rate, checkin, checkout)
    assert total == rate * nights

    got = _book_and_fetch(client, make_payload, int(total), checkin, checkout)

    assert got["totalprice"] == total
    assert isinstance(got["totalprice"], int)


@pytest.mark.xfail(
    reason="BUG: API truncates decimal totalprice (359.8 is stored as 359)",
    strict=False,
)
def test_decimal_rate_total_matches_assignment_example(client, make_payload, make_dates):
    checkin, checkout = make_dates(nights=4)
    total = expected_total("89.95", checkin, checkout)
    assert float(total) == 359.8  # 89.95 x 4

    got = _book_and_fetch(client, make_payload, float(total), checkin, checkout)

    assert got["totalprice"] == pytest.approx(359.8, abs=1e-9)


@pytest.mark.xfail(
    reason="BUG: API truncates decimal totalprice (cents are dropped)",
    strict=False,
)
def test_decimal_rate_total_matches_random_rate(client, make_payload, make_dates):
    nights = random.randint(2, 10)
    rate = random_decimal_rate(nights)
    checkin, checkout = make_dates(nights=nights)
    total = expected_total(rate, checkin, checkout)

    got = _book_and_fetch(client, make_payload, float(total), checkin, checkout)

    assert got["totalprice"] == pytest.approx(float(total), abs=1e-9)
