from datetime import datetime, timezone
import uuid

from backend.dispute.schemas import Dispute, DisputeCreate, DisputeResolve, EvidenceSubmit
from backend.simulator.service import TRANSACTIONS_DB

# Lưu trữ in-memory cho bản mẫu (prototype)
DISPUTES_DB: dict[str, Dispute] = {}

# Định nghĩa các chuyển đổi trạng thái hợp lệ (State Machine Guardrails)
VALID_TRANSITIONS = {
    "dispute_opened": ["evidence_requested", "refunded"],
    "evidence_requested": ["evidence_received", "refunded"],
    "evidence_received": ["review_pending", "refunded"],
    "review_pending": ["released", "refunded"],
    "released": [],  # Trạng thái kết thúc
    "refunded": [],  # Trạng thái kết thúc
}


class DisputeService:
    @staticmethod
    def create_dispute(data: DisputeCreate) -> Dispute:
        now = datetime.now(timezone.utc)
        dispute_id = f"dp_{uuid.uuid4().hex[:8]}"

        # Kiểm tra logic nghiệp vụ thực tế:
        # Nếu giao dịch tồn tại trong hệ thống, chỉ cho phép mở khiếu nại khi đã thanh toán thành công
        if data.transaction_id in TRANSACTIONS_DB:
            tx = TRANSACTIONS_DB[data.transaction_id]
            if tx.status != "payment_completed":
                raise ValueError(
                    f"Giao dịch {data.transaction_id} đang ở trạng thái '{tx.status}'. "
                    "Chỉ được mở khiếu nại cho giao dịch đã hoàn tất (payment_completed)!"
                )

        # Khi mở dispute, lập tức chuyển sang 'evidence_requested' để yêu cầu Merchant nộp hóa đơn
        dispute = Dispute(
            dispute_id=dispute_id,
            transaction_id=data.transaction_id,
            merchant_id=data.merchant_id,
            disputed_amount=data.disputed_amount,
            status="evidence_requested",
            reason=data.reason,
            evidence_list=[],
            created_at=now,
            updated_at=now,
        )
        DISPUTES_DB[dispute_id] = dispute
        return dispute

    @staticmethod
    def get_dispute(dispute_id: str) -> Dispute | None:
        return DISPUTES_DB.get(dispute_id)

    @staticmethod
    def list_disputes() -> list[Dispute]:
        return list(DISPUTES_DB.values())

    @staticmethod
    def submit_evidence(dispute_id: str, evidence: EvidenceSubmit) -> Dispute:
        dispute = DISPUTES_DB.get(dispute_id)
        if not dispute:
            raise ValueError(f"Không tìm thấy tranh chấp {dispute_id}")

        if dispute.status not in ["evidence_requested", "evidence_received"]:
            raise ValueError(f"Không thể nộp bằng chứng khi tranh chấp đang ở trạng thái {dispute.status}")

        dispute.evidence_list.append(evidence)
        dispute.status = "review_pending"  # Đã nộp bằng chứng -> Chuyển sang chờ CSKH duyệt
        dispute.updated_at = datetime.now(timezone.utc)
        return dispute

    @staticmethod
    def resolve_dispute(dispute_id: str, resolution: DisputeResolve) -> Dispute:
        dispute = DISPUTES_DB.get(dispute_id)
        if not dispute:
            raise ValueError(f"Không tìm thấy tranh chấp {dispute_id}")

        if dispute.status in ["released", "refunded"]:
            raise ValueError(f"Tranh chấp đã đóng với kết quả: {dispute.status}")

        now = datetime.now(timezone.utc)
        if resolution.decision == "release":
            dispute.status = "released"  # Trả tiền cho Merchant vô tội
        else:
            dispute.status = "refunded"  # Trả lại tiền cho nạn nhân

        dispute.resolution_note = resolution.resolution_note
        dispute.updated_at = now
        return dispute
