from fastapi.testclient import TestClient

from backend.main import app
from backend.simulator.service import TRANSACTIONS_DB, create_payment_event
from backend.simulator.schemas import TransactionCreate

client = TestClient(app)


def create_completed_transaction(transaction_id: str = "tx_dispute") -> str:
    event = create_payment_event(
        TransactionCreate(
            sender_id="user-1",
            recipient_id="shop-1",
            amount=2000000,
        )
    )
    transaction = TRANSACTIONS_DB[event.transaction_id]
    transaction.status = "payment_completed"
    return event.transaction_id


def dispute_payload(transaction_id: str) -> dict:
    return {
        "transaction_id": transaction_id,
        "merchant_id": "shop_xyz",
        "disputed_amount": 2000000,
        "reason": "Chuyển tiền nhầm số tài khoản",
    }


def evidence_payload() -> dict:
    return {
        "evidence_type": "invoice",
        "evidence_url": "https://momo.vn/evidence/bill_123.jpg",
        "note": "Đã có hóa đơn mua hàng đầy đủ",
    }


def test_dispute_full_lifecycle():
    transaction_id = create_completed_transaction()
    res = client.post("/api/disputes", json=dispute_payload(transaction_id))
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "dispute_opened"
    dispute_id = data["dispute_id"]

    request_res = client.post(f"/api/disputes/{dispute_id}/request-evidence")
    assert request_res.status_code == 200
    assert request_res.json()["status"] == "evidence_requested"

    evi_res = client.post(f"/api/disputes/{dispute_id}/evidence", json=evidence_payload())
    assert evi_res.status_code == 200
    assert evi_res.json()["status"] == "evidence_received"
    assert len(evi_res.json()["evidence_list"]) == 1

    review_res = client.post(f"/api/disputes/{dispute_id}/submit-review")
    assert review_res.status_code == 200
    assert review_res.json()["status"] == "review_pending"

    resolve_payload = {"decision": "release", "resolution_note": "Hóa đơn hợp lệ"}
    resolve_res = client.post(f"/api/disputes/{dispute_id}/resolve", json=resolve_payload)
    assert resolve_res.status_code == 200
    assert resolve_res.json()["status"] == "released"


def test_dispute_rejects_unknown_or_incomplete_transactions():
    unknown = client.post("/api/disputes", json=dispute_payload("does-not-exist"))
    assert unknown.status_code == 404

    event = create_payment_event(
        TransactionCreate(sender_id="user-2", recipient_id="shop-2", amount=100000)
    )
    incomplete = client.post("/api/disputes", json=dispute_payload(event.transaction_id))
    assert incomplete.status_code == 400


def test_dispute_rejects_non_completed_transactions():
    for policy_action, expected_status in [
        ("cooling_off", "cooling_off"),
        ("hold_for_review", "held_for_review"),
    ]:
        event = create_payment_event(
            TransactionCreate(sender_id="user-3", recipient_id="shop-3", amount=100000)
        )
        executed = client.post(
            f"/api/simulator/transactions/{event.transaction_id}/execute",
            json={"action": "confirm"},
            params={"policy_action": policy_action},
        )
        assert executed.status_code == 200
        assert executed.json()["status"] == expected_status

        response = client.post("/api/disputes", json=dispute_payload(event.transaction_id))
        assert response.status_code == 400


def test_dispute_rejects_invalid_transitions():
    transaction_id = create_completed_transaction("tx_invalid")
    dispute = client.post("/api/disputes", json=dispute_payload(transaction_id)).json()
    dispute_id = dispute["dispute_id"]
    resolve = client.post(
        f"/api/disputes/{dispute_id}/resolve",
        json={"decision": "refund", "resolution_note": "Chưa đủ bằng chứng"},
    )
    assert resolve.status_code == 400

    assert client.post(f"/api/disputes/{dispute_id}/evidence", json=evidence_payload()).status_code == 400
    assert client.post(f"/api/disputes/{dispute_id}/request-evidence").status_code == 200
    assert client.post(f"/api/disputes/{dispute_id}/request-evidence").status_code == 400
    assert client.post(f"/api/disputes/{dispute_id}/evidence", json=evidence_payload()).status_code == 200
    assert client.post(f"/api/disputes/{dispute_id}/submit-review").status_code == 200
    assert client.post(f"/api/disputes/{dispute_id}/submit-review").status_code == 400
    assert client.post(
        f"/api/disputes/{dispute_id}/resolve",
        json={"decision": "refund", "resolution_note": "Hoàn tiền"},
    ).status_code == 200
    assert client.post(
        f"/api/disputes/{dispute_id}/resolve",
        json={"decision": "release", "resolution_note": "Đã đóng"},
    ).status_code == 400
