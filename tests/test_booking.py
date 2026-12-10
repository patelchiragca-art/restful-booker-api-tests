import pytest


@pytest.mark.parametrize("deposit_paid", [True, False])
def test_create_and_read_back_booking(client, make_payload, deposit_paid):
    sent = make_payload(depositpaid=deposit_paid)

    created = client.create_booking(sent)
    assert created.status_code == 200
    booking_id = created.json()["bookingid"]
    assert isinstance(booking_id, int)

    resp = client.get_booking(booking_id)
    assert resp.status_code == 200
    got = resp.json()

    assert got["firstname"] == sent["firstname"]
    assert got["lastname"] == sent["lastname"]
    assert got["totalprice"] == sent["totalprice"]
    assert isinstance(got["totalprice"], int)
    assert got["depositpaid"] is deposit_paid
    assert isinstance(got["depositpaid"], bool)
    assert got["bookingdates"]["checkin"] == sent["bookingdates"]["checkin"]
    assert got["bookingdates"]["checkout"] == sent["bookingdates"]["checkout"]
    assert got["additionalneeds"] == sent["additionalneeds"]


def test_get_unknown_booking_returns_404(client):
    assert client.get_booking(99999999).status_code == 404
