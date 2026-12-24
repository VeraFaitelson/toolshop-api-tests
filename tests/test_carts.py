import pytest
import requests

from config import API_BASE_URL

# --- Create Cart ---

@pytest.mark.smoke
@pytest.mark.positive
def test_create_cart_success():
    response = requests.post(f"{API_BASE_URL}/carts")

    assert response.status_code == 201
    cart_id = response.json().get("id")
    assert cart_id

    # Cleanup
    requests.delete(f"{API_BASE_URL}/carts/{cart_id}")

# --- Add Item to Cart ---

@pytest.mark.smoke
@pytest.mark.positive
def test_add_product_to_cart_success(created_cart, product_id):
    payload = {"product_id": product_id, "quantity": 2}
    response = requests.post(f"{API_BASE_URL}/carts/{created_cart}", json=payload)

    assert response.status_code == 200
    assert response.json()["result"] == "item added or updated"

@pytest.mark.negative
def test_add_product_to_non_existent_cart(product_id):
    payload = {"product_id": product_id, "quantity": 1}
    response = requests.post(f"{API_BASE_URL}/carts/non-existent-cart-id", json=payload)

    assert response.status_code == 404

@pytest.mark.negative
@pytest.mark.parametrize(
    "bad_product_id, bad_quantity",
    [
        pytest.param("non-existent-product", 1, id="invalid_product_id"),
        pytest.param("", 1, id="empty_product_id"),
    ],
)
def test_add_invalid_product_to_cart(created_cart, bad_product_id, bad_quantity):
    payload = {"product_id": bad_product_id, "quantity": bad_quantity}
    response = requests.post(f"{API_BASE_URL}/carts/{created_cart}", json=payload)

    assert response.status_code in [404, 422]

# --- Get Cart Contents ---

@pytest.mark.smoke
@pytest.mark.positive
def test_get_cart_contents(created_cart, product_id):
    requests.post(
        f"{API_BASE_URL}/carts/{created_cart}",
        json={"product_id": product_id, "quantity": 1},
    )

    response = requests.get(f"{API_BASE_URL}/carts/{created_cart}")
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == created_cart
    assert len(body["cart_items"]) == 1
    assert body["cart_items"][0]["product_id"] == product_id

@pytest.mark.negative
def test_get_non_existent_cart():
    response = requests.get(f"{API_BASE_URL}/carts/non-existent-cart-id")
    assert response.status_code == 404

# --- Update Product Quantity ---

@pytest.mark.positive
def test_update_product_quantity_in_cart(created_cart, product_id):
    requests.post(
        f"{API_BASE_URL}/carts/{created_cart}",
        json={"product_id": product_id, "quantity": 1},
    )

    update_res = requests.put(
        f"{API_BASE_URL}/carts/{created_cart}/product/quantity",
        json={"product_id": product_id, "quantity": 5},
    )
    assert update_res.status_code == 200
    assert update_res.json()["result"] == "item added or updated"

    cart_res = requests.get(f"{API_BASE_URL}/carts/{created_cart}")
    assert cart_res.json()["cart_items"][0]["quantity"] == 5

@pytest.mark.negative
def test_update_quantity_in_non_existent_cart(product_id):
    response = requests.put(
        f"{API_BASE_URL}/carts/non-existent-cart-id/product/quantity",
        json={"product_id": product_id, "quantity": 3},
    )
    assert response.status_code == 404

# --- Remove Product from Cart ---

@pytest.mark.positive
def test_remove_product_from_cart(created_cart, product_id):
    requests.post(
        f"{API_BASE_URL}/carts/{created_cart}",
        json={"product_id": product_id, "quantity": 1},
    )

    del_res = requests.delete(
        f"{API_BASE_URL}/carts/{created_cart}/product/{product_id}"
    )
    assert del_res.status_code == 204

    cart_res = requests.get(f"{API_BASE_URL}/carts/{created_cart}")
    assert cart_res.json()["cart_items"] == []

@pytest.mark.negative
def test_remove_product_from_non_existent_cart(product_id):
    response = requests.delete(
        f"{API_BASE_URL}/carts/non-existent-cart-id/product/{product_id}"
    )
    assert response.status_code == 404

# --- Delete Cart ---

@pytest.mark.smoke
@pytest.mark.positive
def test_delete_cart_success():
    create_res = requests.post(f"{API_BASE_URL}/carts")
    cart_id = create_res.json()["id"]

    delete_res = requests.delete(f"{API_BASE_URL}/carts/{cart_id}")
    assert delete_res.status_code == 204

    get_res = requests.get(f"{API_BASE_URL}/carts/{cart_id}")
    assert get_res.status_code == 404

@pytest.mark.negative
def test_delete_non_existent_cart():
    response = requests.delete(f"{API_BASE_URL}/carts/non-existent-cart-id")
    assert response.status_code == 404
