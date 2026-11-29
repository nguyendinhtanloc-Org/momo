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
