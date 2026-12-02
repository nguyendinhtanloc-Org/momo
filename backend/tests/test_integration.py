from datetime import datetime, timezone

from fastapi.testclient import TestClient

from backend.audit.service import clear_audit
from backend.main import app

client = TestClient(app)


def event_payload(transaction_id: str = "tx_integration") -> dict:
    return {
        "event": "payment.created",
        "transaction_id": transaction_id,
        "sender_id": "user-1",
        "recipient_id": "recipient-1",
        "amount": 5000000,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "signals": {
            "new_recipient": True,
            "high_inflow_velocity": True,
            "rapid_withdrawal": True,
            "external_qr_or_link": False,
        },
    }


def setup_function():
    clear_audit()


def test_execute_creates_decision_and_audit():
    response = client.post(
        "/api/simulator/transactions/execute",
        json={
            "sender_id": "user-1",
            "recipient_id": "recipient-1",
            "amount": 5000000,
            "signals": {"new_recipient": True, "high_inflow_velocity": True, "rapid_withdrawal": True},
        },
    )
    assert response.status_code == 200
    payload = response.json()
    transaction_id = payload["event"]["transaction_id"]
    assert payload["decision"]["transaction_id"] == transaction_id

    audit = client.get(f"/api/audit/{transaction_id}")
    assert audit.status_code == 200
    assert [item["event"] for item in audit.json()["events"]] == [
        "payment.created",
        "risk.evaluation.started",
        "risk.decision.created",
        "policy.hold_for_review",
    ]


def test_duplicate_webhook_does_not_duplicate_decision_audit():
    event = event_payload("tx_duplicate")
    first = client.post("/api/webhooks/payment-created", json=event)
    second = client.post("/api/webhooks/payment-created", json=event)
    assert first.status_code == second.status_code == 200
    audit = client.get("/api/audit/tx_duplicate").json()["events"]
    assert len([item for item in audit if item["event"] == "risk.decision.created"]) == 1


def test_same_transaction_id_with_changed_payload_returns_conflict():
    first = client.post("/api/webhooks/payment-created", json=event_payload("tx_conflict"))
    changed = event_payload("tx_conflict")
    changed["amount"] = 9000000
    second = client.post("/api/webhooks/payment-created", json=changed)
    assert first.status_code == 200
    assert second.status_code == 409


def test_unknown_audit_returns_404():
    assert client.get("/api/audit/does-not-exist").status_code == 404


def test_cors_allows_frontend_origin():
    for origin in [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://[::]:5173",
        "http://[::1]:5173",
    ]:
        response = client.options(
            "/api/simulator/transactions",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type",
                "Access-Control-Request-Private-Network": "true",
            },
        )
        assert response.status_code == 200
        assert response.headers["access-control-allow-origin"] == origin
        assert response.headers.get("access-control-allow-private-network") == "true"


def test_root_serves_frontend_ui():
    res = client.get("/")
    assert res.status_code == 200
    assert "SafePay Pulse" in res.text
