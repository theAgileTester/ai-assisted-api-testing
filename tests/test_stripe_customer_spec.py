import os

import pytest
import requests

BASE_URL = "https://api.stripe.com/v1"
CUSTOMERS_URL = f"{BASE_URL}/customers"


@pytest.fixture
def stripe_session():
    """Return a requests.Session with the Stripe test key, or skip."""
    # FIX: fixture was only defined in test_stripe_cancel.py
    api_key = os.environ.get("STRIPE_SECRET_KEY", "")
    if not api_key.startswith("sk_test_"):
        pytest.skip("STRIPE_SECRET_KEY missing or not a test key")
    session = requests.Session()
    session.auth = (api_key, "")
    return session


@pytest.fixture
def created_customers(stripe_session):
    """
    Track customers created during a test and delete them
    after the test finishes.
    """
    customer_ids = []

    yield customer_ids

    for customer_id in customer_ids:
        response = stripe_session.delete(
            f"{CUSTOMERS_URL}/{customer_id}"
        )
        assert response.status_code == 200


def create_customer(stripe_session, created_customers, data):
    """Create a customer and register it for teardown."""
    response = stripe_session.post(
        CUSTOMERS_URL,
        data=data
    )

    if response.status_code == 200:
        created_customers.append(response.json()["id"])

    return response


def make_value(field, length):
    """Build a value of exact length; emails must be in valid format."""
    # FIX: "a" * 512 is not a valid email -> Stripe returned
    # "Invalid email address" (400) instead of testing the length rule.
    if field == "email":
        suffix = "@example.com"
        return "a" * (length - len(suffix)) + suffix
    return "a" * length


def assert_invalid_request(response, field_name):
    """Validate only the error properties defined in the requirements."""
    assert response.status_code == 400

    error = response.json()["error"]

    assert error["type"] == "invalid_request_error"
    assert error["param"] == field_name


def test_create_customer_without_required_fields(
    stripe_session, created_customers
):
    response = create_customer(
        stripe_session,
        created_customers,
        {}
    )

    assert response.status_code == 200
    assert response.json()["object"] == "customer"


@pytest.mark.parametrize(
    "field,max_length",
    [
        ("name", 256),
        ("email", 512),
        ("phone", 20),
    ],
    ids=[
        "name-max-length-256",
        "email-max-length-512",
        "phone-max-length-20",
    ]
)
def test_customer_field_max_length(
    stripe_session, created_customers, field, max_length
):
    value = make_value(field, max_length)  # FIX

    response = create_customer(
        stripe_session,
        created_customers,
        {field: value}
    )

    assert response.status_code == 200
    assert response.json()["object"] == "customer"
    assert response.json()[field] == value


@pytest.mark.parametrize(
    "field,max_length",
    [
        ("name", 256),
        ("email", 512),
        ("phone", 20),
    ],
    ids=[
        "name-max-length-plus-one",
        "email-max-length-plus-one",
        "phone-max-length-plus-one",
    ]
)
def test_customer_field_exceeds_max_length(
    stripe_session, created_customers, field, max_length
):
    value = make_value(field, max_length + 1)  # FIX

    response = create_customer(
        stripe_session,
        created_customers,
        {field: value}
    )

    assert_invalid_request(response, field)


@pytest.mark.parametrize(
    "tax_exempt",
    ["invalid", "EXEMPT", "exemption"],
    ids=[
        "invalid-value",
        "uppercase-value",
        "unsupported-value",
    ]
)
def test_customer_invalid_tax_exempt(
    stripe_session, created_customers, tax_exempt
):
    response = create_customer(
        stripe_session,
        created_customers,
        {"tax_exempt": tax_exempt}
    )

    assert_invalid_request(response, "tax_exempt")


def test_customer_non_integer_balance(
    stripe_session, created_customers
):
    response = create_customer(
        stripe_session,
        created_customers,
        {"balance": "not-an-integer"}
    )

    assert_invalid_request(response, "balance")


@pytest.mark.parametrize(
    "tax_exempt",
    ["", "exempt", "none", "reverse"],
    ids=[
        "empty-string",
        "exempt",
        "none",
        "reverse",
    ]
)
def test_customer_valid_tax_exempt_values(
    stripe_session, created_customers, tax_exempt
):
    response = create_customer(
        stripe_session,
        created_customers,
        {"tax_exempt": tax_exempt}
    )

    assert response.status_code == 200
    assert response.json()["object"] == "customer"


@pytest.mark.parametrize(
    "balance",
    [0, 1, -1, 100000],
    ids=[
        "zero",
        "positive-one",
        "negative-one",
        "large-positive-integer",
    ]
)
def test_customer_valid_integer_balance(
    stripe_session, created_customers, balance
):
    response = create_customer(
        stripe_session,
        created_customers,
        {"balance": balance}
    )

    assert response.status_code == 200
    assert response.json()["object"] == "customer"
    assert response.json()["balance"] == balance