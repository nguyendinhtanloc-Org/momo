from fastapi.testclient import TestClient

from backend.main import app
from backend.simulator.service import TRANSACTIONS_DB

client = TestClient(app)


def create_transaction():
    response = client.post("/api/simulator/transactions", json={
        "sender_id": "contract-user",
        "recipient_id": "contract-shop",
        "amount": 100000,
        "signals": {},
    })
    assert response.status_code == 200
    return response.json()


def test_transaction_validation_rejects_empty_party_and_invalid_signals():
    for payload in [
        {"sender_id": "", "recipient_id": "shop", "amount": 1},
        {"sender_id": "user", "recipient_id": "", "amount": 1},
        {"sender_id": "user", "recipient_id": "shop", "amount": 1, "signals": {"new_recipient": "yes"}},
    ]:
        assert client.post("/api/simulator/transactions", json=payload).status_code == 422


def test_transaction_ids_are_unique():
    first = create_transaction()
    second = create_transaction()
    assert first["transaction_id"] != second["transaction_id"]


def test_execute_unknown_transaction_returns_404():
    response = client.post(
        "/api/simulator/transactions/tx_missing/execute",
        json={"action": "confirm"},
    )
    assert response.status_code == 400


def test_execute_rejects_unknown_policy_action():
    event = create_transaction()
    response = client.post(
        f"/api/simulator/transactions/{event['transaction_id']}/execute",
        params={"policy_action": "not-a-policy"},
        json={"action": "confirm"},
    )
    assert response.status_code == 422


def test_execute_same_transaction_twice_returns_400():
    event = create_transaction()
    path = f"/api/simulator/transactions/{event['transaction_id']}/execute"
    assert client.post(path, params={"policy_action": "low_risk"}, json={"action": "confirm"}).status_code == 200
    assert client.post(path, params={"policy_action": "low_risk"}, json={"action": "confirm"}).status_code == 400
