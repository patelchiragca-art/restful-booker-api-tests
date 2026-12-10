# Restful Booker – API Automation

This project contains automated API tests for [Restful Booker](https://restful-booker.herokuapp.com) using Python, Pytest and Requests.

The main goal is to validate authentication, booking creation, price calculation and placeholder price detection.

## 1. Setup and Execution

**Requirements:** Python 3.9 or newer and an internet connection. Nothing else needs to be installed.

**Step 1 – get the code and open a terminal in the project folder.**

**Step 2 – create and activate a virtual environment.**

Windows (PowerShell):

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks the activation script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and try again.

macOS / Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

**Step 3 – install the packages.**

```bash
pip install -r requirements.txt
```

**Step 4 – run all tests.**

```bash
pytest
```

If the `pytest` command is not found, use `python -m pytest` (or `py -m pytest` on Windows).

Run one file or one test:

```bash
pytest tests/test_auth.py
pytest tests/test_auth.py::test_patch_without_token_is_rejected
pytest -k decimal
```

**Expected result:** 23 test cases run. 21 pass and 2 show `EXPECTED_FAIL` (see section 6). Pytest's own summary line calls these "xfailed".

## 2. Project Structure

| File | Purpose |
|---|---|
| `tests/conftest.py` | API client and common fixtures |
| `tests/test_auth.py` | Authentication and authorization tests |
| `tests/test_booking.py` | Booking creation and data validation |
| `tests/test_price_calculation.py` | Price calculation tests |
| `tests/test_placeholder_price.py` | Placeholder price validation |
| `utils/pricing.py` | Common price calculation functions |
| `utils/data.py` | Random test data generation |

## 3. Test Coverage

### Authentication
- Login with valid and invalid credentials.
- Update booking without a token.
- Update booking with an invalid token.
- Update booking with a valid token and verify the changes.

### Booking Validation
- Create a booking and verify all fields using the GET API.
- Validate both paid and unpaid deposit scenarios.
- Verify the response for a non-existing booking.

### Price Calculation
- Calculate the total price using the nightly rate and number of nights.
- Validate whole-number and decimal prices.
- Verify the assessment example: 89.95 × 4 = 359.80.

### Placeholder Price
- Identify 9999 as a placeholder price. Rule used: a price is a placeholder when it equals exactly 9999 (`9999`, `9999.0` or `"9999"`).
- The API accepts 9999 as a normal price, so the check lives in the test code (`utils/pricing.py`).
- Validate that normal prices such as 9998 and 10000 are not flagged.

## 4. Framework Features

- Random test data is generated for every execution.
- Each booking test runs independently.
- Booking dates are generated dynamically.
- API settings are configurable through environment variables: `BOOKER_BASE_URL`, `BOOKER_USERNAME`, `BOOKER_PASSWORD` and `BOOKER_TIMEOUT`.
- Temporary gateway errors are retried.
- Common functions are reusable.

## 5. Bugs and Risks Identified

| Issue | Observation |
|---|---|
| Decimal price | API stores 359 instead of 359.80. |
| Placeholder price | API accepts 9999 as a normal price. |
| Price validation | API does not validate the expected booking total. |
| Missing required fields | API returns 500 instead of 400. |
| Invalid credentials | API returns 200 instead of 401. |
| Missing token | API returns 403 instead of 401. |
| Response format | Some responses return plain text without the JSON Accept header. |

## 6. Expected Test Results

Two decimal price tests are marked as expected-fail (`xfail` marker) and shown as `EXPECTED_FAIL` because of the known decimal truncation issue. These tests validate the correct expected behaviour without failing the entire test suite.

