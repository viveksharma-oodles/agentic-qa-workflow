import os
import uuid
from datetime import date, timedelta
import pytest
import requests

BASE_URL = os.getenv("BASE_URL", "https://restful-booker.herokuapp.com")
ADMIN_USERNAME = os.getenv("RB_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("RB_PASSWORD", "password123")

# ---------------------------------------------------------------------------
# JSON Schemas
# ---------------------------------------------------------------------------

BOOKING_SCHEMA = {
    "type": "object",
    "required": [
        "firstname",
        "lastname",
        "totalprice",
        "depositpaid",
        "bookingdates",
    ],
    "properties": {
        "firstname": {"type": "string", "minLength": 1},
        "lastname": {"type": "string", "minLength": 1},
        "totalprice": {"type": "integer", "minimum": 0},
        "depositpaid": {"type": "boolean"},
        "bookingdates": {
            "type": "object",
            "required": ["checkin", "checkout"],
            "properties": {
                "checkin": {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"},
                "checkout": {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"},
            },
            "additionalProperties": False,
        },
        "additionalneeds": {"type": "string"},
    },
    "additionalProperties": False,
}

CREATE_BOOKING_RESPONSE_SCHEMA = {
    "type": "object",
    "required": ["bookingid", "booking"],
    "properties": {
        "bookingid": {"type": "integer", "minimum": 1},
        "booking": BOOKING_SCHEMA,
    },
    "additionalProperties": False,
}

BOOKING_LIST_SCHEMA = {
    "type": "array",
    "items": {
        "type": "object",
        "required": ["bookingid"],
        "properties": {
            "bookingid": {"type": "integer", "minimum": 1},
        },
    },
}


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def base_url() -> str:
    return BASE_URL.rstrip("/")


@pytest.fixture(scope="session")
def http_session() -> requests.Session:
    session = requests.Session()
    session.headers.update(
        {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
    )
    yield session
    session.close()


@pytest.fixture(scope="session")
def auth_token(base_url: str, http_session: requests.Session) -> str:
    """Authenticate once per session and return a valid Restful Booker token."""
    resp = http_session.post(
        f"{base_url}/auth",
        json={"username": ADMIN_USERNAME, "password": ADMIN_PASSWORD},
        timeout=15,
    )
    assert resp.status_code == 200, f"Auth failed: {resp.status_code} {resp.text}"
    token = resp.json().get("token")
    assert token, f"Token missing in auth response: {resp.text}"
    return token


@pytest.fixture
def booking_payload_factory():
    """Generate unique, dynamic booking payloads to avoid test-data collisions."""

    def _create_payload(**overrides) -> dict:
        uid = uuid.uuid4().hex[:6]
        checkin = (date.today() + timedelta(days=30)).isoformat()
        checkout = (date.today() + timedelta(days=34)).isoformat()

        payload = {
            "firstname": f"QA_{uid}",
            "lastname": f"Tester_{uid}",
            "totalprice": 250,
            "depositpaid": True,
            "bookingdates": {
                "checkin": checkin,
                "checkout": checkout,
            },
            "additionalneeds": "Breakfast",
        }
        payload.update(overrides)
        return payload

    return _create_payload


@pytest.fixture
def created_booking(
    base_url: str,
    http_session: requests.Session,
    auth_token: str,
    booking_payload_factory,
):
    """
    Create a temporary booking for a test and guarantee cleanup via DELETE
    even if the test fails mid-way.
    """
    payload = booking_payload_factory()
    resp = http_session.post(f"{base_url}/booking", json=payload, timeout=15)
    assert resp.status_code == 200, f"Setup booking failed: {resp.status_code} {resp.text}"
    booking_id = resp.json()["bookingid"]

    yield booking_id, payload

    # Teardown cleanup
    http_session.delete(
        f"{base_url}/booking/{booking_id}",
        headers={"Cookie": f"token={auth_token}"},
        timeout=15,
    )