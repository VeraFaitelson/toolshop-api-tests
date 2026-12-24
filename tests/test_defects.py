import uuid
from dataclasses import asdict

import pytest
import requests

from config import API_BASE_URL

pytestmark = pytest.mark.defects

@pytest.mark.xfail(
    reason="Bug: API returns 201 instead of 422 when registering with invalid email format"
)
def test_register_with_invalid_email_format(new_user_data):
    payload = asdict(new_user_data)
    # Use unique invalid string so repeated test runs do not trigger 409 Conflict
    payload["email"] = f"invalid-email-{uuid.uuid4().hex[:6]}"
    response = requests.post(f"{API_BASE_URL}/users/register", json=payload)

    assert response.status_code == 422
