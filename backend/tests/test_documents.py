from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_list_document_fixtures():
    res = client.get("/api/documents/fixtures")
    assert res.status_code == 200
    ids = {item["id"] for item in res.json()}
    assert {"qr_verify_fake", "bill_amount_mismatch", "contract_recipient_mismatch", "clean_invoice"}.issubset(ids)


def test_golden_path_document_fixture_triggers_hold_for_review():
    # 1. Create golden path transaction: 8,000,000 VND, new recipient + QR + inflow velocity
    tx_res = client.post(
        "/api/simulator/transactions",
        json={
            "sender_id": "user_lan",
            "recipient_id": "qr_verify_account",
            "amount": 8000000,
            "signals": {
                "new_recipient": True,
                "high_inflow_velocity": True,
                "rapid_withdrawal": False,
                "external_qr_or_link": True,
            },
        },
    )
    assert tx_res.status_code == 200
    event = tx_res.json()

    score_res = client.post("/api/risk/score", json=event)
    assert score_res.status_code == 200
    decision = score_res.json()

    # 2. Analyze attached QR verify fake fixture against 8,000,000 VND
    doc_res = client.post(
        "/api/documents/analyze",
        data={
            "transaction_id": event["transaction_id"],
            "document_type": "qr",
            "expected_amount": "8000000",
            "expected_recipient": "Shop Demo",
            "base_risk_score": str(decision["risk_score"]),
            "fixture_id": "qr_verify_fake",
        },
    )
    assert doc_res.status_code == 200
    data = doc_res.json()
    assert data["signals"]["DOCUMENT_AMOUNT_MISMATCH"] is True
    assert data["signals"]["URGENT_PAYMENT_LANGUAGE"] is True
    assert data["combined_policy_action"] == "hold_for_review"
    assert len(data["counterfactuals"]) >= 1

    # 3. Execute transaction under combined policy action -> held_for_review
    exec_res = client.post(
        f"/api/simulator/transactions/{event['transaction_id']}/execute",
        params={"policy_action": data["combined_policy_action"]},
        json={"action": "confirm"},
    )
    assert exec_res.status_code == 200
    assert exec_res.json()["status"] == "held_for_review"

    # 4. Verify document stored for Risk Operations retrieval
    get_res = client.get(f"/api/documents/{event['transaction_id']}")
    assert get_res.status_code == 200
    assert len(get_res.json()) == 1


def test_document_upload_txt_detects_recipient_and_amount_mismatch():
    content = (
        "HỢP ĐỒNG DỊCH VỤ\n"
        "Người nhận: Công ty TNHH An Bình\n"
        "Số tiền: 2.000.000 đ\n"
        "Chuyển gấp trong 5 phút để không bị khóa tài khoản.\n"
    ).encode("utf-8")

    res = client.post(
        "/api/documents/analyze",
        data={
            "document_type": "contract",
            "expected_amount": "8000000",
            "expected_recipient": "Nguyen Van B",
            "base_risk_score": "18",
        },
        files={"file": ("hop_dong_demo.txt", content, "text/plain")},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["signals"]["DOCUMENT_AMOUNT_MISMATCH"] is True
    assert data["signals"]["DOCUMENT_RECIPIENT_MISMATCH"] is True
    assert data["signals"]["URGENT_PAYMENT_LANGUAGE"] is True
    assert data["combined_policy_action"] == "hold_for_review"


def test_document_upload_rejects_unsupported_extension_and_oversize():
    bad_ext = client.post(
        "/api/documents/analyze",
        data={"document_type": "bill"},
        files={"file": ("malware.exe", b"MZ...", "application/octet-stream")},
    )
    assert bad_ext.status_code == 400

    oversize = client.post(
        "/api/documents/analyze",
        data={"document_type": "bill"},
        files={"file": ("big.txt", b"a" * (5 * 1024 * 1024 + 10), "text/plain")},
    )
    assert oversize.status_code == 400
