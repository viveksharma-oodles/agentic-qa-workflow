import pytest
import requests
from jsonschema import validate

from conftest import (
    BOOKING_LIST_SCHEMA,
    BOOKING_SCHEMA,
    CREATE_BOOKING_RESPONSE_SCHEMA,
)


# ===========================================================================
# 1. Health Check
# ===========================================================================

@pytest.mark.smoke
def test_health_check_ping(base_url, http_session):
    """Verify API health endpoint responds with 201 Created."""
    resp = http_session.get(f"{base_url}/ping", timeout=15)
    assert resp.status_code == 201


# ===========================================================================
# 2. Create Booking (POST /booking)
# ===========================================================================

@pytest.mark.crud
def test_create_booking_valid(base_url, http_session, auth_token, booking_payload_factory):
    """Create a booking with valid payload and verify returned fields."""
    payload = booking_payload_factory()
    resp = http_session.post(f"{base_url}/booking", json=payload, timeout=15)

    assert resp.status_code == 200
    body = resp.json()
    assert isinstance(body["bookingid"], int)
    assert body["booking"] == payload

    # Cleanup
    http_session.delete(
        f"{base_url}/booking/{body['bookingid']}",
        headers={"Cookie": f"token={auth_token}"},
        timeout=15,
    )


@pytest.mark.crud
@pytest.mark.schema
def test_create_booking_schema_validation(
    base_url, http_session, auth_token, booking_payload_factory
):
    """Validate POST /booking response against strict JSON Schema."""
    payload = booking_payload_factory()
    resp = http_session.post(f"{base_url}/booking", json=payload, timeout=15)

    assert resp.status_code == 200
    validate(instance=resp.json(), schema=CREATE_BOOKING_RESPONSE_SCHEMA)

    # Cleanup
    booking_id = resp.json()["bookingid"]
    http_session.delete(
        f"{base_url}/booking/{booking_id}",
        headers={"Cookie": f"token={auth_token}"},
        timeout=15,
    )


# ===========================================================================
# 3. Get Booking (GET /booking & GET /booking/{id})
# ===========================================================================

@pytest.mark.crud
@pytest.mark.schema
def test_get_all_booking_ids_and_schema(base_url, http_session, created_booking):
    """Retrieve all booking IDs and validate array schema."""
    booking_id, _ = created_booking
    resp = http_session.get(f"{base_url}/booking", timeout=15)

    assert resp.status_code == 200
    data = resp.json()
    validate(instance=data, schema=BOOKING_LIST_SCHEMA)
    assert any(item["bookingid"] == booking_id for item in data)


@pytest.mark.crud
def test_get_booking_by_id_valid(base_url, http_session, created_booking):
    """Retrieve a specific booking by ID and verify field parity."""
    booking_id, expected_payload = created_booking
    resp = http_session.get(f"{base_url}/booking/{booking_id}", timeout=15)

    assert resp.status_code == 200
    assert resp.json() == expected_payload


@pytest.mark.crud
@pytest.mark.schema
def test_get_booking_by_id_schema_validation(base_url, http_session, created_booking):
    """Validate GET /booking/{id} response against strict JSON Schema."""
    booking_id, _ = created_booking
    resp = http_session.get(f"{base_url}/booking/{booking_id}", timeout=15)

    assert resp.status_code == 200
    validate(instance=resp.json(), schema=BOOKING_SCHEMA)


@pytest.mark.crud
def test_get_booking_filter_by_name(base_url, http_session, created_booking):
    """Filter bookings by firstname and lastname query parameters."""
    booking_id, payload = created_booking
    resp = http_session.get(
        f"{base_url}/booking",
        params={
            "firstname": payload["firstname"],
            "lastname": payload["lastname"],
        },
        timeout=15,
    )

    assert resp.status_code == 200
    ids = [item["bookingid"] for item in resp.json()]
    assert booking_id in ids


@pytest.mark.negative
def test_get_booking_not_found_404(base_url, http_session):
    """Verify retrieving a non-existent booking ID returns 404 Not Found."""
    resp = http_session.get(f"{base_url}/booking/999999999", timeout=15)
    assert resp.status_code == 404


# ===========================================================================
# 4. Update Booking (PUT & PATCH /booking/{id})
# ===========================================================================

