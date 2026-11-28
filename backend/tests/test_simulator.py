from datetime import datetime, timezone

from fastapi.testclient import TestClient

from backend.main import app
from backend.simulator.schemas import PaymentCreatedEvent

client = TestClient(app)


def test_transaction_simulator_creates_payment_event():
    response = client.post(
        "/api/simulator/transactions",
        json={
            "sender_id": "user-1",
            "recipient_id": "shop-1",
            "amount": 100000,
            "signals": {"new_recipient": True},
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["event"] == "payment.created"
    assert payload["transaction_id"].startswith("tx_")
    assert payload["signals"]["new_recipient"] is True


def test_payment_webhook_accepts_contract_event():
    event = PaymentCreatedEvent(
        transaction_id="tx_test",
        sender_id="user-1",
        recipient_id="shop-1",
        amount=100000,
        created_at=datetime.now(timezone.utc),
    )
    response = client.post("/api/webhooks/payment-created", json=event.model_dump(mode="json"))
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "accepted"
    assert payload["transaction_id"] == "tx_test"
    assert payload["decision"]["transaction_id"] == "tx_test"


def test_transaction_simulator_rejects_non_positive_amount():
    response = client.post(
        "/api/simulator/transactions",
        json={"sender_id": "user-1", "recipient_id": "shop-1", "amount": 0},
    )
    assert response.status_code == 422
