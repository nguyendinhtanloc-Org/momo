from datetime import datetime, timezone

from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def build_event() -> dict:
    return {
        "event": "payment.created",
        "transaction_id": "tx_test",
        "sender_id": "user-1",
        "recipient_id": "shop-1",
        "amount": 5000000,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "signals": {
            "new_recipient": True,
            "high_inflow_velocity": True,
            "rapid_withdrawal": True,
            "external_qr_or_link": False,
        },
    }


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_risk_endpoint_returns_reasons_and_action():
    response = client.post("/api/risk/score", json=build_event())
    assert response.status_code == 200
    payload = response.json()
    assert payload["policy_action"] == "hold_for_review"
    assert len(payload["reasons"]) == 3
    assert payload["prototype"] is True
