from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_dispute_full_lifecycle():
    payload = {
        "transaction_id": "tx_999",
        "merchant_id": "shop_xyz",
        "disputed_amount": 2000000,
        "reason": "Chuyển tiền nhầm số tài khoản",
    }
    res = client.post("/api/disputes", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["transaction_id"] == "tx_999"
    assert data["status"] == "evidence_requested"
    dispute_id = data["dispute_id"]

    get_res = client.get(f"/api/disputes/{dispute_id}")
    assert get_res.status_code == 200
    assert get_res.json()["dispute_id"] == dispute_id

    evidence_payload = {
        "evidence_type": "invoice",
        "evidence_url": "https://momo.vn/evidence/bill_123.jpg",
        "note": "Đã có hóa đơn mua hàng đầy đủ",
    }
    evi_res = client.post(f"/api/disputes/{dispute_id}/evidence", json=evidence_payload)
    assert evi_res.status_code == 200
    assert evi_res.json()["status"] == "review_pending"
    assert len(evi_res.json()["evidence_list"]) == 1

    resolve_payload = {"decision": "release", "resolution_note": "Hóa đơn hợp lệ, giải phóng tiền cho shop"}
    resolve_res = client.post(f"/api/disputes/{dispute_id}/resolve", json=resolve_payload)
    assert resolve_res.status_code == 200
    assert resolve_res.json()["status"] == "released"
    assert resolve_res.json()["resolution_note"] == "Hóa đơn hợp lệ, giải phóng tiền cho shop"


def test_dispute_on_simulator_transaction_and_refund():
    # 1. Tạo transaction qua simulator
    tx_res = client.post(
        "/api/simulator/transactions",
        json={
            "sender_id": "user_victim",
            "recipient_id": "shop_fraud",
            "amount": 3000000,
            "signals": {"new_recipient": True, "external_qr_or_link": True},
        },
    )
    assert tx_res.status_code == 200
    tx_id = tx_res.json()["transaction_id"]

    # 2. Đánh giá rủi ro
    score_res = client.post("/api/risk/score", json=tx_res.json())
    assert score_res.status_code == 200
    decision = score_res.json()

    # 3. Thực thi xác nhận giao dịch
    exec_res = client.post(
        f"/api/simulator/transactions/{tx_id}/execute",
        json={"action": "confirm"},
        params={"policy_action": decision["policy_action"]},
    )
    assert exec_res.status_code == 200

    # 4. Mở tranh chấp CSKH
    dispute_payload = {
        "transaction_id": tx_id,
        "merchant_id": "shop_fraud",
        "disputed_amount": 3000000,
        "reason": "Lừa đảo tam giác qua mã QR",
    }
    dp_res = client.post("/api/disputes", json=dispute_payload)
    assert dp_res.status_code == 200
    dp_id = dp_res.json()["dispute_id"]

    # 5. Nộp bằng chứng
    evi_res = client.post(
        f"/api/disputes/{dp_id}/evidence",
        json={
            "evidence_type": "invoice",
            "evidence_url": "https://momo.vn/fake_bill.png",
            "note": "Hóa đơn giả mạo",
        },
    )
    assert evi_res.status_code == 200
    assert evi_res.json()["status"] == "review_pending"

    # 6. CSKH phán quyết hoàn tiền cho nạn nhân
    refund_res = client.post(
        f"/api/disputes/{dp_id}/resolve",
        json={"decision": "refund", "resolution_note": "Xác nhận lừa đảo, hoàn tiền cho nạn nhân"},
    )
    assert refund_res.status_code == 200
    assert refund_res.json()["status"] == "refunded"


def test_dispute_rejected_transaction_fails():
    tx_res = client.post(
        "/api/simulator/transactions",
        json={
            "sender_id": "user_test",
            "recipient_id": "shop_test",
            "amount": 500000,
        },
    )
    tx_id = tx_res.json()["transaction_id"]
    client.post(f"/api/simulator/transactions/{tx_id}/execute", json={"action": "cancel"})

    dp_res = client.post(
        "/api/disputes",
        json={
            "transaction_id": tx_id,
            "merchant_id": "shop_test",
            "disputed_amount": 500000,
            "reason": "Giao dịch đã hủy nhưng cố tình dispute",
        },
    )
    assert dp_res.status_code == 400
    assert "bị từ chối/hủy" in dp_res.json()["detail"]

