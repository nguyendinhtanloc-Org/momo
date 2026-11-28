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


def test_transaction_full_lifecycle_execution_and_audit():
    # 1. Tạo giao dịch mô phỏng
    create_res = client.post(
        "/api/simulator/transactions",
        json={
            "sender_id": "user_alice",
            "recipient_id": "shop_bob",
            "amount": 2500000,
            "signals": {"new_recipient": True, "high_inflow_velocity": False},
        },
    )
    assert create_res.status_code == 200
    tx_data = create_res.json()
    tx_id = tx_data["transaction_id"]

    # 2. Tính điểm rủi ro
    score_res = client.post("/api/risk/score", json=tx_data)
    assert score_res.status_code == 200
    decision = score_res.json()
    assert "risk_score" in decision

    # 3. Xác nhận thực thi thanh toán thành công
    exec_res = client.post(
        f"/api/simulator/transactions/{tx_id}/execute",
        json={"action": "confirm"},
        params={"policy_action": decision["policy_action"]},
    )
    assert exec_res.status_code == 200
    assert exec_res.json()["status"] == "payment_completed"

    # 4. Kiểm tra Audit log đã ghi nhận
    audit_res = client.get("/api/risk/audit-logs")
    assert audit_res.status_code == 200
    logs = audit_res.json()
    assert any(log["transaction_id"] == tx_id for log in logs)
