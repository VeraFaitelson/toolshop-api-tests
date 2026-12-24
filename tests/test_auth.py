from dataclasses import asdict

import pytest
import requests

from config import API_BASE_URL, TEST_USER_EMAIL, TEST_USER_PASSWORD
from models.user import UserLogin

# --- Registration ---

@pytest.mark.smoke
@pytest.mark.positive
def test_register_new_user_success(new_user_data):
    payload = asdict(new_user_data)
    response = requests.post(f"{API_BASE_URL}/users/register", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == new_user_data.email
    assert "id" in body

@pytest.mark.negative
def test_register_duplicate_email(new_user_data):
    payload = asdict(new_user_data)
    first_response = requests.post(f"{API_BASE_URL}/users/register", json=payload)
    assert first_response.status_code == 201

    second_response = requests.post(f"{API_BASE_URL}/users/register", json=payload)
    assert second_response.status_code == 409

# --- Login ---

@pytest.mark.smoke
@pytest.mark.positive
def test_login_success():
    payload = asdict(UserLogin(email=TEST_USER_EMAIL, password=TEST_USER_PASSWORD))
    response = requests.post(f"{API_BASE_URL}/users/login", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"

@pytest.mark.negative
@pytest.mark.parametrize(
    "email, password",
    [
        pytest.param(TEST_USER_EMAIL, "WrongPass!123", id="wrong_password"),
        pytest.param("nonexistent_user@example.com", TEST_USER_PASSWORD, id="wrong_email"),
        pytest.param("", TEST_USER_PASSWORD, id="empty_email"),
        pytest.param(TEST_USER_EMAIL, "", id="empty_password"),
    ],
)
def test_login_invalid_credentials(email, password):
    payload = asdict(UserLogin(email=email, password=password))
    response = requests.post(f"{API_BASE_URL}/users/login", json=payload)

    assert response.status_code == 401
    assert "error" in response.json()

# --- User Info (/users/me) ---

@pytest.mark.smoke
@pytest.mark.positive
def test_get_current_user_info(auth_headers):
    response = requests.get(f"{API_BASE_URL}/users/me", headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == TEST_USER_EMAIL
    assert "id" in body

@pytest.mark.negative
@pytest.mark.parametrize(
    "headers",
    [
        pytest.param({}, id="without_token"),
        pytest.param({"Authorization": "Bearer invalid_token_123"}, id="invalid_token"),
    ],
)
def test_get_current_user_unauthorized(headers):
    response = requests.get(f"{API_BASE_URL}/users/me", headers=headers)
    assert response.status_code == 401

# --- Logout (/users/logout) ---

@pytest.mark.positive
def test_logout_success():
    # Login separately so we do not invalidate the shared session token
    login_res = requests.post(
        f"{API_BASE_URL}/users/login",
        json=asdict(UserLogin(email=TEST_USER_EMAIL, password=TEST_USER_PASSWORD)),
    )
    assert login_res.status_code == 200
    temp_headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

    logout_res = requests.get(f"{API_BASE_URL}/users/logout", headers=temp_headers)
    assert logout_res.status_code == 200
    assert "message" in logout_res.json()

@pytest.mark.negative
def test_logout_without_token():
    response = requests.get(f"{API_BASE_URL}/users/logout")
    assert response.status_code == 401