@pytest.mark.crud
@pytest.mark.schema
def test_update_booking_put_valid(
    base_url, http_session, auth_token, created_booking, booking_payload_factory
):
    """Perform authenticated full update (PUT), validate schema, and verify persistence."""
    booking_id, _ = created_booking
    updated_payload = booking_payload_factory(
        firstname="UpdatedFirst",
        lastname="UpdatedLast",
        totalprice=500,
        depositpaid=False,
        additionalneeds="Late Checkout",
    )

    resp = http_session.put(
        f"{base_url}/booking/{booking_id}",
        json=updated_payload,
        headers={"Cookie": f"token={auth_token}"},
        timeout=15,
    )

    assert resp.status_code == 200
    validate(instance=resp.json(), schema=BOOKING_SCHEMA)
    assert resp.json() == updated_payload

    # Cross-check persistence via GET
    get_resp = http_session.get(f"{base_url}/booking/{booking_id}", timeout=15)
    assert get_resp.status_code == 200
    assert get_resp.json() == updated_payload


@pytest.mark.crud
def test_partial_update_booking_patch_valid(
    base_url, http_session, auth_token, created_booking
):
    """Perform authenticated partial update (PATCH) and confirm unmodified fields remain intact."""
    booking_id, original_payload = created_booking
    patch_body = {
        "firstname": "PatchedName",
        "additionalneeds": "Airport Shuttle",
    }

    resp = http_session.patch(
        f"{base_url}/booking/{booking_id}",
        json=patch_body,
        headers={"Cookie": f"token={auth_token}"},
        timeout=15,
    )

    assert resp.status_code == 200
    body = resp.json()
    assert body["firstname"] == "PatchedName"
    assert body["additionalneeds"] == "Airport Shuttle"
    assert body["lastname"] == original_payload["lastname"]
    assert body["bookingdates"] == original_payload["bookingdates"]


# ===========================================================================
# 5. Delete Booking (DELETE /booking/{id})
# ===========================================================================

@pytest.mark.crud
def test_delete_booking_valid(base_url, http_session, auth_token, booking_payload_factory):
    """Create and delete a booking, then confirm GET returns 404."""
    create_resp = http_session.post(
        f"{base_url}/booking", json=booking_payload_factory(), timeout=15
    )
    assert create_resp.status_code == 200
    booking_id = create_resp.json()["bookingid"]

    del_resp = http_session.delete(
        f"{base_url}/booking/{booking_id}",
        headers={"Cookie": f"token={auth_token}"},
        timeout=15,
    )
    # Restful Booker returns 201 on successful DELETE (200/204 in standard REST)
    assert del_resp.status_code in (200, 201, 204)

    get_resp = http_session.get(f"{base_url}/booking/{booking_id}", timeout=15)
    assert get_resp.status_code == 404


@pytest.mark.negative
def test_delete_non_existent_booking(base_url, http_session, auth_token):
    """Verify deleting a non-existent booking ID is rejected (404/405)."""
    resp = http_session.delete(
        f"{base_url}/booking/999999999",
        headers={"Cookie": f"token={auth_token}"},
        timeout=15,
    )
    # Restful Booker returns 405 on missing ID delete
    assert resp.status_code in (404, 405)


# ===========================================================================
# 6. Negative & Invalid Payload Tests (400 / Invalid Payload)
# ===========================================================================

@pytest.mark.negative
def test_create_booking_malformed_json_returns_400(base_url):
    """Send syntactically invalid JSON body to POST /booking and expect 400 Bad Request."""
    resp = requests.post(
        f"{base_url}/booking",
        data="{invalid_json: true,",
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        timeout=15,
    )
    assert resp.status_code == 400


@pytest.mark.negative
def test_update_booking_empty_payload_returns_400(
    base_url, http_session, auth_token, created_booking
):
    """Send empty JSON {} to authenticated PUT /booking/{id} and expect 400 Bad Request."""
    booking_id, _ = created_booking
    resp = http_session.put(
        f"{base_url}/booking/{booking_id}",
        json={},
        headers={"Cookie": f"token={auth_token}"},
        timeout=15,
    )
    assert resp.status_code == 400


