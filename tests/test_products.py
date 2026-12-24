import pytest
import requests

from config import API_BASE_URL

# --- Get Products List ---

@pytest.mark.smoke
@pytest.mark.positive
def test_get_products_list():
    response = requests.get(f"{API_BASE_URL}/products")

    assert response.status_code == 200
    body = response.json()
    assert "data" in body
    assert isinstance(body["data"], list)
    assert len(body["data"]) > 0

@pytest.mark.negative
def test_get_products_out_of_range_page():
    response = requests.get(f"{API_BASE_URL}/products", params={"page": 99999})

    assert response.status_code == 200
    assert response.json()["data"] == []

# --- Get Product by ID ---

@pytest.mark.smoke
@pytest.mark.positive
def test_get_product_by_id(product_id):
    response = requests.get(f"{API_BASE_URL}/products/{product_id}")

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == product_id
    assert "name" in body
    assert "price" in body

@pytest.mark.negative
def test_get_product_by_non_existent_id():
    response = requests.get(f"{API_BASE_URL}/products/non-existent-id-999")
    assert response.status_code == 404

# --- Search Products ---

@pytest.mark.positive
def test_search_products_success():
    response = requests.get(f"{API_BASE_URL}/products/search", params={"q": "Hammer"})

    assert response.status_code == 200
    items = response.json()["data"]
    assert len(items) > 0
    assert any("Hammer" in item["name"] for item in items)

@pytest.mark.negative
def test_search_products_no_results():
    response = requests.get(
        f"{API_BASE_URL}/products/search",
        params={"q": "NonExistentToolXYZ123"},
    )
    assert response.status_code == 200
    assert response.json()["data"] == []

# --- Filter Products ---

@pytest.mark.positive
def test_filter_products_by_brand():
    brands_res = requests.get(f"{API_BASE_URL}/brands")
    assert brands_res.status_code == 200
    brand_id = brands_res.json()[0]["id"]

    response = requests.get(f"{API_BASE_URL}/products", params={"by_brand": brand_id})
    assert response.status_code == 200
    items = response.json()["data"]
    assert len(items) > 0
    assert all(item["brand"]["id"] == brand_id for item in items)

@pytest.mark.positive
def test_filter_products_by_category():
    categories_res = requests.get(f"{API_BASE_URL}/categories")
    assert categories_res.status_code == 200
    category_id = categories_res.json()[0]["id"]

    response = requests.get(
        f"{API_BASE_URL}/products",
        params={"by_category": category_id},
    )
    assert response.status_code == 200
    assert "data" in response.json()

@pytest.mark.positive
def test_filter_products_by_price_range():
    response = requests.get(f"{API_BASE_URL}/products", params={"between": "price,1,50"})

    assert response.status_code == 200
    items = response.json()["data"]
    assert all(1 <= item["price"] <= 50 for item in items)

@pytest.mark.negative
def test_filter_products_by_non_existent_brand():
    response = requests.get(
        f"{API_BASE_URL}/products",
        params={"by_brand": "non-existent-brand-id"},
    )
    assert response.status_code == 200
    assert response.json()["data"] == []
