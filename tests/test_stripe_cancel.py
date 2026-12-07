"""pytest integration tests for cancelling Stripe PaymentIntents in test mode."""

import os
import pytest
import requests

BASE_URL = "https://api.stripe.com/v1"
AMOUNT_PENCE = 2000  # £20.00 GBP
CURRENCY = "gbp"
TEST_CARD_PM = "pm_card_visa"  # Listed on https://docs.stripe.com/testing


@pytest.fixture
def stripe_session() -> requests.Session:
    """Return a requests.Session with STRIPE_SECRET_KEY in auth, or skip."""
    api_key = os.environ.get("STRIPE_SECRET_KEY", "")  # ASSUMPTION
    if not api_key or not api_key.startswith("sk_test_"):
        pytest.skip("STRIPE_SECRET_KEY is missing or does not start with sk_test_")

    session = requests.Session()
    session.auth = (api_key, "")
    return session


def test_cancel_unconfirmed_payment_intent(stripe_session: requests.Session) -> None:
    """Create a £20.00 GBP PaymentIntent without confirming it, then cancel it."""
    create_resp = stripe_session.post(
        f"{BASE_URL}/payment_intents",
        data={
            "amount": AMOUNT_PENCE,
            "currency": CURRENCY,
        },
        timeout=30,  # ASSUMPTION
    )
    assert create_resp.status_code == 200

    intent_id = create_resp.json()["id"]

    cancel_resp = stripe_session.post(
        f"{BASE_URL}/payment_intents/{intent_id}/cancel",
        timeout=30,  # ASSUMPTION
    )
    assert cancel_resp.status_code == 200
    assert cancel_resp.json()["status"] == "canceled"


def test_cancel_succeeded_payment_intent_returns_error(
    stripe_session: requests.Session,
) -> None:
    """Confirm a £20.00 GBP PaymentIntent to succeeded, then expect cancel to fail."""
    create_resp = stripe_session.post(
        f"{BASE_URL}/payment_intents",
        data={
            "amount": AMOUNT_PENCE,
            "currency": CURRENCY,
            "automatic_payment_methods[enabled]": "true",  # ASSUMPTION
            "automatic_payment_methods[allow_redirects]": "never",  # ASSUMPTION
        },
        timeout=30,  # ASSUMPTION
    )
    assert create_resp.status_code == 200

    intent_id = create_resp.json()["id"]

    confirm_resp = stripe_session.post(
        f"{BASE_URL}/payment_intents/{intent_id}/confirm",
        data={
            "payment_method": TEST_CARD_PM,
        },
        timeout=30,  # ASSUMPTION
    )
    assert confirm_resp.status_code == 200
    assert confirm_resp.json()["status"] == "succeeded"

    cancel_resp = stripe_session.post(
        f"{BASE_URL}/payment_intents/{intent_id}/cancel",
        timeout=30,  # ASSUMPTION
    )
    assert cancel_resp.status_code == 400  # ASSUMPTION
    assert cancel_resp.json()["error"]["type"] == "invalid_request_error"  # ASSUMPTION
    assert cancel_resp.json()["error"]["code"] == "payment_intent_unexpected_state"  # ASSUMPTION
