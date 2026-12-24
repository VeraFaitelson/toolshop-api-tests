import uuid
from dataclasses import asdict

import pytest
import requests
from faker import Faker

from config import API_BASE_URL, TEST_USER_EMAIL, TEST_USER_PASSWORD
from models.user import Address, UserLogin, UserRegistration

faker = Faker()

@pytest.fixture(scope="session")
def auth_token():
    payload = asdict(UserLogin(email=TEST_USER_EMAIL, password=TEST_USER_PASSWORD))
    response = requests.post(f"{API_BASE_URL}/users/login", json=payload)
    assert response.status_code == 200
    return response.json()["access_token"]

@pytest.fixture(scope="session")
def auth_headers(auth_token):
    return {"Authorization": f"Bearer {auth_token}"}

@pytest.fixture
def unique_email():
    return f"qa_{uuid.uuid4().hex[:8]}@example.com"

@pytest.fixture
def new_user_data(unique_email):
    return UserRegistration(
        first_name=faker.first_name(),
        last_name=faker.last_name(),
        address=Address(
            street=faker.street_address(),
            city=faker.city(),
            state=faker.state_abbr(),
            country="US",
            postal_code=faker.postcode(),
        ),
        phone=faker.numerify("##########"),
        dob="1995-05-15",
        email=unique_email,
        password="ValidPass!123",
    )

@pytest.fixture(scope="session")
def product_id():
    # Fetch the first available product ID from the catalog
    response = requests.get(f"{API_BASE_URL}/products")
    assert response.status_code == 200
    return response.json()["data"][0]["id"]

@pytest.fixture
def created_cart():
    # Create a new cart before the test and delete it afterward
    response = requests.post(f"{API_BASE_URL}/carts")
    assert response.status_code == 201
    cart_id = response.json()["id"]

    yield cart_id

    requests.delete(f"{API_BASE_URL}/carts/{cart_id}")
