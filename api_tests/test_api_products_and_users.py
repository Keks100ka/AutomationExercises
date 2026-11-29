import time

import requests


API_URL = "https://automationexercise.com/api"


def _account_payload(prefix: str) -> dict[str, str]:
    """Create unique data accepted by the createAccount API."""
    return {
        "name": f"{prefix} User",
        "email": f"{prefix.lower()}_{time.time_ns()}@example.com",
        "password": "TestPass123",
        "title": "Mr",
        "birth_date": "10",
        "birth_month": "5",
        "birth_year": "1990",
        "firstname": prefix,
        "lastname": "User",
        "company": "TestCo",
        "address1": "123 Test St",
        "address2": "Apt 1",
        "country": "United States",
        "zipcode": "12345",
        "state": "CA",
        "city": "LA",
        "mobile_number": "1234567890",
    }


def _json(response: requests.Response, response_code: int, message: str | None = None):
    assert response.status_code == 200
    body = response.json()
    assert body["responseCode"] == response_code
    if message is not None:
        assert body["message"] == message
    return body


def _create_account(payload: dict[str, str]):
    response = requests.post(f"{API_URL}/createAccount", data=payload, timeout=30)
    _json(response, 201, "User created!")


def _delete_account(payload: dict[str, str]):
    response = requests.delete(
        f"{API_URL}/deleteAccount",
        data={"email": payload["email"], "password": payload["password"]},
        timeout=30,
    )
    _json(response, 200, "Account deleted!")


def test_api2_post_all_products_list():
    """API2: POST /productsList is not supported."""
    response = requests.post(f"{API_URL}/productsList", timeout=30)
    _json(response, 405, "This request method is not supported.")


def test_api3_get_all_brands_list():
    """API3: GET /brandsList returns all brands."""
    response = requests.get(f"{API_URL}/brandsList", timeout=30)
    body = _json(response, 200)
    assert body["brands"]
    assert any(brand["brand"] == "Polo" for brand in body["brands"])


def test_api4_put_all_brands_list():
    """API4: PUT /brandsList is not supported."""
    response = requests.put(f"{API_URL}/brandsList", timeout=30)
    _json(response, 405, "This request method is not supported.")


def test_api5_post_search_product():
    """API5: POST /searchProduct returns products matching the query."""
    response = requests.post(
        f"{API_URL}/searchProduct",
        data={"search_product": "top"},
        timeout=30,
    )
    body = _json(response, 200)
    assert body["products"]
    assert any(product["name"] == "Blue Top" for product in body["products"])


def test_api6_search_product_without_parameter():
    """API6: POST /searchProduct without search_product returns 400."""
    response = requests.post(f"{API_URL}/searchProduct", timeout=30)
    _json(
        response,
        400,
        "Bad request, search_product parameter is missing in POST request.",
    )


def test_api7_verify_login_with_valid_details(test_user):
    """API7: POST /verifyLogin accepts valid credentials."""
    response = requests.post(
        f"{API_URL}/verifyLogin",
        data={"email": test_user["email"], "password": test_user["password"]},
        timeout=30,
    )
    _json(response, 200, "User exists!")


def test_api8_verify_login_without_email_parameter():
    """API8: POST /verifyLogin without email returns 400."""
    response = requests.post(
        f"{API_URL}/verifyLogin", data={"password": "TestPass123"}, timeout=30
    )
    _json(
        response,
        400,
        "Bad request, email or password parameter is missing in POST request.",
    )


def test_api9_delete_verify_login():
    """API9: DELETE /verifyLogin is not supported."""
    response = requests.delete(f"{API_URL}/verifyLogin", timeout=30)
    _json(response, 405, "This request method is not supported.")


def test_api10_verify_login_with_invalid_details():
    """API10: POST /verifyLogin rejects invalid credentials."""
    response = requests.post(
        f"{API_URL}/verifyLogin",
        data={"email": "invalid_api_user@example.com", "password": "invalid"},
        timeout=30,
    )
    _json(response, 404, "User not found!")


def test_api11_create_register_user_account():
    """API11: POST /createAccount creates a user account."""
    payload = _account_payload("API11")
    try:
        _create_account(payload)
    finally:
        _delete_account(payload)


def test_api12_delete_user_account():
    """API12: DELETE /deleteAccount removes a user account."""
    payload = _account_payload("API12")
    _create_account(payload)
    _delete_account(payload)


def test_api13_update_user_account():
    """API13: PUT /updateAccount updates an existing user."""
    payload = _account_payload("API13")
    _create_account(payload)
    try:
        updated_payload = {**payload, "city": "San Francisco", "company": "UpdatedCo"}
        response = requests.put(
            f"{API_URL}/updateAccount", data=updated_payload, timeout=30
        )
        _json(response, 200, "User updated!")
    finally:
        _delete_account(payload)


def test_api14_get_user_detail_by_email():
    """API14: GET /getUserDetailByEmail returns user details by email."""
    payload = _account_payload("API14")
    _create_account(payload)
    try:
        response = requests.get(
            f"{API_URL}/getUserDetailByEmail",
            params={"email": payload["email"]},
            timeout=30,
        )
        body = _json(response, 200)
        assert body["user"]["email"] == payload["email"]
        assert body["user"]["name"] == payload["name"]
    finally:
        _delete_account(payload)