@pytest.mark.negative
def test_update_booking_missing_bookingdates_returns_400(
    base_url, http_session, auth_token, created_booking
):
    """Send incomplete payload missing required 'bookingdates' to PUT /booking/{id} -> 400."""
    booking_id, _ = created_booking
    invalid_payload = {
        "firstname": "Incomplete",
        "lastname": "User",
        "totalprice": 100,
        "depositpaid": True,
        # 'bookingdates' intentionally omitted
    }
    resp = http_session.put(
        f"{base_url}/booking/{booking_id}",
        json=invalid_payload,
        headers={"Cookie": f"token={auth_token}"},
        timeout=15,
    )
    assert resp.status_code == 400


@pytest.mark.negative
@pytest.mark.xfail(
    reason="Known Restful-Booker bug: POST /booking returns 500 instead of 400 on missing required fields",
    strict=False,
)
def test_create_booking_invalid_payload_missing_fields_expects_400(base_url, http_session):
    """POST /booking with missing mandatory fields should return 400 Bad Request."""
    invalid_payload = {"firstname": "OnlyFirstName"}
    resp = http_session.post(f"{base_url}/booking", json=invalid_payload, timeout=15)
    assert resp.status_code == 400


@pytest.mark.negative
@pytest.mark.xfail(
    reason="Known Restful-Booker bug: accepts wrong field types / invalid dates without 400",
    strict=False,
)
def test_create_booking_invalid_data_types_expects_400(base_url, http_session):
    """POST /booking with wrong field types (string price, invalid dates) should return 400."""
    invalid_payload = {
        "firstname": "TypeCheck",
        "lastname": "User",
        "totalprice": "not_an_integer",
        "depositpaid": "not_a_boolean",
        "bookingdates": {
            "checkin": "2026-10-15",
            "checkout": "2026-10-01",  # checkout before checkin
        },
    }
    resp = http_session.post(f"{base_url}/booking", json=invalid_payload, timeout=15)
    assert resp.status_code == 400


# ===========================================================================
# 7. Authorization & Authentication Tests (401 & 403)
# ===========================================================================

@pytest.mark.security
def test_update_booking_without_auth_returns_403(
    base_url, http_session, created_booking, booking_payload_factory
):
    """PUT /booking/{id} without authentication token returns 403 Forbidden."""
    booking_id, original_payload = created_booking
    resp = http_session.put(
        f"{base_url}/booking/{booking_id}",
        json=booking_payload_factory(firstname="UnauthorizedEdit"),
        timeout=15,
    )
    assert resp.status_code == 403

    # Verify record was not mutated
    verify_resp = http_session.get(f"{base_url}/booking/{booking_id}", timeout=15)
    assert verify_resp.json()["firstname"] == original_payload["firstname"]


@pytest.mark.security
def test_delete_booking_invalid_token_returns_403(base_url, http_session, created_booking):
    """DELETE /booking/{id} with an invalid token returns 403 Forbidden."""
    booking_id, _ = created_booking
    resp = http_session.delete(
        f"{base_url}/booking/{booking_id}",
        headers={"Cookie": "token=invalid_token_xyz"},
        timeout=15,
    )
    assert resp.status_code == 403

    # Confirm booking still exists
    verify_resp = http_session.get(f"{base_url}/booking/{booking_id}", timeout=15)
    assert verify_resp.status_code == 200


@pytest.mark.security
@pytest.mark.xfail(
    reason="Known Restful-Booker bug: POST /auth returns 200 {'reason': 'Bad credentials'} instead of 401",
    strict=False,
)
def test_auth_invalid_credentials_expects_401(base_url, http_session):
    """POST /auth with invalid credentials should return 401 Unauthorized."""
    resp = http_session.post(
        f"{base_url}/auth",
        json={"username": "admin", "password": "wrong_password"},
        timeout=15,
    )
    assert resp.status_code == 401


@pytest.mark.security
@pytest.mark.xfail(
    reason="Known Restful-Booker bug: missing/invalid Authorization returns 403 instead of 401",
    strict=False,
)
def test_unauthenticated_delete_expects_401(base_url, http_session, created_booking):
    """REST standard: unauthenticated DELETE without credentials should return 401 Unauthorized."""
    booking_id, _ = created_booking
    resp = http_session.delete(
        f"{base_url}/booking/{booking_id}",
        headers={"Authorization": "Basic aW52YWxpZDppbnZhbGlk"},
        timeout=15,
    )
    assert resp.status_code == 401