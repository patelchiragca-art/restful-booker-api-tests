import os

import pytest
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from utils.data import booking_payload, future_dates

BASE_URL = os.getenv("BOOKER_BASE_URL", "https://restful-booker.herokuapp.com")
USERNAME = os.getenv("BOOKER_USERNAME", "admin")
PASSWORD = os.getenv("BOOKER_PASSWORD", "password123")
TIMEOUT = int(os.getenv("BOOKER_TIMEOUT", "30"))
HEADERS = {"Content-Type": "application/json", "Accept": "application/json"}


class BookerClient:
    """Thin wrapper around the Restful Booker endpoints used in the tests."""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        # the public sandbox is flaky now and then, so retry gateway errors
        retry = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=(502, 503, 504),
            allowed_methods=None,
        )
        self.session.mount("https://", HTTPAdapter(max_retries=retry))
        self.session.mount("http://", HTTPAdapter(max_retries=retry))

    def _url(self, path):
        return f"{BASE_URL}{path}"

    def auth(self, username, password):
        return self.session.post(
            self._url("/auth"),
            json={"username": username, "password": password},
            timeout=TIMEOUT,
        )

    def get_token(self):
        return self.auth(USERNAME, PASSWORD).json()["token"]

    def create_booking(self, payload):
        return self.session.post(self._url("/booking"), json=payload, timeout=TIMEOUT)

    def get_booking(self, booking_id):
        return self.session.get(self._url(f"/booking/{booking_id}"), timeout=TIMEOUT)

    def patch_booking(self, booking_id, payload, token=None):
        headers = {"Cookie": f"token={token}"} if token else {}
        return self.session.patch(
            self._url(f"/booking/{booking_id}"),
            json=payload,
            headers=headers,
            timeout=TIMEOUT,
        )


@pytest.fixture
def client():
    return BookerClient()


@pytest.fixture
def credentials():
    return USERNAME, PASSWORD


@pytest.fixture
def make_payload():
    return booking_payload


@pytest.fixture
def make_dates():
    return future_dates


def pytest_report_teststatus(report):
    """Show known-bug tests as EXPECTED_FAIL instead of pytest's default XFAIL."""
    if report.when == "call" and getattr(report, "wasxfail", None) is not None:
        if report.skipped:
            return "xfailed", "x", "EXPECTED_FAIL"
        if report.passed:
            return "xpassed", "X", "UNEXPECTED_PASS"
