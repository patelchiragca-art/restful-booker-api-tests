import uuid


def test_auth_returns_token_for_valid_credentials(client, credentials):
    resp = client.auth(*credentials)

    assert resp.status_code == 200
    body = resp.json()
    assert isinstance(body.get("token"), str)
    assert body["token"] != ""


def test_auth_with_wrong_password_gives_no_token(client, credentials):
    resp = client.auth(credentials[0], f"wrong-{uuid.uuid4().hex}")

    # The API answers 200 with a reason instead of 401 (see README).
    assert resp.status_code == 200
    body = resp.json()
    assert "token" not in body
    assert body.get("reason") == "Bad credentials"


def test_patch_without_token_is_rejected(client, make_payload):
    # create our own booking so the test doesn't depend on shared data
    sent = make_payload()
    booking_id = client.create_booking(sent).json()["bookingid"]

    resp = client.patch_booking(booking_id, {"firstname": "Changed"})

    assert resp.status_code == 403
    # and the booking must be untouched
    assert client.get_booking(booking_id).json()["firstname"] == sent["firstname"]


def test_patch_with_invalid_token_is_rejected(client, make_payload):
    sent = make_payload()
    booking_id = client.create_booking(sent).json()["bookingid"]

    resp = client.patch_booking(
        booking_id, {"firstname": "Changed"}, token=uuid.uuid4().hex
    )

    assert resp.status_code == 403
    assert client.get_booking(booking_id).json()["firstname"] == sent["firstname"]


def test_patch_with_valid_token_updates_only_sent_fields(client, make_payload):
    sent = make_payload(firstname="Before", totalprice=200)
    booking_id = client.create_booking(sent).json()["bookingid"]
    token = client.get_token()

    resp = client.patch_booking(
        booking_id, {"firstname": "Updated", "totalprice": 150}, token=token
    )

    assert resp.status_code == 200
    body = resp.json()
    assert body["firstname"] == "Updated"
    assert body["totalprice"] == 150
    # fields we did not send stay as they were
    assert body["lastname"] == sent["lastname"]
    assert body["depositpaid"] is sent["depositpaid"]
    assert body["bookingdates"] == sent["bookingdates"]
    assert body["additionalneeds"] == sent["additionalneeds"]
