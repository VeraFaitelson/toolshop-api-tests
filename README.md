# Toolshop API Test Automation Framework

Automated API test suite for the **Practice Software Testing (Toolshop v5.0)** e-commerce backend, built with **Python** and **Pytest**.

- **Application URL:**
- [Practice Software Testing](https://practicesoftwaretesting.com)
- **API Documentation (Swagger UI):**
- [Toolshop Swagger UI](https://practicesoftwaretesting.com)
- **Base API URL:** `https://practicesoftwaretesting.com`

---

## Tech Stack

- **Language:** Python 3.12+
- **Test Framework:** Pytest
- **HTTP Client:** Requests
- **Test Data Generation:** Faker, UUID
- **Configuration Management:** python-dotenv

---

## Project Structure

```text
├── models/
│   ├── __init__.py
│   └── user.py             # Dataclass models (UserLogin, UserRegistration, Address)
├── tests/
│   ├── __init__.py
│   ├── conftest.py         # Pytest fixtures (session auth, data factories, setup/teardown)
│   ├── test_auth.py        # User management tests (register, login, profile, logout)
│   ├── test_carts.py       # Shopping cart CRUD & validation tests
│   ├── test_defects.py     # Known backend defects tracked with xfail
│   └── test_products.py    # Product catalog, search, and filtering tests
├── .env                    # Local environment variables (ignored by Git)
├── .env.example            # Template for environment variables
├── .gitignore              # Git ignore rules (.env, .venv, .pytest_cache, etc.)
├── config.py               # Environment variables loader
├── pytest.ini              # Pytest configuration & custom test markers
└── requirements.txt        # Project dependencies
```

---

## Getting Started

### 1. Clone the Repository
```bash
git clone <your-repository-url>
cd toolshop-api-tests
```

### 2. Create and Activate a Virtual Environment

**Windows:**
```bash
py -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the project root based on `.env.example`:

```bash
cp .env.example .env
```

Fill in your test credentials in `.env`:
```env
API_BASE_URL=https://practicesoftwaretesting.com
TEST_USER_EMAIL=your_test_user@example.com
TEST_USER_PASSWORD=YourPassword!123
```

> **Note:** `.env` and `.pytest_cache/` are excluded in `.gitignore` so credentials and local cache files are never committed to Git.

---

## Running Tests

### Run all tests
```bash
pytest -v
```

### Run tests by category (Markers)
Tests are organized using custom Pytest markers configured in `pytest.ini`:

- **Smoke tests** (critical user journeys & core endpoints):
  ```bash
  pytest -m smoke -v
  ```
- **Positive tests** (valid inputs & expected success flows):
  ```bash
  pytest -m positive -v
  ```
- **Negative tests** (validation errors, missing fields, unauthorized access, 404/409 handling):
  ```bash
  pytest -m negative -v
  ```
- **Known defects** (documented API bugs marked with `@pytest.mark.xfail`):
  ```bash
  pytest -m defects -v
  ```
- **Run all tests excluding known defects:**
  ```bash
  pytest -m "not defects" -v
  ```

---

## Test Coverage & Tracked Defects

- **User Management (`test_auth.py`):** User registration, duplicate email conflict (`409`), field validation (`422`), authentication (`200`/`401`), retrieving current user profile (`/users/me`), and session logout (`/users/logout`).
- **Products Catalog (`test_products.py`):** Paginated product listing, fetching product details by ID (`200`/`404`), keyword search (`/products/search`), and filtering by brand, category, and price range.
- **Shopping Cart (`test_carts.py`):** Cart creation (`201`), adding items, retrieving cart contents, updating item quantities, removing items, and deleting carts (`204`/`404`).
- **Tracked Defects (`test_defects.py`):**
  - `POST /users/register` accepts malformed email addresses without `@` or domain (`201` instead of `422`).
