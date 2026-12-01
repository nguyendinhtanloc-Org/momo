from pathlib import Path


FRONTEND = Path(__file__).parents[1] / "frontend" / "index.html"


def test_resolution_center_calls_dispute_api():
    source = FRONTEND.read_text(encoding="utf-8")
    assert "/api/disputes" in source
    assert "request-evidence" in source
    assert "submit-review" in source
    assert "/api/simulator/transactions/${encodeURIComponent(event.transaction_id)}/execute" in source
    assert "state.dispute.status = next" not in source


def test_dispute_only_offered_for_completed_transactions():
    source = FRONTEND.read_text(encoding="utf-8")
    assert "state.transaction" in source
    assert "payment_completed" in source
    assert "Chưa thể mở dispute" in source


def test_transfer_shell_warning_graph_and_golden_path_invariants():
    source = FRONTEND.read_text(encoding="utf-8")
    assert "Ví SafePay Demo" in source
    assert "Đây là số dư mô phỏng, không phải tài khoản tiền thật" in source
    assert "Chạy demo bảo vệ người dùng" in source
    assert "Khoan chuyển tiền" in source
    assert "/api/documents/analyze" in source
    assert "risk-graph" in source
    assert "cskh-summary" in source
    assert "Đặt lại demo" in source
